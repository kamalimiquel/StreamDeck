# Bitácora

Diario del proyecto. Una entrada por sesión de trabajo, **al final del fichero**, con fecha, qué se
hizo, con qué evidencia y qué se decidió. Lo que se dé por hecho sin evidencia se marca como pendiente
de verificar.

---

## 2026-12-19 — Nace el repositorio y la tablet se ve por USB

### Hecho

1. **Repositorio creado** en `~/Projects/StreamDeck` con la especificación heredada de *TabDeck*.
   El nombre del proyecto pasa a ser **StreamDeck**; el documento original
   (`~/Projects/TabDeck_Definicion.md`) se conserva intacto como origen histórico y su contenido vive
   ahora en [`definicion.md`](definicion.md).
2. **Comprobado el enlace USB** de la tablet en este escritorio (dock Dell): dispositivo detectado,
   montado y **con el almacenamiento legible**. Detalle técnico en [`tablet-usb.md`](tablet-usb.md).

### Evidencia

- Kernel: `usb 1-1.3.3: New USB device found, idVendor=04e8, idProduct=6860, bcdDevice=4.00`,
  `Product: SAMSUNG_Android`, `SerialNumber: 3004e0b32d129100`, y `cdc_acm ... ttyACM0: USB ACM device`.
- `udevadm info`: `ID_MODEL_FROM_DATABASE=Galaxy series, misc. (MTP mode)`, `ID_MTP_DEVICE=1`,
  `ID_PATH=pci-0000:00:15.0-usb-0:1.3.3:1.1` (cuelga del dock, no de un puerto directo del portátil).
- `gio mount -l`: `Volume(0): SAMSUNG Android` + `Mount(0) -> mtp://SAMSUNG_SAMSUNG_Android_3004e0b32d129100/`.
- Lectura real por MTP de la raíz (`Tablet`): `DCIM`, `Download`, `Documents`, `Pictures`, `Movies`,
  `Music`, `Samsung`, `Android`, `TMemo`, `Playlists`, `Podcasts`, `Ringtones`, `Alarms`, `Notifications`.

### Decisiones

- **Fase B, primera casilla cerrada**: el dock **sí** transporta datos USB y el equipo detecta la tablet.
  Queda abierto si el canal sirve para comandos (ADB) o solo para MTP.
- **ADB se mantiene aplazado** por decisión del usuario: no se ejecuta nada sobre la tablet todavía,
  ni inventario de paquetes ni limpieza.
- Se documenta el *atajo* encontrado: sin `adb` ya se puede leer y escribir el almacenamiento por MTP,
  suficiente para copiar perfiles/configuración durante el prototipo.

### Avisos registrados

- La tablet se queda con **`/dev/ttyACM0`**, el nodo de la MKR WiFi 1010 de este escritorio. No flashear
  la MKR mientras la tablet esté enchufada.
- En este escritorio **no hay `lsusb` ni `adb`**; `dmesg` sin privilegios falla. Para diagnóstico: sysfs,
  `udevadm` y `journalctl -k`. `adb` está disponible en `extra/android-tools` y `scrcpy` en `extra/scrcpy`
  (instalación pendiente de autorización).

### Pendiente inmediato

- Instalar `android-tools` y ejecutar `adb devices` (con autorización) para confirmar la depuración USB
  a través del dock — es lo que decide USB frente a Wi-Fi.

---

## 2026-12-19 (bis) — El repositorio se publica en GitHub, público

### Hecho

- Creado el repositorio remoto **https://github.com/kamalimiquel/StreamDeck** (público) y subida la
  rama `main`.
- Temas del repo: `streamdeck`, `android`, `tablet`, `samsung`, `python`, `dashboard`, `dock`.
- Autoría revisada antes y después de subir: los commits van como
  `kamalimiquel <57488753+kamalimiquel@users.noreply.github.com>` (correo `noreply`, no expone la
  dirección real). La configuración **local** del repo no pisa la global; son la misma.

### Evidencia

- `gh api repos/kamalimiquel/StreamDeck --jq .visibility` → `public`, rama por defecto `main`.
- Árbol remoto: los 6 ficheros exactos (`.gitignore`, `README.md` y los 4 de `docs/`), sin nada ignorado.
- Cada fichero descargado del remoto por la API y **comparado por SHA-256 con el local**: los 6 idénticos.
- Escaneo de fugas sobre el contenido **del remoto** (IPs de la LAN, `/home/<usuario>`, tokens,
  contraseñas): cero coincidencias.
- `curl` sin credenciales a `raw.githubusercontent.com/.../main/README.md` → **200**: público de verdad.

### Decisiones

- El repo es público porque lo pidió el usuario; aun así se revisó higiene antes de publicar, no después.
- **Sin LICENSE por ahora**: es decisión del usuario, no se añade por defecto.

### Pendiente

- Decidir licencia (MIT / CC BY-SA para la documentación / ninguna).
- Valorar si se publica también el documento original `TabDeck_Definicion.md` tal cual, como histórico.

---

## 2026-12-19 (ter) — Licencia MIT, el original en el repo y ADB instalado

### Hecho

1. **Licencia MIT** para todo el repositorio (`LICENSE`) y nota en el README.
2. El documento original de *TabDeck* entra **literal** como [`origen-tabdeck.md`](origen-tabdeck.md)
   (SHA-256 idéntico al de `~/Projects/TabDeck_Definicion.md`).
3. Instalados `android-tools` 37.0.0.p1-1 y `scrcpy` 5.0.1-1 por pacman (autorizado por el usuario).
4. Primera prueba de ADB con la tablet en el dock.

### Evidencia

- `adb version` → 1.0.41 / 37.0.0p1-android-tools; `scrcpy` presente en `/usr/sbin/scrcpy`.
- `adb devices -l` → `3004e0b32d129100  unauthorized  usb:1-1.3.3  transport_id:1`.
  **El dock pasa ADB**: el dispositivo se enumera por la ruta del dock.
- Huella de la clave RSA de este equipo: `b4:99:cf:1c:3f:8d:af:a5:e5:1d:81:4d:1a:1e:22:fc`.

### Decisión / estado

- El canal USB sí sirve para comandos, a falta de la autorización en pantalla: **el bloqueo no es el
  cable ni el dock, es el diálogo «¿Permitir depuración USB?» de la tablet** (Android 4.2.2).
- Hasta que se acepte, `adb shell`, `adb forward` y `scrcpy` no son utilizables. No se toca nada más
  de la tablet (inventario, limpieza) hasta autorizarla.

### Siguiente paso

- Aceptar en la tablet el diálogo con la huella de arriba (marcando «recordar» si aparece la casilla) y
  repetir `adb devices`; luego `adb shell getprop ro.product.model`, `ro.build.version.release` e
  inventario de paquetes.

---

## 2026-12-19 (cuater) — ADB autorizado: el canal USB funciona, con dos límites

### Hecho

1. Autorizada la depuración USB en la tablet; `adb devices` pasa a **`device`**.
2. Identidad confirmada por el propio dispositivo (no por el descriptor USB genérico): **SM-T110**,
   `goyawifi`, **Android 4.2.2 (SDK 17)**, build `JDQ39`, `ro.debuggable=0`.
3. **Inventario de paquetes** guardado: [`inventario/paquetes-2026-12-19.txt`](inventario/paquetes-2026-12-19.txt)
   (211 paquetes). Hay **Chrome 34.0.1847.114** y el navegador Samsung `4.2.2-T110XXUANJ2`.
4. **Medido el canal** y documentado en [`canal-datos.md`](canal-datos.md): verificación de
   `forward`/`reverse`, latencia de `adb shell`, `scrcpy`, `screencap`, `input`, pantalla y apagado.
5. Despertada la pantalla (`input keyevent 224`: `mScreenOn=true`) y captura de prueba traída con
   `screencap` + `adb pull` (PNG 600x1024 con la imagen girada: `screencap` en 4.2.2 no respeta la
   rotación). La tablet está desbloqueada, en el cajón de aplicaciones, **interfaz en inglés**.

### Límites encontrados (y no supuestos)

- **`adb reverse` no existe** en esta tablet: `adb: error: closed`. Consecuencia: la tablet no puede
  ofrecer un puerto al ordenador por el cable; el flujo lo inicia siempre el PC.
- **`adb forward` sí funciona** (`tcp:18080 tcp:18080`) — es la vía por cable disponible.
- **`scrcpy` queda descartado**: empuja su servidor, falla el `reverse`, cae al `forward` y el
  servidor **muere en el dispositivo** (`Segmentation fault`, «Server connection failed»). No hay
  espejo ni control remoto en esta tablet.
- **59,4 ms de mediana** por `adb shell` (15 muestras, 36,6-113,6 ms): invocar adb por pulsación no
  vale; hace falta conexión persistente.
- Pantalla **1024x600** horizontal a 160 dpi; `screen_off_timeout` en **30 s** (hay que subirlo).
  `svc power stayon true` acepta el cambio.

### Decisión / estado

- **Fase B cerrada en lo que se podía cerrar sin elegir transporte**: el dock pasa datos, ADB funciona,
  MTP funciona; el `reverse` no está disponible y `scrcpy` no es una herramienta aquí.
- Transporte **sin decidir**. Se documentan tres opciones y se recomienda probar **RNDIS (USB
  tethering)** antes de escribir la interfaz, porque si sale elimina la dependencia del Wi-Fi y la
  necesidad de un APK. Requiere la tablet a mano: cambiar la función USB puede dejar la tablet en
  `rndis` sin MTP ni ADB hasta revertirlo desde sus ajustes.

### Pendiente

- Decidir si se prueba RNDIS; si no, elegir entre Wi-Fi con identificación por USB (opción A) y
  servidor en la tablet con `adb forward` (opción B).
- Nada de limpieza de paquetes todavía: el inventario está guardado, la clasificación no está aprobada.

---

## 2026-12-19 (quinto) — Pantalla siempre encendida y RNDIS descartada

### Hecho

1. **Pantalla siempre encendida**, a petición del usuario:
   `screen_off_timeout=2147483647` (era 30000) y `svc power stayon true` (`stay_on_while_plugged_in=7`).
   Verificado leyendo de la tablet: `mStayOn=true`, `mScreenOffTimeoutSetting=2147483647`.
2. **Prueba de RNDIS (USB tethering)** para ver si el panel podía ir por cable y sin `adb reverse`.

### Evidencia

- `/sys/class/android_usb/android0/functions` → **`mtp,acm,adb`** (sin `rndis`).
- `svc usb setFunction rndis,adb` → **no aplica nada**: dispara un volcado de estado completo
  (bugreport de 42 s, ~6,6 MB, `Killed`) y `sys.usb.state` sigue en `mtp,adb`. ADB intacto, sin
  interfaces nuevas en el host.
- `dumpsys connectivity`: solo `BLUETOOTH_TETHER`; no hay tracker de USB tethering.
- `getprop | grep rndis` → vacío.

### Decisión

- **RNDIS descartado**: este firmware (tablet solo-Wi-Fi) no expone red por USB. Sin `reverse` y sin
  RNDIS, el cable **no puede** llevar los eventos del panel al ordenador.
- Opción recomendada: **Wi-Fi** para los eventos, con **el USB como prueba de identidad** (solo el
  ordenador que ve la tablet en `adb devices` es el que está en el dock). Alternativa B (servidor en
  la tablet) queda como plan si el Wi-Fi no da latencia suficiente; exige un APK.
- La pantalla queda encendida de forma permanente mientras haya alimentación; el bloqueo de pantalla
  sigue activo (no se toca sin pedirlo).

---

## 2026-12-19 (sexto) — Fase C: el panel funciona en la tablet

### Hecho

1. **Panel** (`panel/`): rejilla 4 x 3 con barra de estado (ordenador, página, conexión), botón de
   prueba, botón de hora y navegación a una segunda página. ES5 puro (Chrome 34 no tiene `let`,
   flechas ni `fetch`).
2. **Agente** (`agent/streamdeck_agent.py`): HTTP con biblioteca estándar, token obligatorio en
   `/api/*`, lista cerrada de acciones y comprobación de dock por `adb devices`.
3. **Configuración**: `config/pages.json` (2 páginas x 12 botones) y `config/agent.local.json`
   (token, IP de la tablet, nombre del equipo), este último **ignorado por git**.
4. **Pruebas**: 9 casos sobre el servidor real (`tests/test_agent.py`) — token ausente, botón
   desconocido, acción no autorizada, intento de salir de `panel/`... **9/9 en verde**.
5. **Abierto en la tablet** con `am start … com.android.browser` sobre la IP fija de la tablet y
   verificado **con un toque real** inyectado con `adb shell input tap`.

### Evidencia

- Registro del agente tras el toque en «Prueba»:
  `pulsacion prueba  pagina=principal  accion=test.ping -> ok` y `POST /api/press`.
- El panel muestra el aviso `Prueba: prueba segura: no se ha ejecutado nada` (captura de pantalla).
- La navegación a «Página 2» cambia el título de la barra y los botones (captura).
- `/api/status` en el escritorio: `{"host":"Escritorio","active":true,"dock":"device"}` — el dock se
  detecta por ADB, no por suposición.

### Problemas encontrados y cómo se resolvieron

- **Chrome 34 muere al renderizar**: `com.android.chrome:sandboxed_process1 has died` y página en
  blanco. Se usa el navegador de serie de Samsung (`com.android.browser`).
- **El flex de la rejilla solo pintaba la primera fila** en el motor viejo: reescrita con
  `position: absolute` y `left/top` en porcentaje. Las 12 teclas se ven.
- **ufw bloqueaba el puerto**: la tablet hacía ping al escritorio pero no llegaba ni una petición
  (`Loading…` eterno). Regla añadida solo para la LAN; el agente entonces registró todo.
- **El puerto 8080 estaba ocupado** por un proceso Java del escritorio: el agente usa **8770** y ahora
  avisa con un mensaje claro si el puerto está pillado.

### Pendiente (Fase D)

- Pantalla completa: el navegador se come ~100 px; hace falta WebView/APK o un lanzador que oculte la
  barra (Android 4.2.2 no tiene modo inmersivo).
- Acciones reales (abrir apps, atajos, multimedia) con adaptadores por sistema.
- Reconexión automática tras reinicio del agente o de la tablet.
- Rotar el token: el actual ha quedado escrito en la salida de una sesión de trabajo.

---

## 2026-12-19 (séptimo) — Acciones reales (Maps/Calc) y pantalla casi completa

### Hecho

1. **`app.open` con lista blanca en el agente**: `apps` en la configuración mapea `target` → adaptador
   por sistema (`linux`/`windows`), con `url` (se abre con `xdg-open`) o `cmd` (se parte con `shlex`).
   Botones nuevos: **Maps** y **Calc**.
2. Instalado **galculator** (extra) como calculadora ligera para Linux.
3. **Pantalla completa**: instalado **Lightning Browser 4.5.1** (`acr.browser.lightning`, F-Droid,
   APK de 2,7 MB, `adb install`), con *Hide status bar while browsing*, *Full-screen mode* y *Black
   status bar* activados en `Settings → Display Settings`.
4. Agente: cabeceras `no-store` en los ficheros estáticos (el navegador servía el panel viejo) y
   `session_env()` para lanzar apps gráficas con el socket de Wayland.

### Evidencia

- Toques reales en la tablet (`adb shell input tap`) registrados por el agente:
  `pulsacion maps pagina=principal accion=app.open -> ok` y `pulsacion calc … -> ok`.
- En el escritorio: ventana de Chrome con título **«Google Maps»** y proceso `galculator` vivo con
  ventana de clase `galculator` (`hyprctl clients`).
- Pruebas: **13/13** en verde (4 nuevas para `app.open`: URL, comando, destino desconocido, adaptador
  vacío — con `launcher` inyectado, sin abrir nada).
- Medido: chrome del navegador **115 px → 44 px**; alto útil del panel **485 → 555 px**.

### Lo que no salió, y por qué

- **Lightning no esconde su barra de direcciones**: su «full-screen mode» la oculta al desplazar, y el
  panel no tiene scroll. Probado con hueco al final + `window.scrollTo`: no funciona. Sin gesto real,
  no hay forma. Y **Android 4.2.2 no tiene modo inmersivo** (es de 4.4), así que los 44 px restantes
  solo caen con una app propia (WebView) — tarea de Fase D.
- **Galculator nacía muerto** (`<defunct>`) cuando lo lanzaba el agente: al no haber `WAYLAND_DISPLAY`
  en su entorno, GTK no encontraba el compositor. Arreglado con `session_env()`.
- **El navegador enseñaba el panel viejo**: sin `Cache-Control`, el WebView servía de caché. Arreglado
  con `no-store` en estáticos.
- **`am start` con `&` en la URL** partía la orden en el shell del dispositivo: hay que entrecomillar
  la URL dentro de la orden de `adb shell`.

### Pendiente

- Fase D: app WebView propia para cero cromo, arranque automático del agente y reconexión.
- Cerrar las pestañas de más que han quedado abiertas en Lightning durante las pruebas.

---

## 2026-12-19 (octavo) — Fase A: clasificación del bloatware (sin ejecutar)

### Hecho

- Pregunta del usuario: si he eliminado ya las apps que no son necesarias. **Respuesta: no.** En la
  tablet hay **0 paquetes desactivados** (`pm list packages -d` vacío); la especificación exige
  aprobación previa.
- Clasificados los **211 paquetes**: grupo1 seguras (133), grupo2 servicios Google (10), dudosas (22),
  intocables (46). Volcado en `config/limpieza.txt` y explicado en `docs/fase-a-limpieza.md`.
- Script `scripts/limpieza-tablet.sh`: **por defecto solo lista**; desactivar exige `desactivar grupo1`
  y usa `pm disable-user --user 0` (reversible), con registro fechado en `docs/inventario/` y un
  `revertir` que reactiva lo apuntado.

### Evidencia

- `pm list packages -d` → sin resultados (nada desactivado aún).
- `bash scripts/limpieza-tablet.sh listar` → 133 + 10 + 22 paquetes en sus grupos, los 212 del
  inventario cubiertos sin nombres inventados.
- RAM de línea base antes de tocar nada: **MemFree ~359 MB** de 835 MB.

### Decisión

- No se desactiva nada hasta que el usuario elija grupo. El panel sigue abierto y conectado, y las
  acciones Maps/Calc funcionando.

---

## 2026-12-19 (noveno) — El usuario aprueba grupos 1 y 2; la limpieza NO es posible sin root

### Hecho

1. Aprobados los grupos 1 (133) y 2 (10). Se intentó ejecutar la desactivación.
2. **No funciona**: en la SM-T110, `pm disable`, `pm disable-user` y `pm enable` desde el shell
   responden con un **bugreport (dumpstate) de ~39 s y 95.686 líneas** y dejan el paquete igual.
   Probado con tres paquetes distintos; `pm list packages -d` sigue vacío.
3. El script `limpieza-tablet.sh` ahora **detecta ese bloqueo y se niega a seguir** (exit 3) en vez de
   apuntar «ok»; además redirige `</dev/null` para que adb no se coma la lista y verifica cada paquete
   contra `pm list packages -d`. Borrado el registro falso que se había escrito con el primer intento.
4. Arreglado el **toque duplicado**: el botón escuchaba `touchstart` y `click` (dos POST por toque) y
   el agente no filtraba repeticiones. Ahora un solo camino de eventos + antirrebote de 800 ms en el
   cliente + `dedupe_ms` en el agente.
5. Añadidos **iconos dibujados** por botón (`panel/icons/*.svg` → PNG 96 px): Maps, Calc, Hora y
   Página 2.

### Evidencia

- Un toque en Calc: **un** proceso `galculator` (antes dos) y una sola línea `pulsacion calc` en el
  registro; sin líneas `duplicada`.
- Un toque en Maps: una sola línea `pulsacion maps` y una pestaña nueva en Chrome (antes dos).
- Captura del panel con los cuatro iconos y la barra «conectado».
- Pruebas: **15/15** (nuevas: iconos servidos como PNG y toque repetido que no ejecuta dos veces).

### Decisión

- La limpieza por ADB queda **descartada en esta ROM** sin root. Vía que sí queda: desactivar a mano en
  Ajustes → Administrador de aplicaciones (reversible), o `am force-stop` para aliviar un rato.
- Se le ofrece al usuario hacerlo por UI con adb para las apps que más RAM comen.

---

## 2026-12-19 (décimo) — Segunda y tercera fila llenas, y el panel se ve entero

### Hecho

1. Nuevos botones con acción real: **Hermes** (`hermes desktop --skip-build`), **ChatGPT**
   (chatgpt.com), **WhatsApp** (web.whatsapp.com) y **Nous** (portal.nousresearch.com) en la fila 2;
   **Isaac Sim**, **Isaac Lab** y **MuJoCo** en la fila 3. Siete iconos nuevos dibujados (SVG + PNG).
2. El agente admite un **`probe`** por adaptador: si el programa no está, responde
   `no instalado: <destino>` y no lanza nada (en vez de abrir y fallar en silencio).
3. **La tercera fila se salía por abajo**: el WebView de Lightning es más alto que la zona visible
   (la barra se superpone), así que `height: 100%` daba 588 px cuando solo se ven 555. Tope duro
   `max-height: 528px` en la rejilla: las tres filas caben y las etiquetas se leen.
4. El **aviso** (toast) estaba anclado al fondo de la página, que queda fuera de la pantalla: ahora se
   coloca con JS sobre el borde inferior de la rejilla y sí se ve.

### Evidencia

- Pulsaciones desde el panel y por la API: `hermes`, `chatgpt`, `whatsapp` y `nous` → `ok`; Chrome
  acaba con el título *«ChatGPT: Chat, Work, Create & Code with AI»* y antes *«Nous Portal»*; la
  ventana de Hermes es la misma (el lanzador reutiliza la instancia, no abre otra).
- `isaac-sim`, `isaac-lab` y `mujoco` → `error` con `no instalado` (MoJoCo incluso con
  `ModuleNotFoundError`). Captura del aviso en rojo sobre la rejilla.
- Captura con los 11 botones y las tres filas completas, etiquetas incluidas.
- Pruebas: **17/17** (dos nuevas para `probe`).

### Pendiente

- Isaac Sim / Isaac Lab / MuJoCo: no están instalados aquí. Los adaptadores `windows` están puestos a
  ojo (`isaac-sim.bat`, `isaaclab.bat`, `python -m mujoco.viewer`) y habrá que ajustarlos en el portátil.

---

## 2026-12-19 (undécimo) — Fuera Hora: Bambu Studio y terminal

### Hecho

1. **Bambu** sustituye al botón Hora (slot 3) y **Terminal** ocupa el slot 4 (que estaba libre).
   Iconos originales: el de Bambu Studio (192 px, extraído del AppImage oficial) y el de `foot`.
2. **Terminal funciona**: pulsado desde la tablet, aparece una ventana `foot` (comprobado con
   `hyprctl clients`).
3. **Bambu Studio no se ha podido instalar**, y el botón lo dice:
   - `omarchy/bambustudio-bin` (185 MiB) **no instala**: pide `gstreamer 1.28.9` y el sistema tiene
     `1.28.8`; `gst-plugins-bad-libs` bloquea el cambio. Haría falta un `pacman -Syu` completo, que no
     se hace sin permiso.
   - Se probó el **AppImage oficial** (`v02.09.02.65`, 180 MiB): arranca y muere a los pocos segundos
     con `GLib-GObject-CRITICAL … invalid (NULL) pointer instance` y salida 255, con y sin
     `WAYLAND_DISPLAY` y con `APPIMAGE_EXTRACT_AND_RUN=1`. Borrado tras la prueba.
   - El botón queda con `probe`: `command -v bambu-studio` → la tablet muestra
     **«Error: no instalado: bambu»** en vez de fingir que abre.
4. **El aviso ya no tapa botones**: pasa a ocupar la barra de estado (27 px), así que la tercera fila se
   lee siempre. Antes se comía las etiquetas de Isaac Lab y MuJoCo.
5. La prueba de iconos ahora lee los nombres de `config/pages.json`, así no se queda obsoleta al
   cambiar botones.

### Evidencia

- Captura con Bambu, Calc, Maps y Terminal en la primera fila y el aviso «no instalado: bambu» en la
  barra superior.
- Ventana `foot` abierta tras pulsar Terminal en la tablet.
- Pruebas: **17/17**.

### Pendiente

- Decidir si se hace `pacman -Syu` para poder instalar Bambu Studio desde el repo de Omarchy (o dejarlo
  en el portátil Windows, donde ya lo usas con la impresora).

---

## 2026-12-19 (duodécimo) — La barra del navegador no se puede pintar desde el panel

Pedido: barra del navegador en negro, fondo de la URL negro y letras grises. **No es posible con
Lightning 4.5.1**, y no es por falta de probar:

- Esa barra **no es parte del panel**, es la interfaz del navegador: la página no puede estilarla.
- Añadido `<meta name="theme-color" content="#000000">` a `panel/index.html`: Lightning lo ignora (otros
  navegadores como Chrome sí lo usan). Probado: la barra sigue clara.
- Revisadas las tres pantallas de ajustes de Lightning:
  - **General**: Flash, bloquear anuncios/imágenes, JavaScript, proxy, color mode, user agent, descargas.
    Ninguna opción de tema.
  - **Display**: pestañas, cajones, ocultar barra de estado, full-screen, **Black status bar** (afecta a
    la barra de estado de Android, que además está oculta al navegar), wide viewport, overview. Activado
    y desactivado «Black status bar» para comprobarlo: la barra de la URL no cambia.
  - **Advanced**: ventanas, cookies, restaurar pestañas, codificación, modo de render, contenido de la
    caja de URL. Tampoco hay colores.
- **Lightning 5.1.0** (que sí trae más tema) **no instala**: `INSTALL_FAILED_OLDER_SDK` en Android 4.2.2.

Lo que sí queda, como cambio de esta sesión: **desmarcado «Restore lost tabs on start»**, que era lo que
acumulaba pestañas al reabrir (llegamos a tener 5).

Salidas posibles, para decidir:

1. **App WebView propia** (Fase D): barra negra con la URL en gris —o directamente sin barra—, control
   total. Necesita JDK + SDK de Android (~500 MB) y compilar/firmar el APK.
2. **Parchear el APK de Lightning**: recolorear los recursos del toolbar y volver a firmarlo. Necesita
   JDK + apktool, y al cambiar la firma hay que desinstalar y reinstalar (se pierden los ajustes del
   navegador).

---

## 2026-12-19 (decimotercero) — Un Windows en el dock: el agente no está ahí

Situación: el usuario conecta un **ordenador Windows a la estación Dell** y pulsa Maps: no se abre nada.

Diagnóstico, con medidas:

- `adb devices` en este escritorio → **vacío**: la tablet ya no cuelga del USB de este PC, cuelga del
  Windows (sigue en Wi-Fi: el ping a su IP responde y el panel sigue pidiendo `/api/status`).
- El panel seguía apuntando a **este** agente (`192.168.1.173:8770`), así que una pulsación habría abierto
  Chrome **en Linux**, no en el Windows. El agente, además, se había quedado caído en ese momento.
- En la LAN hay dos Windows (SMB abierto): **192.168.1.167** y **192.168.1.183**. Ninguno tiene SSH (22)
  ni RDP (3389) accesibles, así que **no puedo instalar el agente allí** desde aquí. El `win` de
  `~/.ssh/config` (192.168.1.153) no responde: «No route to host».

Cambio hecho (y probado): **guardia de dock**. Con `require_dock` (por defecto cuando `dock_check` es
`adb`), el agente **rechaza las pulsaciones** si no ve la tablet en su USB:

```
status: {"host":"Escritorio","active":false,"dock":"la tablet no esta en este ordenador"}
press maps: {"result":"error","detail":"este ordenador no tiene la tablet en el dock"}
```

Así no se abre nada en el ordenador equivocado. Pruebas: **18/18**.

Lo que falta para que el panel mande en el Windows: el agente corriendo allí (Python 3 + este repo) y
la tablet abriendo `http://<ip-del-windows>:8770/?t=<token>`. Para eso necesito entrar en el Windows.

---

## 2026-12-20 — Pantalla: una hora de inactividad

Pedido: la pantalla se apaga al cabo de **1 hora** sin actividad (antes estaba en «nunca»).

Aplicado y leído de la tablet:

```
screen_off_timeout           = 3600000   (era 2147483647)
stay_on_while_plugged_in     = 0         (era 7)
dumpsys power: mStayOn=false, mScreenOffTimeoutSetting=3600000
```

Hizo falta **quitar también** `stay_on_while_plugged_in`: con 7 la pantalla no se apagaba nunca estando
en el dock, aunque el *timeout* dijera lo contrario. Sin `svc` (en esta ROM lanza bugreport de 30 s): se
toca con `settings put`. Se despierta tocando o con `input keyevent 224`.

---

## 2026-12-20 (segundo) — Windows 11 en el dock: agente instalado y documentado

El despliegue se hizo ese día en el Windows que estaba en la estación Dell, ejecutando el instalador en la
sesión normal del usuario (en una sesión restringida Windows denegaba la interfaz USB con `Error 5: Access
is denied`, que no es un fallo del panel). Quedó registrado en **`docs/windows-11.md`**, con lo comprobado
y lo que falta por comprobar:

- Instalador, ADB local, panel HTTP, iconos, autenticación y guardia de dock validados; inicio automático
  por usuario (`HKCU\...\Run`) y agente lanzado con `pythonw.exe`.
- Correcciones de portabilidad en el agente: rutas estáticas sin separador inicial, límite de `panel/` con
  rutas canónicas de Windows, `cmd` como lista de argumentos (nombres con espacios), `socket.gethostname()`
  y `adb_path`.
- WhatsApp pasa de `https://web.whatsapp.com` a la **aplicación de Windows** por AppUserModelID
  (`5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App`), comprobado con `Get-StartApps` y cargado al reiniciar
  el agente con `RESTART_WINDOWS.cmd`.
- Pendiente: alcance real de la regla de firewall y la pulsación de WhatsApp tras ese reinicio.

Aviso de estado: los ficheros del instalador (`INSTALL_WINDOWS.cmd`, `scripts/*_windows*.py`,
`Enable-Firewall.ps1`, `tests/test_windows_setup.py`) **siguen solo en aquel equipo**, no en este repo; lo
que sí está aquí es el cambio del agente del commit `968e674`. El documento lo dice en su primera nota.

---

## 2026-12-21 — «La tablet no reacciona»: apuntaba a un ordenador que ya no está

Síntoma: el panel se veía en la tablet, pero el indicador decía **sin ordenador** y ningún botón hacía nada.
El agente estaba `active: true` y con la tablet en el dock (`dock: device`), y recibía `/api/status` cada
3 s, pero `presses: 0`.

Causa: la pestaña de Lightning apuntaba a `192.168.1.183`, que **no es este escritorio**. La bitácora del
19 de diciembre identifica `.183` como uno de los dos Windows del dock (SMB abierto), y hoy no responde ni
a ping ni a HTTP (`ip neigh` → `FAILED`); el escritorio es `192.168.1.173` desde al menos esa fecha. Es el
caso ya previsto: el panel abre el agente del ordenador donde se lanzó por última vez y, si ese equipo se
apaga o cambia de dirección, la página se sigue pintando desde caché pero sus sondeos de estado y sus
pulsaciones no llegan a ninguna parte (`presses: 0` en el agente local, que sí está `active: true` porque
tiene la tablet en su USB).

Arreglo inmediato: `am force-stop acr.browser.lightning` y `am start` con
`http://192.168.1.173:8770/?t=<token>`. Comprobado: indicador «conectado», y un toque en *Calc* deja
`presses: 1, action: app.open, id: calc` y abre galculator en el escritorio.

Pendiente de fondo, dos cosas:

- **Dirección estable** para cada ordenador del dock: reserva DHCP por MAC (`e4:42:a6:10:88:fd` para el
  escritorio) o IP estática. El lanzador del agente Windows ya reapunta la tablet a su propia dirección,
  pero aquí no hay nada equivalente: si esta IP cambia, hay que reabrir la pestaña a mano.
- **Traspaso entre ordenadores**: cuando la tablet cambia de dock, ningún agente reapunta al otro. Es la
  transición que el despliegue de Windows dejó sin verificar (`docs/windows-11.md`).

---

## 2026-12-21 (segundo) — El nombre del ordenador, el botón de cerrar y la barra que no se deja ocultar

Tres encargos y una pregunta. Dos hechos y verificados; el tercero, no conseguido, con las pruebas.

**1. Arriba a la izquierda, el nombre del ordenador.** El panel enseñaba el `host_name` de la
configuración («Escritorio»), que es un alias. Ahora el agente manda `host` = `socket.gethostname()`
(«omarchy» en este equipo, el nombre del Windows en el otro) y `alias` aparte. En la tablet se lee
`omarchy` y, cuando el dock está en el Windows, saldrá el nombre de ese equipo.

**2. El primer botón cierra la ventana activa.** `Maps` sale de la página principal y en su sitio va
**Cerrar** con una X dibujada (`panel/icons/close.png`, 96x96, hecha con ImageMagick: roja, trazos
redondeados). Acción nueva en la lista cerrada: `{"type": "window.close"}`, sin argumentos.
En Hyprland 0.5x el dispatcher clásico ya no existe: `hyprctl dispatch killactive` responde
`hl.dispatch: expected a dispatcher (e.g. hl.dsp.window.close())`, y el que funciona es
`hl.dsp.window.close()`. El agente prueba ese y cae a `killactive`, `xdotool` o `wmctrl` según lo que
haya. En Windows no está implementado y lo dice. Verificado con un toque real en la tablet, con
`galculator` delante: `presses: 1, action: window.close, id: cerrar` y la ventana desaparece.

**3. La barra del navegador como vista inicial: no conseguido.** Medido en la tablet:
`window.innerHeight` = 600 con la barra puesta; `document.documentElement.scrollHeight` = 600 aunque se
añada una franja de 60 u 80 px al final, y `window.scrollTo`, `documentElement.scrollTop` y
`body.scrollTop` se quedan todos en 0: el WebView no deja desplazar el documento, así que no hay scroll
que dispare el gesto de Lightning. Tampoco lo dispara un `input swipe` sintético por ADB (probado corto,
largo y en cuatro coordenadas), que sí lo hizo una vez con la maquetación anterior. Conclusión: sin saber
el gesto exacto que usa el usuario con el dedo, no se puede reproducir desde código. Queda pendiente.

**Pregunta: ¿qué pasa al intercambiar el escritorio y el Windows en el dock?** Nada automático. La
tablet abre la URL que le dieron por última vez; el agente del otro equipo no la reapunta. Con el
Windows apagado se ve como «sin ordenador» (ver la entrada anterior). Las salidas: que cada equipo, al
ver la tablet en su USB, abra la pestaña con su propia dirección —el runtime de Windows ya lo hace,
aquí no existe todavía— o fijar direcciones por MAC y cambiar a mano.

---

## 2026-12-21 (tercero) — El runtime de Linux: la tablet se reapunta sola al ordenador del dock

Pedido: «que cada ordenador, al ver la tablet en su USB, abra él mismo la pestaña con su IP y su token».
Era la transición que faltaba al mover el dock entre el escritorio y el Windows.

Hecho: `scripts/linux_runtime.py`, el equivalente Linux del `windows_runtime.py`, corriendo como servicio de
usuario (`~/.config/systemd/user/streamdeck-runtime.service`, `enable --now`). Cada 3 s mira `adb devices`;
si la tablet aparece, si cambia la IP LAN de este equipo o si el navegador de la tablet ya no está vivo,
abre `http://<ip>:8770/?t=<token>` con `am force-stop` + `am start` (una sola pestaña). Con la misma URL
abierta y el navegador vivo no toca nada; 10 s de margen entre intentos fallidos.

Comprobado en la tablet: a los 5 s de arrancar el servicio, `panel abierto en la tablet:
http://192.168.1.173:8770/` con una pestaña; 20 s después, registro vacío. `am force-stop` del navegador →
reapertura sola en 6 s y luego silencio. Detalle en `docs/runtime.md`; 6 pruebas nuevas
(`tests/test_runtime.py`), 32 en total.

Lo que sigue sin resolverse es la barra del navegador como vista inicial. El usuario dice que basta
arrastrar un dedo de abajo arriba por el centro, y con el dedo funciona, pero no se puede reproducir desde
el software de este lado: `input swipe` sintético no dispara el gesto (en 4.2.2 no acepta duración, solo
cuatro argumentos), el documento no se puede desplazar por código y `/dev/input/event1` es `root:input`,
así que sin root tampoco hay `sendevent`. Lightning tiene *Full-screen mode* activado: esconde la barra al
desplazar, y no hay ajuste para que arranque sin ella.
