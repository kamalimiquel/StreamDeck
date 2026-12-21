# Windows 11: instalación, cambios y verificación

Registro del despliegue realizado el **20 de diciembre de 2026**, tomando como
base el commit `968e6749dd58e6342fb928c9ac740f553998c1f6`.

> **Estado en este repositorio.** El despliegue se hizo en un Windows 11 que estaba
> en el dock. Del código, aquí solo está el cambio del agente de ese commit
> (`session_env()` y `DETACHED_PROCESS`); los ficheros del instalador
> (`INSTALL_WINDOWS.cmd`, `scripts/*_windows*.py`, `Enable-Firewall.ps1` y
> `tests/test_windows_setup.py`) viven todavía en aquel equipo y **no están en
> este repositorio**. Este documento describe cómo quedó montado allí, no un
> instalador que se pueda ejecutar desde un clon.

## Resultado comprobado

El instalador ejecutado por el usuario en su sesión normal de Windows confirmó:

- Código y ADB instalados y configuración local disponible.
- Panel HTTP, JavaScript, CSS e iconos servidos correctamente.
- Comandos Windows, antirrebote y guardia USB validados.
- Tablet autorizada en el USB de este ordenador.
- Inicio automático registrado para este usuario.
- Lanzamiento del agente de Windows.

La evidencia de USB, registro de inicio y lanzamiento es la salida del instalador
mostrada por el usuario. La comprobación de comandos usa un lanzador de prueba:
verifica los argumentos sin abrir todas las aplicaciones durante la validación.

Quedan por comprobar el alcance de la regla de firewall y la pulsación real de
WhatsApp después de recargar su nuevo adaptador de aplicación nativa.

## Comunicación con la tablet

La tablet abre el panel HTTP del ordenador mediante la red local. Las pulsaciones
envían el identificador de un botón a `POST /api/press`; el agente resuelve la
acción contra su configuración local.

El USB identifica al ordenador conectado al dock. Con `dock_check: "adb"` y
`require_dock: true`, un equipo que no ve la tablet autorizada por USB rechaza
las pulsaciones. Estar en la misma Wi-Fi no basta para ejecutar acciones.

Se mantiene la arquitectura probada para Android 4.2.2: eventos por la LAN e
identificación por USB. Las pruebas previas de este repositorio descartaron
`adb reverse`, scrcpy y RNDIS en ese firmware.

## Correcciones del agente

| Área | Cambio y motivo |
|---|---|
| Archivos estáticos | Se eliminan los separadores iniciales de la URL antes de resolver una ruta Windows. `/panel.js` debe apuntar a `panel/panel.js`, en lugar de la raíz de la unidad. |
| Límite del directorio | Se comprueba la ruta canónica y su directorio común con `panel/`, incluyendo separadores Windows y rutas codificadas. |
| Ejecutables con espacios | Los adaptadores admiten `cmd` como lista de argumentos. Las cadenas Windows se pasan a Windows sin dividirlas con `shlex(..., posix=False)`, que conservaba comillas dentro del nombre del ejecutable. |
| Nombre del equipo | `socket.gethostname()` sustituye al valor por defecto basado en `os.uname()`, no disponible en Windows. |
| ADB | `adb_path` permite usar Platform-Tools desde el proyecto sin depender del PATH global. Las consultas de dispositivos evitan abrir una consola adicional. |

La lista cerrada de acciones y la comprobación de propiedad del dock se conservan.
El token se guarda en la configuración privada del ordenador.

## Componentes del despliegue Windows

Ficheros del despliegue, tal como quedaron en el equipo Windows (no versionados
aquí, ver la nota del principio):

| Archivo | Función |
|---|---|
| `INSTALL_WINDOWS.cmd` | Instala desde los ZIP locales, valida el agente y el USB, registra el inicio e inicia el proceso. |
| `START_WINDOWS.cmd` | Inicia el agente con `pythonw.exe` en el escritorio del usuario. |
| `RESTART_WINDOWS.cmd` | Reinicia únicamente el agente de este proyecto para recargar los adaptadores. |
| `scripts/prepare_windows.py` | Identifica los ZIP por su contenido, extrae dentro del proyecto, conserva archivos locales y aplica el parche al código revisado. |
| `scripts/validate_windows.py` | Comprueba HTTP, recursos, autenticación, argumentos, antirrebote, guardia y presencia real de la tablet. |
| `scripts/enable_startup.py` | Registra el inicio por usuario después de una validación satisfactoria. |
| `scripts/windows_runtime.py` | Mantiene el agente y abre Lightning cuando aparece la tablet por USB. |
| `scripts/restart_windows.py` | Identifica el proceso por ejecutable y ruta del proyecto antes de reiniciarlo en la sesión normal. |
| `scripts/Enable-Firewall.ps1` | Prepara una regla limitada a TCP 8770, Python, perfil privado y subred local. Requiere administrador. |
| `tests/test_windows_setup.py` | Pruebas de preparación, extracción, conservación de archivos y resolución de rutas Windows. |

## Dependencias e instalación

Se ha utilizado **Python 3.12.10** y **Android SDK Platform-Tools
37.0.3-16887417**, cuyo ADB informa la versión **1.0.41**. El agente y los scripts
Python utilizan la biblioteca estándar.

Los ZIP originales se guardan en la carpeta Descargas:

- `StreamDeck-main.zip`, obtenido desde Code → Download ZIP en GitHub.
- `platform-tools-latest-windows.zip`, obtenido de Android Developers para Windows.

El instalador acepta nombres con sufijos de descarga porque identifica el contenido.
Los binarios de Platform-Tools se extraen a `tools/platform-tools/` y quedan fuera
del control de versiones.

Desde la carpeta del proyecto:

```powershell
.\INSTALL_WINDOWS.cmd
```

Si ADB muestra `unauthorized`, hay que aceptar la autorización de depuración USB
en la pantalla de la tablet y repetir la validación.

El agente gráfico se ejecuta en la sesión del usuario. La entrada de inicio vive
en `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`, con el nombre
`StreamDeck`, y apunta a `pythonw.exe` y `scripts/windows_runtime.py`.

## Aplicaciones configuradas en Windows

| Botón | Destino |
|---|---|
| Maps | Google Maps en el navegador predeterminado. |
| Calc | Calculadora de Windows. |
| Bambu | `C:\Program Files\Bambu Studio\bambu-studio.exe`, como un único argumento. |
| Terminal | PowerShell en una ventana de terminal. |
| ChatGPT | `https://chatgpt.com`. |
| WhatsApp | Aplicación instalada de Windows, mediante su AppUserModelID. |
| Nous | `https://portal.nousresearch.com`. |
| Hermes / Isaac Sim / Isaac Lab / MuJoCo | Adaptadores con comprobación previa; estas aplicaciones no se instalan durante este despliegue. |

### WhatsApp: aplicación de Windows

El perfil inicial usaba `https://web.whatsapp.com` y abría el navegador. A petición
del usuario se cambia el adaptador Windows para abrir la aplicación instalada:

```json
"whatsapp": {
  "windows": {
    "cmd": [
      "C:\\Windows\\explorer.exe",
      "shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App"
    ]
  }
}
```

El identificador se ha comprobado con `Get-StartApps`. El agente carga el perfil
al arrancar: una edición de la configuración requiere reiniciar el agente para
que el siguiente toque utilice el nuevo adaptador.

Desde la sesión normal de Windows:

```powershell
.\RESTART_WINDOWS.cmd
```

## Apertura del panel al conectar el dock

El lanzador comprueba el estado USB cada tres segundos. Cuando la tablet pasa a
estar disponible, abre Lightning con la dirección de este ordenador y su token
local. También puede actualizar el destino si cambia la dirección LAN del equipo.

El lanzamiento se repite al reconectar la tablet y los errores se reintentan con
espera. No se envía una orden ADB por cada pulsación. La vuelta automática a otro
ordenador requiere un mecanismo equivalente en ese equipo; no se ha verificado
esa transición en este despliegue. De hecho, cuando ese Windows dejó de estar
encendido, la tablet se quedó apuntando a su dirección y el panel dijo «sin
ordenador» hasta volver a abrirlo contra el ordenador activo
(ver `docs/bitacora.md`, 2026-12-21).

## Pruebas y evidencia

| Comprobación | Resultado |
|---|---|
| Preparación Windows | Nueve pruebas automáticas aprobadas. |
| HTML, JavaScript y CSS | HTTP 200 y contenido esperado. |
| Iconos declarados en páginas | HTTP 200 y formato PNG. |
| API sin token | HTTP 401. |
| Botón desconocido | HTTP 400. |
| Bambu con ruta que contiene espacios | Argumentos correctos en el lanzador de prueba. |
| Dos pulsaciones del mismo botón en menos de 800 ms | Una sola ejecución. |
| Pulsación sin propiedad USB del dock | Rechazo HTTP 409, sin lanzamiento. |
| Acceso fuera de `panel/` | HTTP 404. |
| USB real y arranque por usuario | Confirmados por la ejecución del instalador en la sesión normal de Windows. |
| WhatsApp nativo | Perfil actualizado; comprobación tras reiniciar pendiente. |

Durante la preparación, la sesión restringida podía ejecutar las pruebas HTTP,
pero Windows denegaba la apertura de la interfaz USB con `Error 5: Access is denied`.
La validación USB se completó al ejecutar el instalador en la sesión normal del
usuario. Este error de contexto no debe confundirse con un fallo del panel.

## Firewall y datos locales

El puerto del panel es **TCP 8770**. La regla preparada limita el acceso a la
subred local y al perfil privado. No se ha verificado desde esta sesión si existe
ya una regla equivalente; la captura del instalador mantiene este punto pendiente.
La autorización USB no demuestra por sí sola el alcance de una regla de red.

Se excluyen de Git `config/agent.local.json`, `runtime/`, `tools/` y las cachés Python.
La configuración real contiene el token y datos locales; el directorio de ejecución
puede contener claves ADB, registros y una URL con el token. La documentación
publicada utiliza ejemplos y no incluye esos archivos privados.
