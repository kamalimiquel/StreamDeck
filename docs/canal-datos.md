# Canal de datos: qué se ha medido y qué opciones hay

Todo lo de esta página está probado en la tablet real, con la tablet **en el dock del escritorio**
(2026-12-19). Es la base de la decisión USB / Wi-Fi que pide la Fase B.

## Resumen

| Comprobación | Resultado |
|---|---|
| ¿El dock pasa USB de datos? | **Sí**: la tablet se enumera por la ruta del dock (`usb:1-1.3.3`) |
| `adb devices` | **`device`** (autorizada), `model:SM_T110`, `product:goyawifi` |
| `adb shell` | Funciona. **Mediana 59,4 ms** por invocación (min 36,6 · max 113,6 · 15 muestras) |
| `adb forward tcp:H tcp:T` | **Funciona** (host → tablet) |
| `adb reverse tcp:H tcp:T` | **NO funciona**: `adb: error: closed` (esperado en 4.2.2) |
| `scrcpy` 5.0.1 | **NO viable**: empuja su servidor, falla el `reverse`, cae al `forward` y el servidor **muere en el dispositivo** (`Segmentation fault`, «Server connection failed») |
| `screencap` + `adb pull` | Funciona (PNG de ~230 KB); ojo, sale en **orientación cruda 600x1024** con la imagen girada |
| `input tap/swipe/keyevent/text` | Disponible: se puede inyectar toque y teclas |
| Pantalla | **1024x600** en horizontal, 160 dpi (`init=600x1024 cur=1024x600`) |
| Apagado de pantalla | Ajustado a **nunca** (era 30 s): `screen_off_timeout=2147483647` |
| Despertar / mantener | `input keyevent 224` despierta; `stay_on_while_plugged_in=7`, `mStayOn=true` |
| Red Wi-Fi de la tablet | Activa y con IP (`<ip-de-la-tablet>`, oculta en el repo público) |
| Navegador | **Chrome 34.0.1847.114** y navegador Samsung `4.2.2-T110XXUANJ2` |

Consecuencias de diseño:

- **Chrome 34 no tiene CSS Grid** (llegó en la 57): la rejilla 4 x 3 se hace con flexbox o posiciones
  absolutas y porcentajes. WebSocket sí lo soporta.
- **Nada de `adb shell` por pulsación**: 59 ms de mediana solo en arrancar el comando, más el proceso
  del agente. Los eventos tienen que ir por una conexión persistente, no por invocaciones.
- **`scrcpy` queda descartado** como herramienta de apoyo en esta tablet: no hay espejo ni control
  remoto; la evidencia visual se saca con `screencap`.

## Las tres opciones sobre la mesa

### A. Wi-Fi, con identificación por USB (recomendada a día de hoy)

El agente de cada ordenador sirve la interfaz en la LAN y la tablet la abre en Chrome; los eventos van
por WebSocket. El problema abierto —«¿cuál de los ordenadores es el que está en el dock?»— se resuelve
con el propio USB: **solo el ordenador que tiene la tablet enchufada la ve en `adb devices`**. La tablet
pregunta en la LAN, y cada agente responde si la reconoce por USB. Eso convierte una suposición
(«estamos en la misma Wi-Fi») en una prueba.

- A favor: sin `adb reverse`, sin APK en la tablet, WebSocket directo, latencia de milisegundos.
- En contra: depende del Wi-Fi; hay que abrir un puerto en el agente y autenticarlo.

### B. Servidor en la tablet + `adb forward`

La tablet corre un servidor mínimo y publica sus eventos ahí; el agente llega con
`adb forward tcp:H tcp:T` y mantiene una petición larga abierta. Funciona con lo que hay.

- A favor: todo por el cable, sin red.
- En contra: **exige un daemon/APK en Android 4.2.2** (no hay servidor HTTP en el sistema), y el flujo
  lo inicia siempre el ordenador, así que no es «la tablet avisa» sino «el agente pregunta».

### C. USB tethering (RNDIS) — **probada y descartada**

Probado en la tablet el 2026-12-19. **No hay RNDIS en este firmware:**

- `/sys/class/android_usb/android0/functions` devuelve **`mtp,acm,adb`**: la lista de funciones que el
  gadget de Samsung acepta. No incluye `rndis` (aunque el directorio `f_rndis` exista en el gadget).
- `adb shell svc usb setFunction rndis,adb` **no aplica el cambio**: lanza un
  **volcado de estado completo** (bugreport de 42 s, ~6,6 MB) y termina en `Killed`; `sys.usb.state`
  sigue en `mtp,adb` y ADB no se pierde.
- El sistema solo conoce tethering **Bluetooth** (`BLUETOOTH_TETHER` en `dumpsys connectivity`); no hay
  tracker de USB tethering. Es una tablet solo-Wi-Fi.

Consecuencia: la tablet **no puede ofrecer red por el cable**. Se cae la opción más limpia.


## Lo que hay que decidir

1. ~~¿Se prueba **C** (tethering) antes de escribir la interfaz?~~ **Probada y descartada**: este
   firmware no tiene RNDIS.
2. Queda elegir entre **A** (Wi-Fi + prueba por USB para saber qué ordenador está en el dock) y **B**
   (servidor en la tablet + `adb forward`, que exige un APK). La recomendación es **A**: no necesita
   nada instalado en la tablet y el USB ya sirve para identificar el ordenador activo.
3. Confirmado que el panel puede quedarse con la pantalla encendida y sin apagarse
   (`svc power stayon true` + `screen_off_timeout` alto, ver `tablet-usb.md`), reversible en cualquier
   momento.
