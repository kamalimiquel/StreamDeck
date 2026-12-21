# Runtime del panel: que cada ordenador abra la tablet él mismo

El problema que resuelve: la tablet abre **una** URL, la que le dieron la última vez. Si el dock cambia de
ordenador, la tablet se queda pidiendo la IP del equipo que ya no está y el panel dice «sin ordenador».
Aquí la tablet se reapunta sola al equipo que la tiene enchufada.

En Windows esto ya lo hacía `scripts/windows_runtime.py` (registrado por `INSTALL_WINDOWS.cmd` con
`enable_startup.py`). En Linux hace lo mismo `scripts/linux_runtime.py`, como servicio de usuario de
systemd.

## Qué hace

Cada 3 s:

1. `adb devices` — ¿está la tablet (`tablet_serial`) en el USB **de este** equipo y en estado `device`?
2. Calcula la URL de este equipo: `http://<IP-LAN>:<puerto>/?t=<token>`, con la IP de la ruta hacia la
   puerta de enlace (socket UDP, no envía nada) y el token de `config/agent.local.json`.
3. Si la tablet acaba de aparecer, si cambió esa IP, o si el navegador de la tablet ya no está corriendo
   (tablet reiniciada, app cerrada), la abre: `am force-stop acr.browser.lightning` y después
   `am start … <url>`. El `force-stop` es lo que deja **una sola pestaña**: cada `am start` con otra URL
   abriría una nueva, y cada pestaña sondea `/api/status` por su cuenta.
4. Si ya está abierta esa misma URL y el navegador vive (aunque esté en segundo plano), no toca nada.
   Entre intentos hay un margen de 10 s para no pelearse con un `am start` que falla.

No decide nada más: quién ejecuta las pulsaciones sigue siendo el agente, con su guardia de dock. El
runtime solo abre la pestaña.

## Instalación (servicio de usuario)

`~/.config/systemd/user/streamdeck-runtime.service`:

```ini
[Unit]
Description=StreamDeck panel runtime (abre la tablet en este ordenador)
After=graphical-session.target streamdeck-agent.service
Wants=streamdeck-agent.service

[Service]
Type=simple
WorkingDirectory=%h/Projects/StreamDeck
ExecStart=/usr/bin/python3 %h/Projects/StreamDeck/scripts/linux_runtime.py --config %h/Projects/StreamDeck/config/agent.local.json
Restart=on-failure
RestartSec=3

[Install]
WantedBy=default.target
```

```bash
systemctl --user daemon-reload
systemctl --user enable --now streamdeck-runtime
journalctl --user -u streamdeck-runtime -f        # "panel abierto en la tablet: http://…"
```

Una pasada suelta, para probar sin dejarlo corriendo:

```bash
/usr/bin/python3 scripts/linux_runtime.py --config config/agent.local.json --once
```

## Comprobado

- Servicio activo: a los 5 s de arrancar dejó `panel abierto en la tablet: http://192.168.1.173:8770/`.
- Con el panel en pantalla, **20 s de registro vacío**: no reabre en bucle.
- `adb shell am force-stop acr.browser.lightning` → 6 s después volvió a abrirlo solo, y otra vez en
  silencio después.
- Una sola pestaña tras cada reapertura (el contador de Lightning marca `1`).
- 6 pruebas del vigilante en `tests/test_runtime.py` (aparición, reconexión, cambio de IP, navegador
  muerto, tablet sin autorizar, fallo del `am start` con reintento).

## Lo que no hace

- **No cambia de ordenador por sí solo si el navegador sigue vivo.** Si alguien abre Ajustes o una página
  en la tablet, el runtime no la devuelve al panel: solo reabre cuando el navegador muere, cuando la
  tablet reaparece en el USB o cuando cambia la IP. La transición de dock (tablet desenchufada de un
  equipo y enchufada en otro) sí la cubre, que es el caso que importaba.
- **No abre nada mientras la tablet esté `unauthorized`**: se queda esperando a que se acepte el aviso de
  depuración USB.
- Sin IP (sin red) o sin token no hay URL, y lo dice en el registro en vez de abrir una pestaña rota.
