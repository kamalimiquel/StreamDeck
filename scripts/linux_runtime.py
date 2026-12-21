#!/usr/bin/env python3
"""Runtime del panel en Linux: abre la tablet en ESTE ordenador cuando la ve por USB.

Equivalente al `scripts/windows_runtime.py` del despliegue de Windows. Cada tres
segundos mira si la tablet aparece en el `adb` de esta maquina. Cuando aparece
-en el dock- (o cuando cambia la IP LAN de este equipo), abre Lightning en la
tablet apuntando al panel de aqui, con el token de la configuracion local. Asi
el panel funciona sin tocar nada al mover la tablet de un ordenador a otro.

Solo biblioteca estandar.

Uso:
    python3 scripts/linux_runtime.py --config config/agent.local.json
    python3 scripts/linux_runtime.py --once      # una pasada, para pruebas
"""

import argparse
import os
import socket
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = "acr.browser.lightning"   # Lightning: el unico navegador usable en 4.2.2


def load_json(path):
    import json
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def adb_binary(cfg):
    ruta = (cfg or {}).get("adb_path")
    if ruta and os.path.exists(ruta):
        return ruta
    import shutil
    return shutil.which("adb")


def lan_ip(target="192.168.1.1"):
    """IP de este equipo en la red de la tablet.

    Se pregunta al sistema por la ruta hacia la puerta de enlace (un socket UDP
    no envia nada) y, si no hay red, se cae al nombre del equipo."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(0.5)
            sock.connect((target, 9))
            return sock.getsockname()[0]
    except OSError:
        return ""


def panel_url(cfg, ip=None):
    """URL que tiene que abrir la tablet: la IP de este equipo y su token.

    `ip=None` la deduce; `ip=""` significa «no hay red», y entonces no hay URL."""
    if ip is None:
        ip = lan_ip((cfg or {}).get("gateway") or "192.168.1.1")
    puerto = int((cfg or {}).get("port", 8770))
    token = (cfg or {}).get("token", "")
    if not ip or not token:
        return ""
    return "http://%s:%d/?t=%s" % (ip, puerto, token)


def tablet_state(adb, serial):
    """('device' | 'unauthorized' | 'offline' | 'ausente'), segun `adb devices`."""
    try:
        out = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return "ausente"
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[0] == serial:
            return parts[1]
    return "ausente"


def browser_running(adb, serial):
    """¿Esta corriendo el navegador de la tablet? (no importa si en segundo plano)."""
    try:
        out = subprocess.run([adb, "-s", serial, "shell", "ps"],
                             capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return True    # ante la duda, no relanzar
    return PKG in out


def open_panel(adb, serial, url):
    """Abre el panel en la tablet con una sola pestaña.

    Primero cierra el navegador: cada `am start` con una URL distinta abre
    pestaña nueva (y cada pestaña sondea /api/status por su cuenta)."""
    subprocess.run([adb, "-s", serial, "shell", "am", "force-stop", PKG],
                   capture_output=True, text=True, timeout=10)
    time.sleep(1)
    orden = ("am start -a android.intent.action.VIEW -d '%s' %s" % (url, PKG))
    proc = subprocess.run([adb, "-s", serial, "shell", orden],
                          capture_output=True, text=True, timeout=15)
    salida = ((proc.stdout or "") + (proc.stderr or "")).strip()
    return proc.returncode == 0 and "Error" not in salida, salida


class Runtime:
    """Estado del vigilante: que tablet se vio, con que URL y si ya se abrio."""

    def __init__(self, cfg, adb=None, url_fn=None, opener=None, sleeper=time.sleep,
                 state_fn=None, browser_fn=None, cooldown=10.0):
        self.cfg = cfg
        self.serial = (cfg or {}).get("tablet_serial", "")
        self.adb = adb or adb_binary(cfg)
        self.url_fn = url_fn or (lambda: panel_url(cfg))
        self.opener = opener or (lambda url: open_panel(self.adb, self.serial, url))
        self.state_fn = state_fn or (lambda: tablet_state(self.adb, self.serial))
        self.browser_fn = browser_fn or (lambda: browser_running(self.adb, self.serial))
        self.cooldown = cooldown
        self.sleep = sleeper
        self.url_abierta = ""
        self.ultimo_intento = 0.0
        self.vista = "ausente"
        self.avisado_sin_adb = False

    def paso(self):
        """Una vuelta del vigilante. Devuelve un texto para el registro."""
        if not self.adb:
            if not self.avisado_sin_adb:
                self.avisado_sin_adb = True
                return "adb no instalado: no puedo vigilar la tablet"
            return ""
        estado = self.state_fn()
        url = self.url_fn()

        if estado != self.vista:
            self.vista = estado
            if estado == "ausente":
                self.url_abierta = ""     # al reconectar, se vuelve a abrir
                return "tablet fuera del dock"
            if estado == "device":
                pass                      # se abre abajo
            else:
                return "tablet en el dock pero %s: acepta la depuracion USB" % estado

        if estado != "device":
            return ""
        if not url:
            return "sin IP o sin token: no hay URL que abrir"
        # Si ya abrimos esa URL y el navegador sigue vivo (aunque este en segundo
        # plano), no se toca nada. Si el navegador murio —tablet reiniciada, o
        # alguien lo cerro— se vuelve a abrir, con un margen para no insistir.
        if url == self.url_abierta and self.browser_fn():
            return ""
        if time.time() - self.ultimo_intento < self.cooldown:
            return ""
        self.ultimo_intento = time.time()
        ok, salida = self.opener(url)
        if ok:
            self.url_abierta = url
            return "panel abierto en la tablet: %s" % url.split("?")[0]
        return "no se pudo abrir el panel: %s" % (salida.splitlines()[-1:] or ["?"])[0]

    def loop(self, intervalo=3.0):
        while True:
            texto = self.paso()
            if texto:
                print("%s  %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), texto), flush=True)
            self.sleep(intervalo)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Runtime del panel StreamDeck en Linux")
    ap.add_argument("--config", default=os.path.join(ROOT, "config", "agent.local.json"))
    ap.add_argument("--interval", type=float, default=3.0)
    ap.add_argument("--once", action="store_true", help="una sola pasada (pruebas)")
    args = ap.parse_args(argv)
    cfg = load_json(args.config)
    runtime = Runtime(cfg)
    if args.once:
        texto = runtime.paso()
        print(texto or "(nada que hacer)")
        return 0
    print("vigilando la tablet %s cada %.0f s" % (cfg.get("tablet_serial", "?"), args.interval), flush=True)
    try:
        runtime.loop(args.interval)
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
