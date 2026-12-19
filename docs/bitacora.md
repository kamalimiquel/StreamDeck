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
