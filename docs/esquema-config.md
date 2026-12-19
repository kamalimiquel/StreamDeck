# Esquema de configuración (borrador)

Propuesta de formato JSON único, compartido por la tablet y el agente (Fase C). **Borrador de diseño,
todavía no implementado**: sirve para discutir el modelo de datos antes de escribir código.

## Principios

1. **Una acción lógica, varios adaptadores.** El botón dice *qué* quiere hacer (`app.open`, `key.press`);
   el agente decide *cómo* en su sistema (`windows`, `linux-x11`, `linux-wayland`).
2. **Nada de comandos arbitrarios desde la tablet.** La tablet solo envía un `button.id`; el agente
   resuelve ese id contra la configuración que él mismo tiene en disco. Un id desconocido es un error.
3. **Páginas antes que botones pequeños.** La rejilla es siempre 4 x 3; crecer es añadir páginas.
4. Las diferencias por equipo son **excepciones explícitas**, no perfiles paralelos.

## Ejemplo

```json
{
  "version": 1,
  "panel": {
    "name": "StreamDeck",
    "columns": 4,
    "rows": 3,
    "orientation": "landscape",
    "status_bar": true
  },
  "pages": [
    {
      "id": "media",
      "title": "Multimedia",
      "buttons": [
        {
          "slot": 1,
          "id": "play_pause",
          "label": "Play",
          "icon": "play",
          "action": { "type": "key.press", "combo": "media_play_pause" }
        },
        {
          "slot": 2,
          "id": "volume_up",
          "label": "Vol+",
          "icon": "volume-up",
          "action": { "type": "key.press", "combo": "audio_vol_up", "repeat": 1 }
        },
        {
          "slot": 3,
          "id": "obs_record",
          "label": "Grabar",
          "icon": "record",
          "requires": ["obs"],
          "action": {
            "type": "app.command",
            "target": "obs",
            "adapters": {
              "windows": { "exe": "C:/Program Files/obs-studio/bin/64bit/obs64.exe", "args": ["--startrecording"] },
              "linux-x11": { "cmd": "obs-cli recording start" },
              "linux-wayland": { "cmd": "obs-cli recording start" }
            }
          }
        },
        { "slot": 4, "id": "goto_terminal", "label": "Terminal", "action": { "type": "page.goto", "page": "terminal" } }
      ]
    },
    {
      "id": "terminal",
      "title": "Terminal",
      "buttons": [
        { "slot": 1, "id": "back", "label": "Atrás", "action": { "type": "page.back" } }
      ]
    }
  ],
  "fallback_page": {
    "title": "Sin ordenador",
    "message": "Conecta el ordenador al dock"
  }
}
```

## Campos

| Campo | Tipo | Notas |
|---|---|---|
| `version` | int | Sube cuando cambie el esquema. |
| `panel.columns` / `panel.rows` | int | Fijos en 4 y 3 por decisión de diseño; el agente valida. |
| `pages[].id` | string | Estable; es lo que referencia `page.goto`. |
| `pages[].buttons[].slot` | int 1-12 | Posición en la rejilla (izq→der, arriba→abajo). |
| `buttons[].id` | string | **Lo único que viaja desde la tablet.** Único en todo el perfil. |
| `buttons[].label` | string | Corto: cabe en un botón de ~4 cm. |
| `buttons[].icon` | string | Nombre de icono del set local; nunca una URL. |
| `buttons[].action.type` | enum | `app.open`, `app.command`, `script.run`, `key.press`, `media.*`, `page.goto`, `page.back`. |
| `buttons[].action.adapters` | objeto | Por sistema; el agente elige la clave que le toca. |
| `buttons[].requires` | string[] | Capacidades necesarias; si faltan, el botón se pinta deshabilitado y lo dice. |
| `fallback_page` | objeto | Lo que ve la tablet sin ordenador controlable (criterio de aceptación 4). |

## Acciones permitidas (lista cerrada)

`app.open` abrir aplicación · `app.command` lanzar la app con argumentos fijos · `script.run` ejecutar
un script **de una lista blanca de rutas** · `key.press` inyectar un combo de teclas multimedia/atajo ·
`page.goto` / `page.back` navegar · (`media.*` se resuelve como `key.press` donde no haya API).

Todo lo demás se rechaza en el agente. La validación del esquema y de la lista de acciones es
responsabilidad del agente, no de la tablet.

## Cuestiones abiertas

- ¿`script.run` con rutas de la lista blanca o solo con `app.command` para no abrir ejecución arbitraria?
- Iconos: ¿PNG a 64 px en el propio repo o fuente de iconos web? En Android 4.2.2 conviene lo primero.
- Cómo se versiona el perfil al cambiar de ordenador (¿el agente sirve el JSON o la tablet lo cachea?).
