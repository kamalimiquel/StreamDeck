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
| `tests/test_agent.py` | 9 pruebas sobre el servidor real (HTTP de verdad, sin mocks). |

## Cómo se arranca

```bash
cp config/agent.example.json config/agent.local.json    # y editar token / host_name
chmod 600 config/agent.local.json
/usr/bin/python3 agent/streamdeck_agent.py --config config/agent.local.json
```

En la tablet, abrir (el `t` es el token):

```bash
adb shell am start -a android.intent.action.VIEW \
  -d "http://<ip-del-escritorio>:8770/?t=<token>" com.android.browser
```

## API

| Método y ruta | Qué hace |
|---|---|
| `GET /` , `/panel.css`, `/panel.js` | Sirve el panel (sin token: no hay secretos en el HTML). |
| `GET /api/config?t=…` | Devuelve páginas y botones. |
| `GET /api/status?t=…` | `{host, active, dock, presses, last_press, uptime_s}`. El panel lo consulta cada 3 s. |
| `POST /api/press` con `{"id":"<boton>"}` y el token en `X-StreamDeck-Token` | Ejecuta la acción de ese botón. |

Códigos: `401` token inválido, `400` botón desconocido, `409` acción no autorizada por la lista cerrada.

## Seguridad (lo que garantiza el prototipo)

- La tablet **nunca envía comandos**: envía el `id` de un botón. El agente lo resuelve contra su propia
  configuración; un id que no exista es un `400` y no se ejecuta nada.
- `run_action()` es una **lista cerrada**: hoy solo `test.ping` y `test.clock`. Aunque alguien edite el
  JSON y ponga `shell.run`, el agente responde `409` (hay una prueba que lo verifica).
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

- El navegador se come unos **100 px** de arriba (barra de pestañas y de dirección): de 600 px quedan
  ~500 para la rejilla. Para pantalla completa hace falta un WebView/APK (Fase D) — Android 4.2.2 no
  tiene modo inmersivo.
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
