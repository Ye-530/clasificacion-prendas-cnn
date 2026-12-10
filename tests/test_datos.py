import hashlib
import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import URLError


NOMBRE_NOTEBOOK = "Clasificacion_de_prendas.ipynb"


def cargar_lector(inicio):
    notebook = Path(__file__).resolve().parents[1] / NOMBRE_NOTEBOOK
    celdas = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    lector = next("".join(c["source"]) for c in celdas if "".join(c["source"]).startswith("# DEMO A"))
    entorno = {}
    with patch.object(Path, "cwd", return_value=inicio), patch.object(Path, "home", side_effect=AssertionError):
        exec(compile(lector, str(notebook), "exec"), entorno)
    return entorno


class CargaDeDatos(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory(prefix="prueba de portabilidad ")
        self.addCleanup(temporal.cleanup)
        self.contenedor = Path(temporal.name)
        self.proyecto = self.contenedor / "Proyecto de clasificación"
        self.proyecto.mkdir()
        (self.proyecto / NOMBRE_NOTEBOOK).touch()
        self.nombre = "muestra.gz"
        self.datos = b"contenido correcto"
        self.local = self.proyecto / "datos" / self.nombre
        self.descarga = Mock(side_effect=AssertionError("Una copia válida debe poder leerse sin conexión"))
        self.entorno = cargar_lector(self.proyecto)
        self.entorno.update(
            BASE="https://example.invalid/",
            ARCHIVOS={self.nombre: hashlib.md5(self.datos).hexdigest()},
            urlopen=self.descarga,
        )
        self.leer = self.entorno["obtener_archivo_idx"]

    def test_copia_del_proyecto_sin_red(self):
        self.local.parent.mkdir()
        self.local.write_bytes(self.datos)
        self.assertEqual(self.leer(self.nombre), self.datos)
        self.descarga.assert_not_called()

    def test_archivo_ausente_o_danado_se_recupera_solo_en_datos(self):
        self.descarga.side_effect = lambda *a, **kw: BytesIO(self.datos)
        for contenido in (None, b"incompleto"):
            with self.subTest(contenido=contenido):
                if contenido is not None:
                    self.local.write_bytes(contenido)
                self.descarga.reset_mock()
                self.assertEqual(self.leer(self.nombre), self.datos)
                self.assertEqual(self.leer(self.nombre), self.datos)
                self.assertEqual(self.local.read_bytes(), self.datos)
                self.assertEqual(list(self.local.parent.iterdir()), [self.local])
                self.descarga.assert_called_once_with("https://example.invalid/" + self.nombre, timeout=90)

    def test_descarga_incompleta_conserva_el_archivo_anterior(self):
        self.local.parent.mkdir()
        self.local.write_bytes(b"copia anterior")
        self.descarga.side_effect = None
        self.descarga.return_value = BytesIO(b"descarga incompleta")
        with self.assertRaisesRegex(ValueError, "incompleta"):
            self.leer(self.nombre)
        self.assertEqual(self.local.read_bytes(), b"copia anterior")

    def test_error_sin_red_identifica_el_archivo_que_falta(self):
        self.descarga.side_effect = URLError("sin red")
        with self.assertRaisesRegex(OSError, "datos/muestra.gz"):
            self.leer(self.nombre)
        self.assertFalse(self.local.exists())

    def test_escritura_interrumpida_retiro_del_temporal(self):
        self.local.parent.mkdir()
        self.local.write_bytes(b"copia anterior")
        with self.assertRaises(OSError):
            with self.entorno["archivo_binario_atomico"](self.local) as temporal:
                temporal.write(b"parcial")
                raise OSError("Interrupción durante la escritura")
        self.assertEqual(list(self.local.parent.iterdir()), [self.local])
        self.assertEqual(self.local.read_bytes(), b"copia anterior")

    def test_inicio_desde_la_carpeta_contenedora(self):
        entorno = cargar_lector(self.contenedor)
        self.assertEqual(entorno["CARPETA"], self.proyecto)
        self.assertEqual(entorno["RUTA_MODELO"], self.proyecto / "modelo_prendas.pt")

    def test_dos_copias_requieren_ubicacion_inequivoca(self):
        otra = self.contenedor / "Otro proyecto"
        otra.mkdir()
        (otra / NOMBRE_NOTEBOOK).touch()
        with patch.object(Path, "cwd", return_value=self.contenedor):
            localizar = self.entorno["carpeta_del_proyecto"]
            with self.assertRaisesRegex(FileNotFoundError, "único proyecto"):
                localizar()
            self.assertEqual(localizar(self.proyecto / NOMBRE_NOTEBOOK), self.proyecto)


if __name__ == "__main__":
    unittest.main()
