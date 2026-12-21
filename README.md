# StreamDeck

Panel táctil tipo *Stream Deck* hecho con una **Samsung Galaxy Tab 3 Lite SM-T110** (7", Android 4.2.2)
conectada por USB al dock: la tablet es la superficie de botones y un **agente en Python 3** en el
ordenador que esté activo en el dock (Windows 11 o Linux) ejecuta las acciones.

- **Estado:** prototipo (fase C) funcionando en la tablet, con agente Linux y un despliegue hecho en un
  Windows 11 del dock (`docs/windows-11.md`). Falta la fase D: perfiles, páginas e instalación.
- **Nombre anterior:** el documento de especificación original se llamó *TabDeck*
  (`~/Projects/TabDeck_Definicion.md`); este repositorio es su continuación con el nombre StreamDeck.

## Cómo funciona (objetivo)

```text
Tablet SM-T110 (12 botones, 4 x 3)
        |  USB al dock (datos por verificar; si no, Wi-Fi)
        v
Dock USB-C ------ Ordenador activo (Windows 11 / Linux)
                          |
                          v
                 Agente StreamDeck (Python 3)
                 |- perfil JSON común de botones/páginas
                 |- adaptador Windows
                 |- adaptador Linux X11
                 `- adaptador Linux Wayland (según capacidades)
```

Reglas de diseño ya acordadas:

- Interfaz horizontal, **4 columnas x 3 filas = 12 botones** grandes; para más acciones se añaden
  páginas, no se encogen los botones.
- Los botones son los mismos en todos los equipos; cambia solo el adaptador que ejecuta la acción.
- Si no hay ordenador controlable, la tablet lo dice; nunca finge que la acción se ejecutó.
- El agente ejecuta únicamente acciones autorizadas por configuración; nada de comandos arbitrarios
  enviados desde la tablet.

## Estructura del repositorio

| Ruta | Qué hay |
|---|---|
| `docs/definicion.md` | Especificación funcional y técnica completa (fases A-D, criterios de aceptación). |
| `docs/bitacora.md` | Diario de sesiones: qué se probó, qué se decidió y con qué evidencia. |
| `docs/tablet-usb.md` | Cómo aparece la tablet en este escritorio (USB, MTP, ADB, colisiones de puerto). |
| `docs/esquema-config.md` | Borrador del esquema JSON de páginas, botones y acciones. |
| `docs/fase-c-prototipo.md` | El prototipo que ya funciona: piezas, cómo arrancarlo, API, seguridad y cortes. |
| `docs/fase-a-limpieza.md` | Clasificación de los 211 paquetes y cómo desactivar bloatware de forma reversible (sin ejecutar). |
| `docs/canal-datos.md` | Medidas del enlace (adb, forward/reverse, latencia, scrcpy) y las opciones USB vs Wi-Fi. |
| `docs/windows-11.md` | Despliegue del agente en el Windows 11 del dock: instalador, adaptadores, WhatsApp nativo y verificación. |
| `docs/runtime.md` | Runtime: que cada ordenador abra la tablet en su panel al verla en el USB (`scripts/linux_runtime.py`). |
| `docs/inventario/` | Inventarios de paquetes de la tablet, con fecha. |
| `docs/origen-tabdeck.md` | Copia literal de la especificación original *TabDeck*, como histórico. |

## En la tablet

- Navegador: **Lightning Browser 4.5.1** (`acr.browser.lightning`, F-Droid) con *Hide status bar while
  browsing*, *Full-screen mode* y *Black status bar*: deja el panel en ~555 de los 600 px de alto.
- Se abre con `adb shell "am start -a android.intent.action.VIEW -d '<url con ?t=token>' acr.browser.lightning"`.
- Acciones reales ya funcionando: **Maps** (Chrome con Google Maps) y **Calc** (`galculator`).

## Licencia

MIT — ver [`LICENSE`](LICENSE). Cubre código y documentación. Si la documentación prefiere licencia
propia (CC BY-SA), se pueden separar.

## Estado de las fases

| Fase | Contenido | Estado |
|---|---|---|
| A | Preparación de la tablet (inventario, limpieza reversible) | Identificación e **inventario hechos** (211 paquetes); limpieza pendiente de aprobación |
| B | Viabilidad del canal USB (datos del dock, ADB, latencia) | **Cerrada**: ADB funciona, `forward` sí y `reverse` no, latencia medida, `scrcpy` descartado y **RNDIS inexistente** en este firmware. Recomendación: Wi-Fi con identificación por USB (`docs/canal-datos.md`) |
| C | Prototipo mínimo (UI 4x3 + agente con un botón seguro) | **Funcionando en la tablet**: rejilla 4x3, agente Python y botón de prueba verificado con un toque real (`docs/fase-c-prototipo.md`) |
| D | Producto funcional (perfiles, páginas, instalación) | Sin empezar |

## Restricciones vigentes

- **No ejecutar comandos sobre la tablet** (ADB, root, desinstalar paquetes) sin autorización expresa.
- Nada destructivo: ni flasheo, ni borrado de paquetes críticos, ni cambios irreversibles.
- La tablet ocupa `/dev/ttyACM0`, el mismo nodo que la MKR WiFi 1010 de este escritorio: no flashear
  la MKR con la tablet enchufada.

Detalle completo en [`docs/definicion.md`](docs/definicion.md).
