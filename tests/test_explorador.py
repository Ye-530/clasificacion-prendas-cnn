"""Pruebas del explorador local con Playwright y Chromium."""
import os
import unittest
from pathlib import Path

try:
    from playwright.sync_api import expect, sync_playwright
except ImportError:
    sync_playwright = None


@unittest.skipIf(sync_playwright is None, "La prueba de navegador requiere Playwright")
class ExploradorDePrendas(unittest.TestCase):
    def setUp(self):
        playwright = sync_playwright().start()
        self.addCleanup(playwright.stop)
        browser = playwright.chromium.launch(executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE"))
        self.addCleanup(browser.close)
        self.page = browser.new_page()
        self.page.context.set_offline(True)
        pagina = Path(__file__).resolve().parents[1] / "demo" / "Explorador_CNN.html"
        self.page.goto(pagina.as_uri())

    def test_prediccion_y_etiqueta_siempre_visibles(self):
        pagina = self.page
        expect(pagina.locator(".stages canvas")).to_have_count(4)
        expect(pagina.locator("#ranks li")).to_have_count(10)
        for element in pagina.locator(".stages canvas, #ranks, #truth, #maximum").all():
            expect(element).to_be_visible()
        primera = pagina.locator("#ranks li").first
        expect(primera).to_have_text("Camisa65,8 %")
        pagina.locator("#sampleId").fill("40")
        expect(primera).to_have_text("Polera/top85,7 %")
        expect(pagina.locator("#truth")).to_have_text("Camisa")
        expect(pagina.locator("#verdict")).to_have_text("La red se equivocó.")

    def test_tapar_y_restaurar_el_centro(self):
        pagina = self.page
        scores = pagina.locator("#ranks").inner_text()
        imagen = pagina.locator("#inputMap")
        inicial = imagen.evaluate("canvas => canvas.toDataURL()")
        pagina.locator("#mask").check()
        expect(pagina.locator("#impact")).to_contain_text("65,8 %")
        self.assertNotEqual(inicial, imagen.evaluate("canvas => canvas.toDataURL()"))
        pagina.locator("#mask").uncheck()
        self.assertEqual(scores, pagina.locator("#ranks").inner_text())
        self.assertEqual(inicial, imagen.evaluate("canvas => canvas.toDataURL()"))
        expect(pagina.locator("#impact")).to_be_hidden()

    def test_animar_pausar_y_repetir_sin_cambiar_la_prediccion(self):
        pagina = self.page
        pagina.clock.install()
        boton = pagina.locator("#play")
        seleccion = pagina.locator("#secondMap + i")
        marca = seleccion.get_attribute("style")
        prediccion = pagina.locator("#ranks").inner_text()
        boton.click()
        pagina.clock.run_for(950)
        boton.click()
        expect(boton).to_have_text("Continuar")
        actual = seleccion.get_attribute("style")
        self.assertNotEqual(marca, actual)
        pagina.clock.run_for(1100)
        self.assertEqual(actual, seleccion.get_attribute("style"))
        boton.click()
        pagina.clock.run_for(15100)
        expect(boton).to_have_text("Repetir")
        self.assertEqual(prediccion, pagina.locator("#ranks").inner_text())

    def test_indice_invalido_y_ultimo_ejemplo(self):
        entrada = self.page.locator("#sampleId")
        entrada.fill("10000")
        expect(self.page.locator("#sampleError")).to_be_visible()
        expect(self.page.locator("#truth")).to_have_text("Camisa")
        entrada.fill("9999")
        expect(self.page.locator("#sampleError")).to_be_hidden()
        expect(self.page.locator("#truth")).to_have_text("Sandalia")

    def test_elegir_zona_con_raton_y_teclado(self):
        pagina = self.page
        pagina.clock.install()
        zona = pagina.locator("#zone")
        imagen = pagina.locator("#inputMap")
        clases = pagina.locator("#ranks").inner_text()
        pagina.locator("#play").click()
        imagen.click(position={"x": 2, "y": 2})
        expect(zona).to_have_value("0")
        expect(zona).to_be_focused()
        expect(pagina.locator("#play")).to_have_attribute("aria-pressed", "false")
        pagina.clock.run_for(1200)
        expect(zona).to_have_value("0")
        zona.press("ArrowUp")
        zona.press("ArrowLeft")
        expect(zona).to_have_value("0")
        zona.press("ArrowRight")
        zona.press("ArrowDown")
        expect(zona).to_have_value("8")
        expect(zona).to_have_attribute("aria-valuetext", "Fila 2, columna 2. Máximo " + pagina.locator("#maximum").inner_text())
        zona.press("End")
        zona.press("ArrowRight")
        zona.press("ArrowDown")
        expect(zona).to_have_value("48")
        self.assertEqual(clases, pagina.locator("#ranks").inner_text())
