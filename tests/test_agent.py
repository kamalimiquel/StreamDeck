#!/usr/bin/env python3
"""Pruebas del agente StreamDeck (Fase C).

Se levanta el servidor real en un puerto libre y se le habla por HTTP, sin
mocks: lo que se prueba es el mismo codigo que corre en el escritorio.

    /usr/bin/python3 -m unittest discover -s tests -v
"""

import importlib.util
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = "token-de-prueba"


def load_agent_module():
    path = os.path.join(ROOT, "agent", "streamdeck_agent.py")
    spec = importlib.util.spec_from_file_location("streamdeck_agent", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


agent = load_agent_module()


class AgentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cfg = {
            "listen": "127.0.0.1",
            "port": 0,
            "token": TOKEN,
            "tablet_serial": "3004e0b32d129100",
            "host_name": "Maquina de prueba",
            "dock_check": "off",
            "pages_file": os.path.join(ROOT, "config", "pages.json"),
            "apps": {
                "maps": {"linux": {"url": "https://www.google.com/maps"}},
                "calc": {"linux": {"cmd": "galculator"}},
            },
        }
        fd, cls.cfg_path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as fh:
            json.dump(cfg, fh)
        cls.httpd, cls.state = agent.make_server(cfg)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        os.unlink(cls.cfg_path)

    # --- utilidades -------------------------------------------------------
    def setUp(self):
        # Cada prueba empieza sin memoria de pulsaciones: si no, el antirrebote
        # de 800 ms hace que una prueba interfiera con la siguiente.
        self.state._last.clear()

    def url(self, path):
        return "http://127.0.0.1:%d%s" % (self.port, path)

    def get(self, path, token=TOKEN):
        req = urllib.request.Request(self.url(path))
        if token:
            req.add_header("X-StreamDeck-Token", token)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()

    def post(self, path, payload, token=TOKEN):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.url(path), data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        if token:
            req.add_header("X-StreamDeck-Token", token)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    # --- pruebas ----------------------------------------------------------
    def test_panel_se_sirve(self):
        status, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn(b"StreamDeck", body)

    def test_api_sin_token_da_401(self):
        status, body = self.get("/api/config", token=None)
        self.assertEqual(status, 401)
        self.assertIn(b"token", body)

    def test_api_con_token_devuelve_paginas(self):
        status, body = self.get("/api/config")
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(status, 200)
        self.assertEqual(data["host"], agent.machine_name())
        self.assertEqual(data["alias"], "Maquina de prueba")
        self.assertEqual([p["id"] for p in data["pages"]], ["principal", "pagina2"])
        self.assertEqual(len(data["pages"][0]["buttons"]), 12)

    def test_boton_desconocido_es_400(self):
        status, data = self.post("/api/press", {"id": "rm -rf /"})
        self.assertEqual(status, 400)
        self.assertEqual(data["result"], "error")
        self.assertIn("desconocido", data["detail"])

    def test_boton_de_prueba_se_ejecuta(self):
        status, data = self.post("/api/press", {"id": "prueba"})
        self.assertEqual(status, 200)
        self.assertEqual(data["result"], "ok")
        self.assertIn("no se ha ejecutado nada", data["detail"])

    def test_accion_no_autorizada_en_config_no_se_ejecuta(self):
        era = self.state.buttons["prueba"]
        pagina, boton = era
        original = dict(boton["action"])
        boton["action"] = {"type": "shell.run", "cmd": "id"}
        try:
            status, data = self.post("/api/press", {"id": "prueba"})
            self.assertEqual(status, 409)
            self.assertEqual(data["result"], "error")
            self.assertIn("no autorizada", data["detail"])
        finally:
            boton["action"] = original

    def test_status_dice_quien_es_y_si_esta_activo(self):
        status, body = self.get("/api/status")
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(status, 200)
        self.assertEqual(data["host"], agent.machine_name())
        self.assertEqual(data["alias"], "Maquina de prueba")
        self.assertFalse(data["active"])
        self.assertIsInstance(data["presses"], int)

    def test_no_sale_de_la_carpeta_panel(self):
        # ruta codificada: urllib no la normaliza antes de enviarla
        status, _ = self.get("/..%2fagent%2fstreamdeck_agent.py")
        self.assertEqual(status, 404)

    def test_token_por_parametro_tambien_vale(self):
        status, body = self.get("/api/status?t=" + TOKEN, token=None)
        self.assertEqual(status, 200)
        self.assertIn(b"Maquina de prueba", body)

    def test_iconos_se_sirven(self):
        # Se leen los iconos que pide la configuracion real: si un boton lleva
        # "icon": "x", tiene que existir panel/icons/x.png.
        with open(os.path.join(ROOT, "config", "pages.json"), encoding="utf-8") as fh:
            paginas = json.load(fh)["pages"]
        nombres = sorted({b["icon"] for p in paginas for b in p["buttons"] if b.get("icon")})
        self.assertTrue(nombres, "ninguna pagina declara iconos")
        for nombre in nombres:
            status, body = self.get("/icons/%s.png" % nombre)
            self.assertEqual(status, 200, "falta el icono %s" % nombre)
            self.assertTrue(body.startswith(b"\x89PNG"), "%s no es un PNG" % nombre)

    def test_toque_repetido_no_ejecuta_dos_veces(self):
        llamadas = []
        self.state.launcher = llamadas.append
        try:
            s1, d1 = self.post("/api/press", {"id": "calc"})
            s2, d2 = self.post("/api/press", {"id": "calc"})
        finally:
            self.state.launcher = None
        self.assertEqual(s1, 200)
        self.assertEqual(d1["result"], "ok")
        self.assertEqual(s2, 200)
        self.assertIn("duplicada", d2["detail"])
        self.assertEqual(len(llamadas), 1)


class AppOpenTest(unittest.TestCase):
    """app.open: lista blanca en el agente y comando que se construye."""

    cfg = {
        "apps": {
            "maps": {"linux": {"url": "https://www.google.com/maps"},
                     "windows": {"url": "https://www.google.com/maps"}},
            "calc": {"linux": {"cmd": "galculator"}, "windows": {"cmd": "calc.exe"}},
            "roto": {"linux": {}},
        }
    }

    def setUp(self):
        self.calls = []
        self.launcher = lambda cmd: self.calls.append(cmd)

    def test_url_va_por_xdg_open(self):
        out = agent.run_action({"type": "app.open", "target": "maps"}, self.cfg, self.launcher)
        self.assertEqual(out["result"], "ok")
        self.assertEqual(self.calls, [["xdg-open", "https://www.google.com/maps"]])

    def test_cmd_se_parte_en_argumentos(self):
        out = agent.run_action({"type": "app.open", "target": "calc"}, self.cfg, self.launcher)
        self.assertEqual(out["result"], "ok")
        self.assertEqual(self.calls, [["galculator"]])

    def test_objetivo_desconocido_no_ejecuta_nada(self):
        out = agent.run_action({"type": "app.open", "target": "terminal"}, self.cfg, self.launcher)
        self.assertEqual(out["result"], "error")
        self.assertIn("no autorizada", out["detail"])
        self.assertEqual(self.calls, [])

    def test_adaptador_vacio_es_error(self):
        out = agent.run_action({"type": "app.open", "target": "roto"}, self.cfg, self.launcher)
        self.assertEqual(out["result"], "error")
        self.assertEqual(self.calls, [])

    def test_probe_fallido_dice_no_instalado(self):
        cfg = {"apps": {"isaac": {"linux": {"cmd": "isaac-sim", "probe": "exit 7"}}}}
        out = agent.run_action({"type": "app.open", "target": "isaac"}, cfg, self.launcher)
        self.assertEqual(out["result"], "error")
        self.assertIn("no instalado", out["detail"])
        self.assertEqual(self.calls, [])

    def test_probe_correcto_abre(self):
        cfg = {"apps": {"ok": {"linux": {"cmd": "galculator", "probe": "true"}}}}
        out = agent.run_action({"type": "app.open", "target": "ok"}, cfg, self.launcher)
        self.assertEqual(out["result"], "ok")
        self.assertEqual(self.calls, [["galculator"]])


class DockGuardTest(unittest.TestCase):
    """Sin la tablet en el USB de este ordenador, no se ejecuta nada."""

    def test_no_ejecuta_si_la_tablet_no_esta_en_este_equipo(self):
        cfg = {
            "token": "x",
            "host_name": "prueba",
            "dock_check": "adb",
            "require_dock": True,
            "tablet_serial": "serial-que-no-existe",
            "pages_file": os.path.join(ROOT, "config", "pages.json"),
            "apps": {"maps": {"linux": {"url": "https://www.google.com/maps"}}},
        }
        estado = agent.State(cfg)
        llamadas = []
        estado.launcher = llamadas.append
        code, salida = estado.press("calc")
        self.assertEqual(code, 409)
        self.assertIn("dock", salida["detail"])
        self.assertEqual(llamadas, [], "no deberia haber abierto nada")


class WindowCloseTest(unittest.TestCase):
    """window.close: accion cerrada, sin argumentos, sobre la ventana activa."""

    def test_cierra_con_el_primer_dispatcher_que_responda(self):
        comandos = []

        def falso(cmd, env=None):
            comandos.append(cmd)
            return 0, "ok"

        out = agent.run_action({"type": "window.close"}, {}, None, falso)
        self.assertEqual(out["result"], "ok")
        self.assertEqual(comandos, [["hyprctl", "dispatch", "hl.dsp.window.close()"]])

    def test_si_falla_el_primero_prueba_el_clasico(self):
        comandos = []

        def falso(cmd, env=None):
            comandos.append(cmd)
            return 0, "ok" if len(comandos) > 1 else "error: sin ventana"

        out = agent.run_action({"type": "window.close"}, {}, None, falso)
        self.assertEqual(out["result"], "ok")
        self.assertEqual([c[-1] for c in comandos], ["hl.dsp.window.close()", "killactive"])

    def test_sin_ventana_lo_dice(self):
        out = agent.run_action({"type": "window.close"}, {}, None, lambda cmd, env=None: (1, "error"))
        self.assertEqual(out["result"], "error")
        self.assertIn("ventana", out["detail"])

    def test_la_accion_no_admite_argumentos(self):
        # el boton solo lleva el tipo: no hay forma de cerrar "otra" ventana
        self.assertIn("window.close", agent.SAFE_ACTIONS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
