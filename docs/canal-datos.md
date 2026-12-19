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
| Apagado de pantalla | `screen_off_timeout = 30000` (30 s) — hay que subirlo para el panel |
| Despertar / mantener | `input keyevent 224` despierta; `svc power stayon true` aceptado |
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

### C. USB tethering (RNDIS) — sin probar

`svc usb setFunction` existe (`getFunction` devuelve `mtp,adb`) y Android 4.2.2 soporta RNDIS. Si la
tablet expone red por USB, tendría IP propia por el cable y el problema del `reverse` desaparece:
la tablet podría abrir el WebSocket del agente **por USB**, sin Wi-Fi.

- A favor: sería la opción limpia: cable, sin APK y sin depender del Wi-Fi.
- En contra: **no está probado**; al cambiar la función USB se puede perder MTP y ADB hasta volver a
  `mtp,adb` desde los ajustes de la tablet, así que se prueba con la tablet a mano.

## Lo que hay que decidir

1. ¿Se prueba **C** (tethering) antes de escribir la interfaz? Es barato y, si sale, cambia la
   arquitectura a mejor.
2. Si C falla: **A** (Wi-Fi + prueba por USB) o **B** (APK en la tablet).
3. Confirmación de que el panel puede quedarse con la pantalla encendida y sin bloqueo
   (`svc power stayon true` + `screen_off_timeout` alto), reversible en cualquier momento.
