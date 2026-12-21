# Fase C — prototipo mínimo (funcionando)

Estado: **funciona de punta a punta en la tablet real** (2026-12-19). Rejilla 4 x 3, agente en Python
sin dependencias, un botón de prueba seguro y navegación entre páginas. Lo que hay aquí está probado,
no proyectado.

## Piezas

| Ruta | Qué hace |
|---|---|
| `panel/index.html`, `panel.css`, `panel.js` | El panel. HTML/CSS/JS clásico (ES5) para Chrome 34 / navegador de Android 4.2.2. |
| `agent/streamdeck_agent.py` | Agente HTTP: sirve el panel, valida el token, recibe pulsaciones y comprueba si la tablet está enchufada a este ordenador. |
| `config/pages.json` | Páginas y botones (12 por página, `slot` 1-12). |
| `config/agent.example.json` | Plantilla de configuración del agente. El fichero real es `config/agent.local.json`, **ignorado por git** porque lleva el token y datos de la red de casa. |
| `tests/test_agent.py` | 13 pruebas sobre el servidor real (HTTP de verdad, sin mocks). |

## Pantalla completa: qué se ha conseguido y qué no

Medido en la tablet el 2026-12-19, comparando navegadores:

| Navegador | Chrome de Android que ocupa | Alto útil del panel |
|---|---|---|
| Navegador de Samsung (`com.android.browser`) | barra de pestañas + barra de dirección + barra de estado del sistema ≈ **115 px** | ~485 px |
| **Lightning 4.5.1** (`acr.browser.lightning`, F-Droid) con *Hide status bar while browsing* y *Full-screen mode* | **una barra de 44 px** | **~555 px** |
| Objetivo (cero barra) | 0 | 600 px |

Lo que se ha hecho:

- Instalado **Lightning Browser 4.5.1** (`acr.browser.lightning`, F-Droid, `adb install`, ~2,7 MB) porque el
  navegador de serie no tiene ninguna opción de pantalla completa.
- En `Settings → Display Settings`: **Hide status bar while browsing** ✔ (quita la barra de estado de
  Android), **Full-screen mode** ✔, **Black status bar** ✔ (para que combine con el panel oscuro).
- El panel se ha ajustado para aprovechar los 555 px (la rejilla ocupa lo que queda bajo su barra).

Lo que **no** se ha conseguido y por qué:

- Lightning deja su barra de direcciones: su «full-screen mode» la esconde solo al **desplazar** la
  página, y el panel no tiene scroll (cabe entero). Probado a forzar scroll con un hueco al final y
  `window.scrollTo`: no la esconde. Sin *gesture* real, no hay manera.
- **Android 4.2.2 no tiene modo inmersivo** (llegó en 4.4): ningún navegador puede ocultar la barra de
  direcciones por sí mismo salvo que su interfaz lo permita, y aquí la que permite (Lightning) exige
  el gesto de scroll.
- Los 44 px restantes solo desaparecen con **una app propia** (WebView a pantalla completa, sin barra
  ninguna). Eso exige SDK de Android y compilar un APK — queda como tarea de Fase D.

## Botones actuales (12)

| Fila | Botones |
|---|---|
| 1 | Cerrar (`window.close` → cierra la ventana activa) · Calc (`galculator`) · Bambu (`bambu-studio`) · Terminal (`foot`) |
| 2 | Hermes (`hermes desktop`) · ChatGPT (chatgpt.com) · WhatsApp (web.whatsapp.com) · Nous (portal.nousresearch.com) |
| 3 | Isaac Sim · Isaac Lab · MuJoCo (los tres `app.open` con *probe*) · Página 2 |

Cada uno lleva su icono dibujado (`panel/icons/<id>.svg` → PNG). Los iconos son propios: no se copia
ningún logotipo de las apps.

**`probe`: no fingir que algo se ha abierto.** Un adaptador puede traer un `probe` (comando de
comprobación). Si devuelve error, el agente responde `409` con `no instalado: <destino>` y **no lanza
nada**; la tablet lo enseña en rojo y con el motivo:

- `isaac-sim` → `no instalado: isaac-sim`
- `isaac-lab` → `no instalado: isaac-lab`
- `mujoco` → `no instalado: mujoco: ModuleNotFoundError: No module named 'mujoco'`

Es lo correcto: en este escritorio no están instalados (y MuJoCo, además, no arranca en este Celeron sin
AVX). En el portátil Windows, cuando existan, bastará con ajustar los adaptadores `windows` de `apps`.

## Iconos y antirrebote

- Cada botón puede llevar `"icon": "maps"` y el panel pinta `panel/icons/maps.png` encima de la
  etiqueta. Los iconos son SVG propios (`panel/icons/*.svg`) convertidos a PNG de 96 px con
  `magick -background none x.svg -resize 96x96 x.png`: nada copiado de las apps, así que el repo sigue
  siendo MIT sin dudas.
- **Un toque = una acción.** Antes se abrían dos Maps o dos calculadoras porque el botón escuchaba
  `touchstart` **y** `click`: el mismo toque disparaba dos POST. Ahora se elige un solo camino
  (`touchstart` si hay pantalla táctil, `click` si no), el antirrebote del cliente es de 800 ms y el
  agente, por su cuenta, **ignora una pulsación del mismo botón repetida en menos de 800 ms**
  (`dedupe_ms` en la configuración). Comprobado: un toque en Calc deja **un** proceso `galculator`
  (antes quedaban dos), y el registro muestra una sola línea `pulsacion calc`.


## Cómo se abre en la tablet

```bash
adb shell "am start -a android.intent.action.VIEW -d 'http://<ip-escritorio>:8770/?t=<token>' acr.browser.lightning"
```

- Ojo con las comillas: la URL va entrecomillada para el shell del **dispositivo**; si se pasa suelta,
  el `&` de la query parte la orden y `am` se queja de que no encuentra el paquete.
- Cada `am start` con una URL distinta abre **pestaña nueva**; usar siempre la misma URL (el agente ya
  manda `no-store`, así que no hace falta añadir un `&v=` para refrescar).

## Cómo se arranca el agente

```bash
cp config/agent.example.json config/agent.local.json    # y editar token / host_name
chmod 600 config/agent.local.json
/usr/bin/python3 agent/streamdeck_agent.py --config config/agent.local.json
```

## Acciones reales (`app.open`)

Los botones **Maps** y **Calc** abren cosas de verdad en el ordenador del dock. La lista blanca vive en
la configuración **del agente**, no en la tablet:

```json
"apps": {
  "maps": { "linux": { "url": "https://www.google.com/maps" },
            "windows": { "url": "https://www.google.com/maps" } },
  "calc": { "linux": { "cmd": "galculator" }, "windows": { "cmd": "calc.exe" } }
}
```

- `url` se abre con `xdg-open` (o `start` en Windows); `cmd` se lanza partido en argumentos con `shlex`.
- Un `target` que no esté en `apps` es un **error 409** y no se ejecuta nada.
- Probado de verdad: pulsar **Calc** arranca `galculator` (proceso vivo y ventana con clase `galculator`).

### Cerrar la ventana activa (`window.close`)

El primer botón de la página principal cierra **la ventana que tenga el foco** en el ordenador del dock.
No lleva argumentos: la acción es `{"type": "window.close"}`, sin destino ni id de ventana, así que la
tablet no puede elegir *qué* cerrar más allá de lo que el usuario tenga delante.

- En Linux/Wayland (Hyprland) usa `hyprctl dispatch`. Con la configuración Lua de Hyprland 0.5x el
  dispatcher clásico `killactive` ya no vale (`hl.dispatch: expected a dispatcher`): el bueno es
  `hl.dsp.window.close()`. El agente prueba ese primero y cae a `killactive` si la versión es antigua.
- Si no hay Hyprland, intenta `xdotool getactivewindow windowkill` y `wmctrl -c :ACTIVE:`.
- En Windows **no está implementado**: devuelve error con ese motivo en vez de fingir que cerró algo.
- El icono (`panel/icons/close.png`) es un dibujo propio, como la flecha de *Página 2*: no es el icono
  de ningún programa. Probado con un toque real: `presses: 1, action: window.close, id: cerrar` y la
  calculadora abierta en el escritorio desaparece.
- **Trampa de la sesión gráfica:** si el agente no se arranca desde la sesión del escritorio (por
  ejemplo desde un shell sin `WAYLAND_DISPLAY`), las apps gráficas nacen y mueren al instante
  (`[galculator] <defunct>`). El agente rellena el entorno en `session_env()` buscando el socket
  `wayland-*` en `XDG_RUNTIME_DIR`. Sin eso, Chrome «funcionaba» solo porque ya estaba abierto.


## API

| Método y ruta | Qué hace |
|---|---|
| `GET /` , `/panel.css`, `/panel.js` | Sirve el panel (sin token: no hay secretos en el HTML). |
| `GET /api/config?t=…` | Devuelve páginas y botones. |
| `GET /api/status?t=…` | `{host, alias, active, dock, presses, last_press, uptime_s}`. `host` es el **nombre real** de la máquina (`socket.gethostname()`); `alias` es el `host_name` de la configuración. El panel lo consulta cada 3 s. |
| `POST /api/press` con `{"id":"<boton>"}` y el token en `X-StreamDeck-Token` | Ejecuta la acción de ese botón. |

Códigos: `401` token inválido, `400` botón desconocido, `409` acción no autorizada por la lista cerrada.

## Seguridad (lo que garantiza el prototipo)

- **Solo actúa el ordenador del dock.** Si `require_dock` está activo (por defecto cuando
  `dock_check` es `adb`) y esta máquina **no ve la tablet en su USB**, cualquier pulsación se rechaza con
  `409 este ordenador no tiene la tablet en el dock`. Así no se abre nada en el ordenador equivocado
  cuando el panel apunta a otro equipo de la casa.
- La tablet **nunca envía comandos**: envía el `id` de un botón. El agente lo resuelve contra su propia
  configuración; un id que no exista es un `400` y no se ejecuta nada.
- `run_action()` es una **lista cerrada**: `test.ping`, `test.clock` y `app.open` (solo con destinos de
  `apps`). Aunque alguien edite el JSON y ponga `shell.run`, el agente responde `409` (hay pruebas que
  lo verifican).
- El token se compara con `hmac.compare_digest` y no se escribe en el registro: el log de acceso
  recorta la query (`(query oculta)`).
- El servidor estático solo sirve ficheros de `panel/` (hay prueba de intento de salir con `..%2f`).

## Identificación del ordenador activo

`/api/status` devuelve `active: true` solo si `adb devices` ve la tablet **en este ordenador**. Es la
prueba que sustituye a «estamos en la misma Wi-Fi»: la tablet pregunta y solo contesta el equipo que la
tiene enchufada. Medido en vivo: `{"host": "Escritorio", "active": true, "dock": "device"}`.

## Decisiones de interfaz que costaron una vuelta

- **Rejilla con posiciones absolutas, no flex.** Con `flex-wrap` y `height: 33.33%` en los hijos, el
  navegador de Android 4.2.2 pintaba **solo la primera fila** (las demás quedaban fuera). Con
  `position: absolute` y `left/top` en porcentaje desde JS, se ven las 12. Igual para los textos: van
  posicionados dentro de la tecla, no con flex.
- **Chrome 34 no sirve aquí**: el proceso de render se muere (`com.android.chrome:sandboxed_process1
  has died`) y deja la página en blanco. Se usa el navegador de serie (`com.android.browser`).
- **Nada de ES6**: ni `let`, ni flechas, ni `fetch`. XHR con `onreadystatechange`.

## Cortes conocidos

- El navegador se come **44 px** arriba con Lightning (antes eran ~115 px con el de Samsung): de 600 px
  quedan ~555 para la rejilla. Llegar a cero exige un WebView propio (Fase D); Android 4.2.2 no tiene
  modo inmersivo.
- El token viaja en la URL: se guarda en `localStorage` para no teclearlo al reabrir, pero queda en el
  historial del navegador. Aceptable en LAN; para la Fase D, sesión con cookie o WebView propio.
- Sin reconexión automática si el agente se reinicia a mitad: el panel reintenta `/api/status` cada 3 s
  y recupera el estado, pero no recarga la página sola.

## Trampa de red que costó el primer intento

En este escritorio **ufw está activo** y descarta el tráfico entrante: la tablet hacía ping al
escritorio pero la página se quedaba en «Loading…» y el agente no registraba ni una petición. La regla
que lo arregla, solo para la LAN:

```bash
sudo ufw allow from <tu-red>/24 to any port 8770 proto tcp
```

Si el panel no carga: primero `ufw status`, después el registro del agente.
