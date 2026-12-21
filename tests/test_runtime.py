#!/usr/bin/env python3
"""Pruebas del runtime de Linux (scripts/linux_runtime.py).

No tocan ni adb ni la tablet: el vigilante se prueba con un estado y un abridor
inyectados, que es justo la logica que puede equivocarse.

    /usr/bin/python3 -m unittest discover -s tests -v
"""

import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_runtime():
    path = os.path.join(ROOT, "scripts", "linux_runtime.py")
    spec = importlib.util.spec_from_file_location("linux_runtime", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


runtime_mod = load_runtime()


class UrlTest(unittest.TestCase):
    def test_url_con_ip_y_token(self):
        cfg = {"port": 8770, "token": "abc"}
        self.assertEqual(runtime_mod.panel_url(cfg, "192.168.1.173"),
                         "http://192.168.1.173:8770/?t=abc")

    def test_sin_token_no_hay_url(self):
        self.assertEqual(runtime_mod.panel_url({"port": 8770, "token": ""}, "1.2.3.4"), "")

    def test_sin_ip_no_hay_url(self):
        self.assertEqual(runtime_mod.panel_url({"port": 8770, "token": "abc"}, ""), "")


class RuntimeTest(unittest.TestCase):
    """El vigilante abre el panel una vez al aparecer la tablet y no en bucle."""

    cfg = {"tablet_serial": "S", "port": 8770, "token": "abc"}

    def build(self, estado, url="http://192.168.1.10:8770/?t=abc", navegador=True):
        abiertas = []
        self.navegador = {"valor": navegador}
        r = runtime_mod.Runtime(
            self.cfg,
            adb="/usr/bin/adb",
            url_fn=lambda: url,
            opener=lambda u: (abiertas.append(u), (True, "Starting"))[1],
            state_fn=lambda: estado["valor"],
            browser_fn=lambda: self.navegador["valor"],
            cooldown=0,
        )
        return r, abiertas

    def test_abre_al_aparecer_y_no_repite(self):
        estado = {"valor": "ausente"}
        r, abiertas = self.build(estado)
        self.assertEqual(r.paso(), "")
        estado["valor"] = "device"
        self.assertIn("panel abierto", r.paso())
        self.assertEqual(abiertas, ["http://192.168.1.10:8770/?t=abc"])
        self.assertEqual(r.paso(), "", "no se reabre en cada vuelta")

    def test_reabre_al_reconectar(self):
        estado = {"valor": "device"}
        r, abiertas = self.build(estado)
        r.paso()
        estado["valor"] = "ausente"
        r.paso()
        estado["valor"] = "device"
        r.paso()
        self.assertEqual(len(abiertas), 2)

    def test_reabre_si_el_navegador_murio(self):
        estado = {"valor": "device"}
        r, abiertas = self.build(estado)
        r.paso()
        self.navegador["valor"] = False      # se cerro / se reinicio la tablet
        self.assertIn("panel abierto", r.paso())
        self.assertEqual(len(abiertas), 2)

    def test_reabre_si_cambia_la_ip(self):
        estado = {"valor": "device"}
        r, abiertas = self.build(estado)
        r.paso()
        r.url_fn = lambda: "http://192.168.1.99:8770/?t=abc"
        r.paso()
        self.assertEqual(len(abiertas), 2)

    def test_tablet_sin_autorizar_no_abre_nada(self):
        estado = {"valor": "unauthorized"}
        r, abiertas = self.build(estado)
        self.assertIn("unauthorized", r.paso())
        self.assertEqual(abiertas, [])

    def test_sin_adb_avisa_una_sola_vez(self):
        r = runtime_mod.Runtime(self.cfg, adb=None, state_fn=lambda: "device")
        r.adb = None
        self.assertIn("adb", r.paso())
        self.assertEqual(r.paso(), "")

    def test_si_falla_el_abridor_lo_cuenta_y_reintenta(self):
        estado = {"valor": "ausente"}
        intentos = []
        r = runtime_mod.Runtime(
            self.cfg,
            adb="/usr/bin/adb",
            url_fn=lambda: "http://192.168.1.10:8770/?t=abc",
            opener=lambda u: (intentos.append(u), (False, "error: device offline"))[1],
            state_fn=lambda: estado["valor"],
            browser_fn=lambda: True,
            cooldown=0,
        )
        estado["valor"] = "device"
        self.assertIn("no se pudo abrir", r.paso())
        r.paso()
        self.assertEqual(len(intentos), 2, "mientras falle, reintenta")


if __name__ == "__main__":
    unittest.main(verbosity=2)
