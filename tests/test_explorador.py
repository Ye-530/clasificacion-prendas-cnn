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

    def test_recorrido_y_prediccion_de_dos_prendas(self):
        pagina = self.page
        expect(pagina.locator("#route button")).to_have_text([
            "Conv2d 1", "ReLU 1", "MaxPool 1", "Conv2d 2", "ReLU 2", "MaxPool 2",
            "Flatten", "Linear", "Softmax"
        ])
        expect(pagina.locator("#liveGuess")).to_contain_text("Camisa · 65,8 %")
        pagina.get_by_role("button", name="Caso 40").click()
        expect(pagina.locator("#liveGuess")).to_contain_text("Polera/top · 85,7 %")
        pagina.locator("#reveal").click()
        expect(pagina.locator("#actual")).to_contain_text("Camisa")
        pagina.locator("#route button").last.click()
        pagina.locator(".detail > summary").click()
        expect(pagina.locator("#bars .prob")).to_have_count(10)
        expect(pagina.locator("#bars .prob").first).to_contain_text("85,7 %")

    def test_mascarilla_movil_y_restauracion(self):
        pagina = self.page
        original = pagina.locator("#liveGuess").inner_text()
        lienzo = pagina.locator("#original")
        pixeles = lienzo.evaluate("canvas => canvas.toDataURL()")
        pagina.locator("#maskToggle").click()
        expect(pagina.locator("#maskBox")).to_be_visible()
        antes = pagina.locator("#maskBox").get_attribute("style")
        lienzo.press("ArrowRight")
        self.assertNotEqual(antes, pagina.locator("#maskBox").get_attribute("style"))
        self.assertNotEqual(pixeles, lienzo.evaluate("canvas => canvas.toDataURL()"))
        pagina.locator("#maskToggle").click()
        self.assertEqual(pixeles, lienzo.evaluate("canvas => canvas.toDataURL()"))
        expect(pagina.locator("#liveGuess")).to_have_text(original)

    def test_pausa_y_continuacion_del_parche(self):
        p = self.page
        p.clock.install()
        p.locator("#play").click()
        p.clock.run_for(320)
        expect(p.locator("#filmStatus")).to_contain_text("784 posiciones por mapa")
        p.locator("#play").click()
        pos = p.locator("#position").input_value()
        salida = p.locator("#scanOutput").evaluate("c => c.toDataURL()")
        p.clock.run_for(2000)
        expect(p.locator("#position")).to_have_value(pos)
        self.assertEqual(salida, p.locator("#scanOutput").evaluate("c => c.toDataURL()"))
        p.locator("#play").click()
        p.clock.run_for(400)
        expect(p.locator("#stepCaption")).to_have_text("Píxeles ÷ 255")
        p.clock.run_for(770)
        expect(p.locator("#stepCaption")).to_have_text("Productos")
        expect(p.locator("#opFoot")).to_contain_text("sesgo")
        p.clock.run_for(2200)
        expect(p.locator("#position")).to_have_value("783")
        expect(p.locator("#filmStatus")).to_contain_text("16 mapas de 28 × 28")

    def test_las_nueve_salidas_se_completan_antes_de_avanzar(self):
        p = self.page
        p.clock.install()
        p.locator("#play").click()
        # Incluye el tiempo necesario para leer el ejemplo y la salida completa en cada capa.
        limites = [783, 783, 195, 195, 195, 48, 1567, 1567, 9]
        completadas = {}
        anterior = {}
        for _ in range(125):
            p.clock.run_for(250)
            k, fase, pos, activo = p.evaluate("[scope.k, phase, frame, playing]")
            if not activo:
                break
            self.assertGreaterEqual(pos, anterior.get(k, 0))
            anterior[k] = pos
            if fase == "listo":
                completadas[k] = pos
        self.assertEqual(completadas, dict(enumerate(limites)))
        expect(p.locator("#route [data-done]")).to_have_count(9)
        expect(p.locator("#filmStatus")).to_have_text("Recorrido completo · Camisa · 65,8 %")
        expect(p.locator("#play")).to_have_text("↻ Repetir recorrido")
        p.locator("#play").click()
        expect(p.locator("#operationCount")).to_contain_text("Conv2d 1")
        expect(p.locator("#route [data-done]")).to_have_count(0)

    def test_filtro_posicion_y_teclado(self):
        p = self.page
        p.locator("#route button").nth(3).click()
        expect(p.locator("#sceneFilter option")).to_have_count(32)
        p.locator("#sceneFilter").select_option(index=31)
        p.locator("#scanInput").click(position={"x": 1, "y": 1})
        expect(p.locator("#position")).to_have_value("0")
        p.locator("#scanInput").press("ArrowRight")
        expect(p.locator("#position")).to_have_value("1")
        expect(p.locator("#resultSize")).to_contain_text("filtro 32")
        p.locator("#sampleId").fill("10000")
        p.locator("#sampleId").press("Enter")
        expect(p.locator("#sampleNum")).to_have_text("#4")
        p.locator("#sampleId").fill("9999")
        p.locator("#sampleId").press("Enter")
        expect(p.locator("#liveGuess")).to_contain_text("Sandalia")

    def test_movimiento_reducido_conserva_el_calculo(self):
        p = self.page
        p.emulate_media(reduced_motion="reduce")
        p.clock.install()
        p.locator("#play").click()
        p.clock.run_for(350)
        lienzo = p.locator("#motionLayer")
        self.assertTrue(lienzo.evaluate("c => !c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some(x => x)"))
        p.clock.run_for(1400)
        expect(p.locator("#stepCaption")).to_have_text("Productos")
