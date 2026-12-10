"""Pruebas del explorador local con Playwright y Chromium."""
import os
from datetime import datetime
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
        self.assertGreater(int(p.locator("#position").input_value()), int(pos) + 90)
        expect(p.locator("#stepCaption")).to_have_text("Pesos del filtro")

    def test_avance_uniforme_y_nueve_salidas_completas(self):
        p = self.page
        p.clock.install(time=datetime(2026, 1, 1, 12))
        p.clock.pause_at(datetime(2026, 1, 1, 12, 1))
        # Observa los mismos cuadros que el navegador llega a presentar.
        p.evaluate("""() => {
          window.ultimos = new Map();
          document.querySelector("#play").click();
          function observe(){
            if(!playing)return;
            ultimos.set(scope.k, frame);
            requestAnimationFrame(observe);
          }
          requestAnimationFrame(observe);
        }""")
        for k in range(9):
            for quarter in range(1, 5):
                # La última muestra se toma justo antes de pasar a la siguiente operación.
                p.clock.run_for(600 if quarter < 4 else 460)
                capa, proporcion = p.evaluate("[scope.k, (frame + 1) / scope.count]")
                self.assertEqual(capa, k)
                self.assertAlmostEqual(proporcion, min(quarter / 4, .94), delta=.11)
            p.clock.run_for(140)
        p.clock.run_for(60)
        self.assertEqual(p.evaluate("Array.from(ultimos.values())"),
                         [783, 783, 195, 195, 195, 48, 1567, 1567, 9])
        expect(p.locator("#route [data-done]")).to_have_count(9)
        expect(p.locator("#filmStatus")).to_have_text("Recorrido completo · Camisa · 65,8 %")
        expect(p.locator("#play")).to_have_text("↻ Repetir recorrido")
        p.locator("#play").click()
        expect(p.locator("#operationCount")).to_contain_text("Conv2d 1")
        expect(p.locator("#route [data-done]")).to_have_count(0)

    def test_arrastrar_ver_calculo_y_retomar_desde_la_seleccion(self):
        p = self.page
        p.clock.install()
        p.locator("#play").click()
        p.clock.run_for(320)
        mapa = p.locator("#scanOutput")
        rect = mapa.bounding_box()
        def punto(x, y):
            return (rect["x"] + x * rect["width"], rect["y"] + y * rect["height"])
        p.mouse.move(*punto(.12, .2))
        p.mouse.down()
        p.mouse.move(*punto(.63, .69), steps=5)
        p.mouse.up()
        pos = 19 * 28 + 17
        expect(p.locator("#position")).to_have_value(str(pos))
        expect(p.locator("#play")).to_have_text("▶ Continuar")
        p.clock.run_for(600)
        expect(p.locator("#stepCaption")).to_have_text("Pesos del filtro")
        p.clock.run_for(1020)
        expect(p.locator("#stepCaption")).to_have_text("Productos")
        expect(p.locator("#opFoot")).to_contain_text("sesgo")
        expect(p.locator("#position")).to_have_value(str(pos))
        p.locator("#play").click()
        p.clock.run_for(125)
        resumed = int(p.locator("#position").input_value())
        self.assertLess(pos, resumed)
        self.assertLess(resumed, pos + 65)

    def test_cambiar_filtro_durante_barrido_y_explorar_linear(self):
        p = self.page
        p.clock.install()
        p.locator("#route button").nth(3).click()
        p.locator("#play").click()
        p.clock.run_for(900)
        before = int(p.locator("#position").input_value())
        bank = p.locator("#channelBank")
        box = bank.bounding_box()
        bank.click(position={"x": int(box["width"]*.97), "y": int(box["height"]*.75)})
        expect(p.locator("#sceneFilter")).to_have_value("31")
        expect(p.locator("#play")).to_have_attribute("aria-pressed","true")
        p.clock.run_for(160)
        self.assertGreater(int(p.locator("#position").input_value()),before)
        p.locator("#route button").nth(7).click()
        p.locator("#scanOutput").click(position={"x":20,"y":5})
        self.assertEqual(p.evaluate("scope.top"),0)
        expect(p.locator("#opFoot")).to_contain_text("Polera/top")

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
        p.locator("#inspectFrame").click()
        expect(p.locator("#play")).to_have_text("▶ Continuar")
        expect(p.locator("#stepCaption")).to_have_text("Productos")
