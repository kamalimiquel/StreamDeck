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
