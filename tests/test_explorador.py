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

    def test_cambiar_de_prenda_y_revelar_la_clase(self):
        expect(self.page.locator("#pageTitle")).to_have_text("De píxeles a prendas")
        expect(self.page.locator("#atlasGuess")).to_have_text("Camisa")
        expect(self.page.locator("#quickMask")).to_be_hidden()
        self.page.locator("#sampleHeading").click()
        self.page.get_by_role("button", name="Mostrar prenda 40", exact=True).click()
        expect(self.page.locator("#atlasId")).to_be_hidden()
        self.page.locator("#extra summary").click()
        expect(self.page.locator("#atlasGuess")).to_have_text("Polera/top")
        self.page.locator("#atlasReveal").click()
        expect(self.page.locator("#atlasActual")).to_contain_text("Camisa")

    def test_filtro_y_mascara_se_conservan_al_cambiar_de_vista(self):
        self.page.locator("#extra summary").click()
        self.page.locator("#quickMask").click()
        expect(self.page.locator("#impact")).to_contain_text("65,8 %")
        self.page.locator("#stations button").nth(1).click()
        self.page.locator("#frontFilter").focus()
        self.page.keyboard.press("End")
        self.page.locator("#openStop").click()
        expect(self.page.locator("#resultSize")).to_contain_text("filtro 16")
        expect(self.page.locator("#changeChart")).to_be_visible()
        self.page.locator("#overviewBtn").click()
        self.page.locator("#quickMask").click()
        expect(self.page.locator("#atlasPct")).to_contain_text("65,8 %")

    def test_el_recorrido_se_puede_pausar_y_repetir(self):
        self.page.clock.install()
        boton = self.page.locator("#tour")
        boton.click()
        self.page.clock.run_for(900)
        boton.click()
        expect(boton).to_have_text("Continuar")
        lienzo = self.page.locator("#filmCanvas")
        fotograma = lienzo.evaluate("canvas => canvas.toDataURL()")
        self.page.clock.run_for(1000)
        self.assertEqual(fotograma, lienzo.evaluate("canvas => canvas.toDataURL()"))
        boton.click()
        self.page.clock.run_for(20100)
        expect(self.page.locator("#rankings")).to_be_visible()
        expect(self.page.locator("#rankings .rankLine")).to_have_count(3)
        expect(boton).to_have_text("Volver a ver")
        boton.click()
        expect(self.page.locator("#sceneCount")).to_have_text("Etapa 1 de 5")
