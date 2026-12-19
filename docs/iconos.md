# Iconos: de dónde salen

Los iconos del panel son los **originales de cada programa**, no dibujos. Todos están normalizados a
PNG de 96 x 96 px (`magick -background none origen -resize 88x88 -gravity center -extent 96x96`).

| Botón | Fichero | Origen |
|---|---|---|
| Maps | `maps.png` | Icono de producto de Google: `gstatic.com/images/branding/product/2x/maps_96in128dp.png` |
| Calc | `calc.png` | Icono de **galculator** instalado: `/usr/share/icons/hicolor/scalable/apps/galculator.svg` |
| Hermes | `hermes.png` | Icono de la app de escritorio: `~/.hermes/hermes-agent/apps/desktop/assets/icon.png` |
| ChatGPT | `chatgpt.png` | Logotipo de OpenAI desde Wikimedia Commons (`ChatGPT_logo.svg`); el favicon de openai.com solo trae 48 px |
| WhatsApp | `whatsapp.png` | Favicon oficial de whatsapp.com (`favicon.ico`, 194 px) |
| Nous | `nous.png` | Logotipo de **Nous Research** (wordmark «NOUS RESEARCH»), del avatar oficial de la organización en GitHub (`github.com/nousresearch.png`, 420 px). Antes llevaba el favicon del portal, que es la misma mascota que el icono de Hermes y se confundían |
| Isaac Sim | `isaac-sim.png` | Icono oficial de la app en el repo de Isaac Sim (`isaacsim.app.setup/data/nvidia-omniverse-isaacsim.ico`, fotograma de 256 px) |
| Isaac Lab | `isaac-lab.png` | Isaac Lab no publica icono propio: su documentación usa el logotipo de NVIDIA (`IsaacLab/docs/source/_static/NVIDIA-logo-white.png`) |
| MuJoCo | `mujoco.png` | Favicon de mujoco.org (48 px, escalado) |
| Bambu | `bambu.png` | Icono oficial de Bambu Studio, extraído del AppImage (`BambuStudio.png`, 192 px) |
| Terminal | `terminal.png` | Icono de **foot** instalado (`/usr/share/icons/hicolor/scalable/apps/foot.svg`) |
| Página 2 | `next.png` | Dibujada para el proyecto (no corresponde a ningún programa) |

## Aviso de marcas

Estos iconos son **marcas de sus titulares** (Google, OpenAI, WhatsApp/Meta, Nous Research, NVIDIA,
Google DeepMind) y se incluyen solo para identificar los programas que abren los botones. La licencia
MIT del repositorio **no cubre los iconos**. Si se quiere un repositorio limpio de marcas, basta con
sustituir `panel/icons/*.png` por los SVG dibujados que hubo antes (están en el historial de git,
commit `ff2b7b9`) o sacarlos del control de versiones.

## Cómo se regeneran

```bash
# ejemplo: de un .ico con varios tamaños, el fotograma mayor
magick identify icono.ico                       # ver tamaños
magick -background none "icono.ico[8]" -resize 88x88 -gravity center -extent 96x96 salida.png
```
