# Fase A — limpieza de la tablet: propuesta, no ejecutada

Estado: **clasificación hecha, nada desactivado todavía** (2026-12-19). En la tablet hay **0 paquetes
desactivados** (`pm list packages -d` sale vacío): la especificación pide aprobación previa y esa
aprobación es lo que falta.

- Inventario de partida: [`inventario/paquetes-2026-12-19.txt`](inventario/paquetes-2026-12-19.txt) — **211 paquetes**.
- Clasificación: [`../config/limpieza.txt`](../config/limpieza.txt).
- Herramienta: [`../scripts/limpieza-tablet.sh`](../scripts/limpieza-tablet.sh) — por defecto **solo lista**;
  desactivar exige pedirlo por grupo y deja un registro con fecha en `docs/inventario/`.

## Grupos

| Grupo | Paquetes | Qué es | Riesgo |
|---|---|---|---|
| **grupo1** — seguras | 133 | Bloatware de Samsung y Google que este panel no usa: S Cloud/backup, Dropbox, SNS, ShareShot/AllShare, Kies, Galaxy Apps, G+, Hangouts, Play Music/Videos/Kiosk, Flipboard, widgets de Yahoo/AccuWeather, impresión, fuentes extra, apps de test de fábrica, Chrome de la tablet, etc. | Bajo. Nada de lo que usa el panel. |
| **grupo2** — servicios Google | 10 | `com.google.android.gms`, `gsf`, `vending` (Play Store), TTS, TalkBack, configupdater, location, calendario y reloj de Samsung | **Medio.** Es el mayor ahorro de RAM, pero deja la tablet sin Play Store ni servicios de Google. Para un panel dedicado tiene sentido; conviene decidirlo aparte. |
| **dudoso** — no tocar sin decidir | 22 | Cámara, galería, reproductor de vídeo, MyFiles, navegador de serie, visor HTML, IMS/teléfono, FOTA y SyncML (actualizaciones), servicios Marvell (térmico, USB), selector de fondo de pantalla | No se toca: o no está claro, o es la red de seguridad (navegador de serie y actualizaciones). |
| **intocable** | 46 | Núcleo: `android`, SystemUI, Settings, lanzador, keyguard, teclado, proveedores (media, contactos, ajustes), MTP, instalador de paquetes, `com.android.phone`… | Se queda tal cual. |

## Cómo se hace (y cómo se deshace)

```bash
bash scripts/limpieza-tablet.sh listar              # ver los grupos, no toca nada
bash scripts/limpieza-tablet.sh desactivar grupo1   # reversible
bash scripts/limpieza-tablet.sh revertir            # vuelve a activar lo del registro de hoy
```

- Se usa `pm disable-user --user 0`, que **desactiva sin borrar**: `pm enable` lo devuelve.
- Cada paquete desactivado se apunta en `docs/inventario/desactivados-<fecha>.txt` con `ok` o `FALLO`.
- No se desinstala nada (`pm uninstall`) en esta fase: primero funciona desactivado, y si la tablet
  lleva días estable, se decide.

## Qué se espera ganar (a medir)

- RAM libre: línea base de hoy **~359 MB libres** de 835 MB totales (medida justo antes de la propuesta).
- Menos servicios despertando la tablet (S Cloud, SNS, Yahoo, Play Store), que es también batería y
  arranque más rápido.
- La comprobación tras desactivar: `pm list packages -d` (que aparezcan), `/proc/meminfo`, que el panel
  siga conectado y que la tablet **no** muestre avisos de cierre forzado. Si algo se rompe, `revertir`.

## Lo que no se va a hacer

- No root, no flasheo, no borrar APKs del sistema, no tocar el lanzador, el teclado ni los proveedores.
- No desactivar el navegador de serie ni el visor HTML: son la vía de rescate si Lightning falla.
- No desactivar FOTA/SyncML sin hablarlo: son las actualizaciones (aunque la tablet esté descatalogada).
