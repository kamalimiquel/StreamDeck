# La tablet en este escritorio: USB, MTP y ADB

Notas técnicas del **Galaxy Tab 3 Lite SM-T110** conectada al dock del escritorio Omarchy. Todo lo que
sigue está medido en este equipo el 2026-12-19; si algo cambia, se actualiza aquí y se anota en la bitácora.

## Identificación

| Dato | Valor |
|---|---|
| USB ID | `04e8:6860` (Samsung, MTP) |
| Nombre USB | `SAMSUNG_Android` |
| Serie | `3004e0b32d129100` |
| `bcdDevice` | `4.00` |
| Ruta física | `pci-0000:00:15.0-usb-0:1.3.3` — detrás del **dock Dell** (`0bda:5487`) |
| Nodo TTY | `/dev/ttyACM0` (interfaz 01, driver `cdc_acm`) |
| Nodo estable | `/dev/serial/by-id/usb-SAMSUNG_SAMSUNG_Android_3004e0b32d129100-if01` |
| Nombre MTP del volumen | `SAMSUNG Android` → raíz `Tablet` |

- Sin `adb` **no se puede leer el modelo exacto** (`ro.product.model`). El nombre del modelo en USB es
  genérico («Galaxy series, misc. (MTP mode)»). El SM-T110 y Android 4.2.2 vienen de la especificación
  del proyecto, no del descriptor USB.
- El dock **sí pasa datos**: no es solo alimentación.

## Comandos útiles (sin `lsusb`, sin `dmesg`)

```bash
# Inventario USB desde sysfs
for d in /sys/bus/usb/devices/*/; do
  [ -f "$d/idVendor" ] && printf '%s %s:%s %s %s\n' "$(basename "$d")" \
    "$(cat "$d/idVendor")" "$(cat "$d/idProduct")" \
    "$(cat "$d/manufacturer" 2>/dev/null)" "$(cat "$d/product" 2>/dev/null)"
done

journalctl -k -n 25 --no-pager          # en vez de dmesg (sin privilegios falla)
udevadm info -q property -n /dev/ttyACM0 | head -40
gio mount -l                            # prueba de que el volumen MTP está montado
```

## Montaje y URI MTP

La URI **no** es `mtp://usb:001,044/` (se interpreta mal y da «Couldn't find matching udev device»).
La forma válida es `mtp://<VENDOR>_<MODEL>_<serie>/`, que se obtiene del monitor de volúmenes con el
Python **del sistema** (el intérprete de Hermes no tiene `gi`):

```bash
/usr/bin/python3 - <<'EOF'
import gi; gi.require_version('Gio','2.0')
from gi.repository import Gio
for v in Gio.VolumeMonitor.get().get_volumes():
    a = v.get_activation_root()
    print(v.get_name(), v.get_identifier('unix-device'), a.get_uri() if a else None)
EOF
# -> SAMSUNG Android /dev/bus/usb/001/044 mtp://SAMSUNG_SAMSUNG_Android_3004e0b32d129100/

gio mount "mtp://SAMSUNG_SAMSUNG_Android_3004e0b32d129100/"
```

**Trampa:** `ls /run/user/1000/gvfs` sale **vacío** aunque esté montado (gvfs 1.62 lo expone como
`GDaemonMount`, sin entrada en el árbol FUSE). Eso explica que la tablet no aparezca en el gestor de
archivos aunque el montaje funcione. No concluir «no hay dispositivo» desde ese `ls`.

## Rendimiento y límites del canal

- MTP es un protocolo de alto nivel: sirve para ficheros, **no** para latencia baja ni para empujar
  eventos de botón en tiempo real. Para el panel (32 ms de respuesta deseables) hay que valorar ADB o Wi-Fi.
- La tablet está en **modo MTP** (desbloqueada y con «Transferencia de archivos» elegido). En «solo
  carga» no hay volumen MTP: importante para el arranque automático del panel.

## ADB (instalado y autorizado)

- `android-tools` 37.0.0.p1-1 y `scrcpy` 5.0.1-1 instalados; `adb devices` da **`device`**.
- Dispositivo: `model:SM_T110 product:goyawifi`, `Android 4.2.2` (SDK 17), build `JDQ39`,
  fingerprint `samsung/goyawifixx/goyawifi:4.2.2/JDQ39/T110XXUANJ2:user/release-keys`, `ro.debuggable=0`.
- `adb forward` sí; **`adb reverse` no** (`adb: error: closed`) — limitación real de 4.2.2.
- **`scrcpy` no sirve en esta tablet**: intenta `reverse`, cae a `forward` y su servidor muere en el
  dispositivo (`Segmentation fault`). Para evidencia visual, `screencap` + `adb pull`.
- Medidas y decisiones de transporte en [`canal-datos.md`](canal-datos.md).
- Inventario de paquetes del día: [`inventario/paquetes-2026-12-19.txt`](inventario/paquetes-2026-12-19.txt).



## Pantalla: apagado por inactividad (1 hora)

Estado actual (2026-12-20): la pantalla se apaga **tras una hora sin tocar nada**, aunque esté
enchufada. Antes estaba a «nunca», que es lo que pedía el usuario el día anterior; se cambió a petición
suya.

```bash
adb shell settings put system screen_off_timeout 3600000   # 1 hora en ms (antes 2147483647)
adb shell settings put global stay_on_while_plugged_in 0  # que el "siempre encendido" no pise el tiempo
```

Verificación (leído de la tablet):

```bash
adb shell settings get system screen_off_timeout          # 3600000
adb shell settings get global stay_on_while_plugged_in    # 0
adb shell dumpsys power | grep -E "mStayOn|mScreenOffTimeoutSetting"   # mStayOn=false, 3600000
```

- Las dos cosas son necesarias: con `stay_on_while_plugged_in` a 7 (AC/USB/inalámbrico) la pantalla
  **no se apagaba nunca** estando en el dock, hiciera lo que hiciera el *timeout*.
- **No usar `svc power stayon false`**: en esta ROM `svc` lanza un bugreport de ~30 s y no aplica el
  cambio. Se toca el ajuste directamente con `settings`.
- Se despierta tocando la pantalla o con `adb shell input keyevent 224`.
- Para volver a «nunca encendida»: `settings put system screen_off_timeout 2147483647` y
  `settings put global stay_on_while_plugged_in 7`.

## Colisión de puerto serie

Un Android en MTP registra `cdc_acm` y se queda con `/dev/ttyACM0`, que es exactamente el nodo de la
**MKR WiFi 1010** de este escritorio. Con la tablet enchufada, `arduino-cli upload` apuntaría al módem
del teléfono. Desenchufar la tablet (o usar `/dev/serial/by-id/...` de la placa) antes de flashear.
