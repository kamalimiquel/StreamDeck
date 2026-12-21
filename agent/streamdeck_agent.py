#!/usr/bin/env python3
"""Agente StreamDeck — prototipo de la Fase C.

Sirve el panel (carpeta panel/) por HTTP, responde a las pulsaciones por JSON y
comprueba si la tablet esta enchufada a ESTE ordenador (unico criterio para
decir que este es el equipo activo del dock).

Solo biblioteca estandar: no hay dependencias que instalar en el ordenador.

Uso:
    python3 agent/streamdeck_agent.py --config config/agent.local.json

Seguridad (lo que este prototipo garantiza):
  - La tablet NUNCA envia comandos: envia el id de un boton. El agente resuelve
    ese id contra su propia configuracion; un id desconocido es un error 400.
  - Las acciones estan en una lista cerrada (run_action). Lo que no este ahi no
    se ejecuta, aunque el JSON lo pida.
  - Las rutas /api/* exigen el token del fichero de configuracion.
"""

import argparse
import hmac
import json
import os
import platform
import shlex
import shutil
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANEL_DIR = os.path.join(ROOT, "panel")

# Lista cerrada de acciones. `app.open` solo abre lo que este en cfg["apps"].
SAFE_ACTIONS = {
    "test.ping": "prueba segura: no se ha ejecutado nada",
    "test.clock": None,  # devuelve la hora del agente
    "app.open": None,    # resuelve cfg["apps"][target] y lo abre
    "window.close": None,  # cierra la ventana activa del escritorio
}


def machine_name(cfg=None):
    """Nombre real del ordenador donde corre el agente: es el que la tablet
    muestra como «ordenador conectado». `host_name` de la configuracion es solo
    un alias de cortesia y no sustituye al nombre de la maquina."""
    for valor in (socket.gethostname(), platform.node(), os.environ.get("COMPUTERNAME")):
        if valor and valor.strip():
            return valor.strip()
    return "ordenador"


def platform_key():
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"

STATIC_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".png": "image/png",
    ".svg": "image/svg+xml",
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


class DockWatcher:
    """¿Ve este ordenador la tablet en su bus USB? Se cachea para no invocar adb
    en cada peticion (adb tarda decenas de milisegundos)."""

    def __init__(self, serial, ttl=2.0, enabled=True):
        self.serial = serial
        self.ttl = ttl
        self.enabled = enabled
        self._lock = threading.Lock()
        self._at = 0.0
        self._state = {"seen": False, "reason": "sin comprobar"}

    def state(self):
        if not self.enabled:
            return {"seen": False, "reason": "comprobacion de dock desactivada"}
        with self._lock:
            if time.time() - self._at > self.ttl:
                self._state = self._probe()
                self._at = time.time()
            return dict(self._state)

    def _probe(self):
        adb = shutil.which("adb")
        if not adb:
            return {"seen": False, "reason": "adb no instalado en este ordenador"}
        try:
            out = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=5).stdout
        except Exception as exc:  # noqa: BLE001 - queremos el motivo, no reventar
            return {"seen": False, "reason": "adb fallo: %s" % exc}
        for line in out.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 2 and parts[0] == self.serial:
                return {"seen": parts[1] == "device", "reason": parts[1]}
        return {"seen": False, "reason": "la tablet no esta en este ordenador"}


class State:
    def __init__(self, cfg):
        self.cfg = cfg
        self.token = str(cfg["token"])
        self.machine = machine_name()
        # `host_name` queda como alias de cortesia; lo que se muestra es la maquina.
        self.host_name = cfg.get("host_name") or self.machine
        self.pages = load_json(self._pages_path())["pages"]
        self.buttons = {}
        for page in self.pages:
            for btn in page["buttons"]:
                self.buttons[btn["id"]] = (page["id"], btn)
        self.dock = DockWatcher(
            cfg.get("tablet_serial", ""),
            enabled=cfg.get("dock_check", "adb") == "adb",
        )
        # Si esta maquina no ve la tablet por USB, no es la del dock: no ejecutar
        # acciones (si no, se abren programas en el ordenador equivocado).
        self.require_dock = bool(cfg.get("require_dock", cfg.get("dock_check", "adb") == "adb"))
        self.last_press = None
        self.press_count = 0
        self.launcher = None  # inyectable en pruebas
        self.closer = None    # inyectable en pruebas (window.close)
        self.dedupe_window = float(cfg.get("dedupe_ms", 800)) / 1000.0
        self._last = {}
        self.started = time.time()
        self._log_lock = threading.Lock()

    def _pages_path(self):
        p = self.cfg.get("pages_file", "config/pages.json")
        return p if os.path.isabs(p) else os.path.join(ROOT, p)

    def log(self, text):
        line = "%s  %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), text)
        with self._log_lock:
            print(line, flush=True)

    def press(self, button_id):
        found = self.buttons.get(button_id)
        if not found:
            return 400, {"result": "error", "detail": "boton desconocido: %s" % button_id}
        page_id, btn = found
        action = btn.get("action") or {}
        if self.require_dock and not self.dock.state()["seen"]:
            self.log("rechazada  %-16s este ordenador no ve la tablet por USB" % button_id)
            return 409, {"result": "error",
                         "detail": "este ordenador no tiene la tablet en el dock"}
        ahora = time.time()
        if ahora - self._last.get(button_id, 0.0) < self.dedupe_window:
            self.log("duplicada  %-16s ignorada (menos de %d ms)" % (button_id, self.dedupe_window * 1000))
            return 200, {"result": "ok", "detail": "pulsacion duplicada ignorada"}
        self._last[button_id] = ahora
        self.press_count += 1
        self.last_press = {"id": button_id, "at": time.time(), "action": action.get("type")}
        outcome = run_action(action, self.cfg, self.launcher, self.closer)
        self.log("pulsacion %-16s pagina=%-10s accion=%-10s -> %s"
                 % (button_id, page_id, action.get("type"), outcome["result"]))
        return (200 if outcome["result"] == "ok" else 409), outcome

    def status(self):
        dock = self.dock.state()
        return {
            "host": self.machine,
            "alias": self.host_name,
            "active": bool(dock["seen"]),
            "dock": dock["reason"],
            "presses": self.press_count,
            "last_press": self.last_press,
            "uptime_s": round(time.time() - self.started, 1),
        }


def run_action(action, cfg=None, launcher=None, closer=None):
    """Lista cerrada: devuelve siempre un dict con result/detail.

    `launcher` y `closer` se inyectan en las pruebas para no tocar el escritorio.
    """
    kind = action.get("type")
    if kind not in SAFE_ACTIONS:
        return {"result": "error", "detail": "accion no autorizada: %r" % kind}
    if kind == "test.clock":
        return {"result": "ok", "detail": "hora del agente: " + time.strftime("%H:%M:%S")}
    if kind == "app.open":
        return open_app(action.get("target"), cfg or {}, launcher)
    if kind == "window.close":
        return close_active_window(closer)
    return {"result": "ok", "detail": SAFE_ACTIONS[kind]}


def hypr_signature(runtime=None):
    """Firma de la instancia de Hyprland: el nombre del directorio de $XDG_RUNTIME_DIR/hypr."""
    runtime = runtime or os.environ.get("XDG_RUNTIME_DIR") or "/run/user/%d" % os.getuid()
    base = os.path.join(runtime, "hypr")
    try:
        instancias = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))
    except OSError:
        return ""
    return instancias[0] if instancias else ""


def run_capture(cmd, env=None):
    """Ejecuta y devuelve (codigo, salida). Separa el proceso del agente."""
    proc = subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=8)
    return proc.returncode, proc.stdout.decode("utf-8", "replace").strip()


def close_active_window(closer=None):
    """Cierra la ventana que tenga el foco en el escritorio de este ordenador.

    La tablet no manda comandos: esto es una accion cerrada y sin argumentos, y
    solo actua sobre la ventana activa del equipo que tiene la tablet en el dock.
    """
    if platform_key() == "windows":
        return {"result": "error",
                "detail": "window.close aun no tiene adaptador para Windows"}
    run = closer or run_capture
    env = session_env() or os.environ.copy()
    if shutil.which("hyprctl"):
        firma = env.get("HYPRLAND_INSTANCE_SIGNATURE") or hypr_signature(env.get("XDG_RUNTIME_DIR"))
        if firma:
            env = dict(env, HYPRLAND_INSTANCE_SIGNATURE=firma)
            # Hyprland >= 0.5x con configuracion Lua: el dispatcher va en Lua.
            # En versiones anteriores el nombre clasico sigue siendo killactive.
            for dispatcher in ("hl.dsp.window.close()", "killactive"):
                codigo, salida = run(["hyprctl", "dispatch", dispatcher], env)
                if codigo == 0 and (salida == "" or salida.splitlines()[0].strip() == "ok"):
                    return {"result": "ok", "detail": "ventana activa cerrada"}
        return {"result": "error", "detail": "no hay ventana activa que cerrar"}
    for herramienta, args in (("xdotool", ["getactivewindow", "windowkill"]),
                              ("wmctrl", ["-c", ":ACTIVE:"])):
        if shutil.which(herramienta):
            codigo, salida = run([herramienta] + args, env)
            if codigo == 0:
                return {"result": "ok", "detail": "ventana activa cerrada"}
            return {"result": "error", "detail": "no se pudo cerrar: " + salida}
    return {"result": "error",
            "detail": "sin herramienta para cerrar ventanas (hyprctl, wmctrl o xdotool)"}


def open_app(target, cfg, launcher=None):
    """Abre una aplicacion o una URL de la lista blanca del agente."""
    apps = cfg.get("apps") or {}
    if not target or target not in apps:
        return {"result": "error", "detail": "aplicacion no autorizada: %r" % target}
    adap = (apps[target] or {}).get(platform_key())
    if not adap:
        return {"result": "error", "detail": "sin adaptador para %s en %r" % (platform_key(), target)}
    # Comprobacion opcional: si el programa no esta, decirlo en vez de fallar en silencio.
    probe = adap.get("probe")
    if probe:
        try:
            listo = subprocess.run(probe, shell=True, capture_output=True, timeout=8)
        except Exception as exc:  # noqa: BLE001
            return {"result": "error", "detail": "no se pudo comprobar %r: %s" % (target, exc)}
        if listo.returncode != 0:
            motivo = (listo.stderr or listo.stdout or b"").decode("utf-8", "replace").strip().splitlines()
            return {"result": "error",
                    "detail": "no instalado: %s%s" % (target, (": " + motivo[-1]) if motivo else "")}
    if adap.get("url"):
        cmd = ["xdg-open", adap["url"]] if platform_key() != "windows" else ["cmd", "/c", "start", "", adap["url"]]
        nombre = adap["url"]
    elif adap.get("cmd"):
        cmd = shlex.split(adap["cmd"], posix=(platform_key() != "windows"))
        nombre = adap["cmd"]
    else:
        return {"result": "error", "detail": "adaptador vacio para %r" % target}
    run = launcher or default_launcher
    try:
        run(cmd)
    except Exception as exc:  # noqa: BLE001
        return {"result": "error", "detail": "no se pudo abrir %r: %s" % (target, exc)}
    return {"result": "ok", "detail": "abriendo %s (%s)" % (target, nombre)}


def session_env():
    """Entorno para lanzar apps graficas aunque el agente se haya arrancado sin
    sesion (p. ej. desde un shell sin WAYLAND_DISPLAY): busca el socket de
    Wayland del usuario y lo pone.

    En Windows no hay nada que arreglar: se hereda el entorno del servicio."""
    if platform_key() != "linux":
        return None
    env = os.environ.copy()
    runtime = env.get("XDG_RUNTIME_DIR") or "/run/user/%d" % os.getuid()
    env["XDG_RUNTIME_DIR"] = runtime
    env.setdefault("DBUS_SESSION_BUS_ADDRESS", "unix:path=%s/bus" % runtime)
    if not env.get("WAYLAND_DISPLAY") and not env.get("DISPLAY"):
        try:
            sockets = sorted(f for f in os.listdir(runtime) if f.startswith("wayland-") and not f.endswith(".lock"))
        except OSError:
            sockets = []
        if sockets:
            env["WAYLAND_DISPLAY"] = sockets[0]
    return env


def default_launcher(cmd):
    extra = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL,
             "stderr": subprocess.DEVNULL, "env": session_env()}
    if platform_key() == "windows":
        # que el programa no muera con el agente y no herede su consola
        extra["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0)
    else:
        extra["start_new_session"] = True
    subprocess.Popen(cmd, **extra)


class Handler(BaseHTTPRequestHandler):
    server_version = "StreamDeck/0.1"
    state = None  # lo inyecta make_server

    # --- utilidades -------------------------------------------------------
    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, rel):
        rel = os.path.normpath(rel).lstrip("/")
        path = os.path.join(PANEL_DIR, rel)
        if not path.startswith(PANEL_DIR) or not os.path.isfile(path):
            return self._send_json(404, {"result": "error", "detail": "no existe"})
        ext = os.path.splitext(path)[1].lower()
        with open(path, "rb") as fh:
            body = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", STATIC_TYPES.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        # Sin cache: el navegador de la tablet se queda con la version vieja del
        # panel y hay que reiniciarlo a mano. Mejor refetch siempre.
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self, query):
        token = self.headers.get("X-StreamDeck-Token") or (query.get("t") or [""])[0]
        return bool(token) and hmac.compare_digest(str(token), self.state.token)

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 4096:
            return None
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None

    # --- rutas ------------------------------------------------------------
    def do_GET(self):  # noqa: N802 - API de BaseHTTPRequestHandler
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        path = parsed.path
        if path in ("/", "/index.html"):
            return self._send_file("index.html")
        if path.startswith("/api/"):
            if not self._authorized(query):
                return self._send_json(401, {"result": "error", "detail": "token invalido"})
            if path == "/api/config":
                return self._send_json(200, {
                    "host": self.state.machine,
                    "alias": self.state.host_name,
                    "panel": load_json(self.state._pages_path()).get("panel", {}),
                    "pages": self.state.pages,
                })
            if path == "/api/status":
                return self._send_json(200, self.state.status())
            return self._send_json(404, {"result": "error", "detail": "ruta desconocida"})
        return self._send_file(path)

    def do_POST(self):  # noqa: N802
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if parsed.path != "/api/press":
            return self._send_json(404, {"result": "error", "detail": "ruta desconocida"})
        if not self._authorized(query):
            return self._send_json(401, {"result": "error", "detail": "token invalido"})
        payload = self._body()
        if not isinstance(payload, dict) or "id" not in payload:
            return self._send_json(400, {"result": "error", "detail": "falta el id del boton"})
        code, outcome = self.state.press(str(payload["id"]))
        return self._send_json(code, outcome)

    def log_message(self, fmt, *args):
        # Registro de acceso sin el token: la query se recorta antes de escribir.
        message = fmt % args
        if "?" in message:
            message = message.split("?")[0] + " (query oculta)"
        state = getattr(self, "state", None)
        if state is not None:
            state.log("http  " + message)


def make_server(cfg):
    state = State(cfg)
    handler = type("BoundHandler", (Handler,), {"state": state})
    httpd = ThreadingHTTPServer((cfg.get("listen", "0.0.0.0"), int(cfg["port"])), handler)
    return httpd, state


def main(argv=None):
    ap = argparse.ArgumentParser(description="Agente StreamDeck (prototipo Fase C)")
    ap.add_argument("--config", default=os.path.join(ROOT, "config", "agent.local.json"))
    args = ap.parse_args(argv)
    cfg = load_json(args.config)
    try:
        httpd, state = make_server(cfg)
    except OSError as exc:
        puerto = cfg.get("port")
        print("ERROR: no se pudo abrir el puerto %s (%s).\n"
              "       ¿Hay otro servicio usandolo? Comprueba con: ss -ltnp | grep :%s\n"
              "       y cambia \"port\" en %s." % (puerto, exc, puerto, args.config), file=sys.stderr)
        return 2
    state.log("agente escuchando en %s:%s como %r" % (cfg.get("listen", "0.0.0.0"), cfg["port"], state.host_name))
    state.log("botones cargados: %d" % len(state.buttons))
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        state.log("parando")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    sys.exit(main())
