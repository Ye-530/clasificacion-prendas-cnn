import hashlib
import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock


def cargar_lector():
    notebook = Path(__file__).resolve().parents[1] / "Clasificacion_de_prendas.ipynb"
    celdas = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    celda = next("".join(c["source"]) for c in celdas if "".join(c["source"]).startswith("# DEMO A"))
    entorno = {}
    exec(compile(celda, str(notebook), "exec"), entorno)
    return entorno


class CargaDeDatos(unittest.TestCase):
    def setUp(self):
        directorio = tempfile.TemporaryDirectory()
        self.addCleanup(directorio.cleanup)
        proyecto = Path(directorio.name)
        self.archivo = "prueba.gz"
        self.datos = b"contenido de prueba"
        self.local = proyecto / "datos" / self.archivo
        self.local.parent.mkdir()
        self.cache = proyecto / "usuario" / "cache" / self.archivo
        self.descarga = Mock(side_effect=AssertionError("La prueba debe funcionar sin red"))
        entorno = cargar_lector()
        entorno.update(CARPETA=proyecto, CACHE=self.cache.parent, BASE="https://example.invalid/",
                       ARCHIVOS={self.archivo: hashlib.md5(self.datos).hexdigest()}, urlopen=self.descarga)
        self.leer = entorno["obtener_archivo_idx"]

    def test_copia_del_proyecto(self):
        self.local.write_bytes(self.datos)
        self.assertEqual(self.leer(self.archivo), self.datos)

    def test_cache_cuando_la_copia_local_esta_danada(self):
        self.local.write_bytes(b"incompleta")
        self.cache.parent.mkdir(parents=True)
        self.cache.write_bytes(self.datos)
        self.assertEqual(self.leer(self.archivo), self.datos)

    def test_descarga_una_vez_y_crea_la_cache(self):
        self.descarga.side_effect = None
        self.descarga.return_value = BytesIO(self.datos)
        self.assertEqual(self.leer(self.archivo), self.datos)
        self.assertEqual(self.cache.read_bytes(), self.datos)
        self.assertEqual(self.leer(self.archivo), self.datos)
        self.descarga.assert_called_once_with("https://example.invalid/" + self.archivo, timeout=90)

    def test_actualiza_una_cache_que_ya_existe(self):
        self.cache.parent.mkdir(parents=True)
        self.cache.write_bytes(b"incompleta")
        self.descarga.side_effect = None
        self.descarga.return_value = BytesIO(self.datos)
        self.assertEqual(self.leer(self.archivo), self.datos)
        self.assertEqual(self.cache.read_bytes(), self.datos)

    def test_rechaza_una_descarga_incompleta(self):
        self.descarga.side_effect = None
        self.descarga.return_value = BytesIO(b"incompleta")
        with self.assertRaises(ValueError):
            self.leer(self.archivo)
        self.assertFalse(self.cache.exists())


if __name__ == "__main__":
    unittest.main()
