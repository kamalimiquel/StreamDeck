# StreamDeck — Definición funcional y técnica

**Origen:** este documento es la especificación *TabDeck* (`~/Projects/TabDeck_Definicion.md`,
19 de diciembre de 2026), trasladada al repositorio `StreamDeck` con el nombre definitivo del proyecto.
La copia literal del original se conserva en [`origen-tabdeck.md`](origen-tabdeck.md).
**Estado:** especificación inicial; implementación pendiente.

## 1. Objetivo

Convertir una **Samsung Galaxy Tab 3 Lite SM-T110 de 7 pulgadas**, con **Android 4.2.2**, en un panel
táctil tipo Stream Deck para controlar el ordenador que esté conectado en ese momento a una **estación
docking USB-C**. Los ordenadores podrán utilizar **Windows 11 o Linux**. No se incluyen controles para
impresora Bambu, Jetson ni otros dispositivos independientes.

## 2. Decisiones acordadas

- La tablet estará conectada por **USB al dock**. Queda por decidir, tras una prueba técnica, si el USB
  transportará también los comandos o solo suministrará alimentación.
- Un **agente ligero multiplataforma en Python 3** se instalará en cada ordenador.
- La interfaz tendrá **orientación horizontal**, **4 columnas × 3 filas = 12 botones grandes por página**
  y una barra discreta de conexión y página activa.
- Los botones serán **prácticamente los mismos en todos los ordenadores**: nombres, disposición y
  acciones lógicas comunes. Los adaptadores del agente ejecutarán la operación apropiada para Windows o Linux.
- Se añadirán **páginas** antes que reducir el tamaño de los botones.
- La interfaz de Android será ligera, preferentemente HTML/CSS/JavaScript clásico, compatible con su
  navegador o un WebView viable.
- La selección del ordenador activo deberá ser automática cuando sea técnicamente posible; no se supondrá
  que el dock proporciona por sí mismo una señal de identificación.

## 3. Arquitectura candidata

```text
Samsung SM-T110 (panel táctil)
        |
        | USB al dock (datos por verificar)
        v
Dock USB-C ----- Ordenador activo (Windows 11 / Linux)
                          |
                          v
                 Agente StreamDeck (Python 3)
                 |- Configuración/perfil JSON común
                 |- Adaptador Windows
                 |- Adaptador Linux X11
                 `- Adaptador Linux Wayland (según capacidades)
```

**Primera opción por validar:** canal de datos USB usando ADB y un componente mínimo en Android. En
Android 4.2.2 no debe darse por disponible `adb reverse`; investigar `adb forward` y el servicio
correspondiente en la tablet. **Plan alternativo:** USB para alimentación y comunicación por Wi-Fi con
mecanismo fiable de identificación del equipo activo. No asumir que estar en la misma Wi-Fi equivale a
estar conectado al dock.

## 4. Interfaz y comportamiento

- Pantalla horizontal con 12 botones táctiles (4 × 3), iconos claros y etiquetas breves.
- Barra de estado: conexión, nombre del ordenador activo y página actual.
- Página de espera cuando no haya un ordenador controlable.
- Respuesta visual a cada pulsación: enviada, ejecutada o error.
- Páginas adicionales y edición de botones mediante JSON.
- Acciones iniciales: abrir aplicaciones, ejecutar scripts preautorizados, atajos de teclado y controles
  multimedia, sujetos a capacidades del sistema.
- Mismo perfil lógico en Windows y Linux; excepciones explícitas para funciones no disponibles.

## 5. Tareas para el agente desarrollador

### Fase A — Preparación de la tablet

- [x] Identificar dispositivo SM-T110 y Android 4.2.2.
- [x] Activar opciones de desarrollador y depuración USB.
- [ ] Instalar o verificar Android SDK Platform-Tools en el ordenador.
- [ ] Ejecutar `adb devices`, comprobar drivers, autorización y conexión a través del dock.
- [ ] Inventariar aplicaciones y paquetes instalados; guardar el inventario.
- [ ] Clasificar componentes esenciales y aplicaciones prescindibles.
- [ ] Preparar copia de seguridad y procedimiento de reversión.
- [ ] Desactivar solo aplicaciones prescindibles de forma reversible, con aprobación previa.
- [ ] Reducir animaciones, sincronización y procesos innecesarios; validar Wi-Fi, pantalla y estabilidad.

> **Nota de estado:** el usuario ha aplazado ADB; las casillas de ADB e inventario no se ejecutan
> hasta que lo autorice (ver `docs/bitacora.md`, sesión 2026-12-19).

### Fase B — Prueba de viabilidad USB (prioridad máxima antes del desarrollo completo)

- [x] Comprobar que el dock transmite datos USB y que el equipo detecta la tablet. *(2026-12-19: la
  tablet cuelga de `1-1.3.3`, detrás del dock Dell, `04e8:6860`, y su almacenamiento se lee por MTP.)*
- [ ] Probar comunicación ADB en Windows y Linux.
- [ ] Diseñar y probar una comunicación bidireccional mínima compatible con Android 4.2.2 (p. ej.,
  `adb forward` más servicio en Android).
- [ ] Comprobar cambio físico de ordenador, reconexión y carga automática de perfil.
- [ ] Medir latencia, estabilidad y comportamiento tras suspensión/reinicio.
- [ ] Documentar decisión USB frente a Wi-Fi y sus limitaciones.

### Fase C — Prototipo mínimo

- [ ] Construir interfaz compatible con Android 4.2.2: cuadrícula 4 × 3 y estado de conexión.
- [ ] Crear agente Python 3 para Windows y Linux con arranque automático configurable.
- [ ] Implementar un botón de prueba seguro con confirmación visual.
- [ ] Definir esquema JSON de botones, páginas y acciones lógicas.
- [ ] Implementar adaptadores de acciones para Windows, Linux X11 y, donde sea viable, Wayland.
- [ ] Garantizar que no se ejecutan comandos arbitrarios enviados desde la tablet.

### Fase D — Producto funcional

- [ ] Añadir aplicaciones, atajos, scripts autorizados y multimedia.
- [ ] Añadir perfiles compartidos y pequeñas diferencias por sistema/equipo.
- [ ] Añadir páginas, iconos, estado y mensajes de error.
- [ ] Configurar autenticación y limitar el acceso al canal autorizado.
- [ ] Probar instalación, reconexión y uso prolongado en ambos sistemas.
- [ ] Preparar instrucciones de instalación, mantenimiento y recuperación.

## 6. Criterios de aceptación iniciales

1. La tablet muestra **12 botones legibles y utilizables** en horizontal.
2. El mismo botón lógico produce el resultado equivalente en Windows y Linux, cuando ambos lo permiten.
3. Al cambiar de ordenador conectado al dock, el panel recupera la conexión sin reconfigurar manualmente
   cada botón.
4. Si no hay ordenador disponible, el panel lo indica y no simula que las acciones se ejecutaron.
5. La tablet funciona sin root y sin eliminación irreversible de componentes del sistema.
6. El agente solo ejecuta acciones explícitamente autorizadas.

## 7. Restricciones y cuestiones abiertas

- **ADB queda aplazado** por decisión del usuario; no ejecutar todavía comandos sobre la tablet.
- Verificar si el cable, el dock y los ordenadores admiten el canal de datos previsto.
- Verificar compatibilidad real del navegador/WebView de Android 4.2.2.
- Aclarar cómo identificar inequívocamente el ordenador conectado si se adopta Wi-Fi.
- Probar diferencias de automatización entre Linux Wayland y X11.
- No efectuar operaciones destructivas, root, flasheo ni borrado de paquetes críticos sin autorización
  expresa.

## 8. Entregables

- Código fuente de la interfaz y del agente multiplataforma.
- Configuración JSON de páginas y botones.
- Informe de viabilidad y decisión de transporte USB/Wi-Fi.
- Procedimiento de limpieza reversible con ADB.
- Guías de instalación para Windows y Linux.
- Resultados de pruebas en la SM-T110 y en los equipos conectados al dock.
