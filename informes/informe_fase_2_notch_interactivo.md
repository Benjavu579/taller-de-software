# Informe Técnico - Fase 2: Interfaz Flotante Superior tipo "Notch" de iPhone

**Proyecto:** Rhinote  
**Fase:** 2 - Interfaz de Acceso Rápido Flotante (Dynamic Notch)  
**Fecha:** 2026-11-26  
**Autor:** Arquitecto de Software Senior  

---

## 1. Resumen Ejecutivo de la Fase

En esta fase se diseñó e implementó un componente visual innovador para la aplicación: un **Notch superior flotante** inspirado en la *Dynamic Island* de los teléfonos móviles modernos. 

El objetivo principal era evitar que la aplicación sature la pantalla del usuario o requiera buscar iconos en la barra de tareas. En su lugar, el Notch se ancla silenciosamente en el centro del borde superior del monitor en un estado ultracompacto (una pequeña "pastilla" oscura con el indicador `● Rhinote`). Al pasar el cursor del mouse por encima (*hover*), el Notch se expande suavemente hacia abajo, desplegando dos acciones inmediatas:
1. **➕ Nueva Nota:** Crea al instante una nueva nota adhesiva lista para escribir.
2. **📋 Ver Notas:** Acceso directo al historial y catálogo de notas creadas y guardadas.

Al retirar el cursor, el Notch regresa de forma automática a su estado compacto para no interferir con otras ventanas o navegadores.

---

## 2. Archivos Creados y Modificados

### A. Archivos Creados

#### 1. `notch.py` (Nuevo)
* **Propósito:** Módulo autónomo que define la clase `RhinoteNotch`.
* **Aspectos técnicos clave:**
  - **Ventana sin bordes:** Usa `root.overrideredirect(True)` para eliminar bordes, barras de título y botones estándar de Windows.
  - **Siempre visible (*Always-on-Top*):** Configurado con `root.wm_attributes("-topmost", True)` para permanecer accesible sobre cualquier otra ventana maximizada (navegadores, IDEs, editores).
  - **Centrado automático:** Calcula las coordenadas en base a la resolución horizontal de la pantalla principal (`root.winfo_screenwidth()`) y se ubica exactamente en `y = 0`.
  - **Dimensiones:**
    - *Estado colapsado:* Ancho de 160 px por 26 px de alto. Muestra únicamente una elegante cápsula minimalista.
    - *Estado expandido:* Ancho de 320 px por 75 px de alto. Revela los botones interactivos con bordes suaves y estilos hover diferenciados.
  - **Manejo de Hover inteligente con verificación de puntero:**
    - Se enlazaron recursivamente los eventos `<Enter>` y `<Leave>` en el contenedor y sus hijos.
    - Para evitar parpadeos cuando el cursor pasa rápidamente de un botón al fondo, se implementó `_check_collapse()` con `after(80)` que comprueba las coordenadas globales absolutas `winfo_pointerxy()`. Solo si el puntero se encuentra realmente fuera del rectángulo del widget, se contrae.

---

### B. Archivos Modificados

#### 1. `rhinote-win.pyw`
* **Motivo del cambio:** Transformar el punto de entrada principal sin consola de Windows para que lance el entorno completo con el Notch persistente.
* **Detalle de las modificaciones:**
  - Se ocultó la ventana raíz con `root.withdraw()` para que el Notch gestione el ciclo de vida sin ventanas fantasmas.
  - Se conectaron las funciones callbacks del Notch:
    - `on_new_note`: Invoca una nueva nota adhesiva `rhinote.Rhinote()`.
    - `on_view_notes`: Diseñado para abrir el panel de historial (Fase 3), con fallback a abrir la última nota activa guardada.
  - Se inicia una nota inicial al abrir la aplicación para que el usuario pueda empezar a escribir de inmediato.

---

## 3. Pruebas y Verificación

1. **Pruebas de Geometría y Expansión:** Se validó que el Notch cambie correctamente de geometría entre su estado colapsado (`160x26`) y expandido (`320x75`) sin distorsión de coordenadas.
2. **Prueba de Callbacks:** Las acciones al hacer clic en los botones activan las señales correspondientes de forma limpia y contraen el Notch.
3. **Compatibilidad:** Mantiene ejecución en modo sin consola (`pythonw`) en Windows.

---

## 4. Estado del Proyecto y Preparación para la Fase 3

Con la persistencia SQLite (Fase 1) y el Notch interactivo superior (Fase 2) operativos:
- El siguiente paso natural es la **Fase 3: Panel de Historial de Notas ("Ver Notas Creadas")**, que permitirá ver la lista completa de notas activas y archivadas, buscar por contenido y reabrirlas en pantalla con un solo clic.
