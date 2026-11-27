# Informe Técnico - Fase 3: Panel Gestor e Historial de "Notas Creadas"

**Proyecto:** Rhinote  
**Fase:** 3 - Gestión de Historial, Búsqueda, Restauración y Archivado  
**Fecha:** 2026-11-26  
**Autor:** Arquitecto de Software Senior  

---

## 1. Resumen Ejecutivo de la Fase

En esta fase se implementó el **Panel Gestor de Notas Creadas**, respondiendo directamente a la necesidad de no perder nunca una nota y de poder consultar, filtrar y recuperar cualquier apunte que haya sido creado anteriormente.

Inspirado en la interfaz de gestión de *Windows Sticky Notes*, este componente se conecta directamente con el motor SQLite implementado en la Fase 1 y se invoca con un solo clic desde el **Notch superior** (botón `📋 Ver Notas`) o desde dentro de la misma aplicación.

El panel permite:
1. **Ver todas las notas activas y archivadas** presentadas como tarjetas con el mismo color pastel en que fueron creadas.
2. **Búsqueda instantánea en tiempo real** por título o por cualquier fragmento del contenido.
3. **Reabrir cualquier nota** para continuar editándola, evitando duplicar ventanas si ya se encuentra abierta.
4. **Archivar / Desarchivar** notas para despejar el espacio de trabajo sin eliminarlas.
5. **Eliminar de forma definitiva** previa confirmación con el usuario.

---

## 2. Archivos Creados y Modificados

### A. Archivos Creados

#### 1. `history_window.py` (Nuevo)
* **Propósito:** Módulo visual que define la clase `HistoryWindow(tk.Toplevel)`.
* **Características principales:**
  - **Encabezado con botón de creación directa:** Incluye título visual claro y botón `➕ Nueva` para abrir una nueva nota directamente.
  - **Buscador interactivo con `StringVar.trace_add`:** Cada carácter ingresado en la barra de búsqueda filtra dinámicamente el catálogo de notas sin necesidad de pulsar Enter.
  - **Alternador de pestañas (Activas / Archivadas):** Permite cambiar con un clic entre notas en uso y notas enviadas a archivo.
  - **Diseño estilo Sticky Notes (Tarjetas):**
    - Cada nota se dibuja como una tarjeta con su color pastel original (`#f9a9f9`, `#a9f9f9`, etc.).
    - Muestra título inteligente, fecha de última modificación y vista previa resumida del texto.
    - Acciones individuales por tarjeta:
      - `📂 Abrir`: Reabre la nota flotante. Si ya estaba abierta, la enfoca y la trae al frente (`lift()`).
      - `📦 Archivar` / `↩️ Desarchivar`: Cambia el estado en la base de datos sin borrar datos.
      - `🗑️ Borrar`: Diálogo modal de confirmación antes de borrar físicamente.
    - Soporta doble clic sobre la tarjeta para apertura rápida.
  - **Scroll Suave con Canvas y Scrollbar:** Diseñado para manejar decenas o cientos de notas fluidamente con soporte para la rueda del ratón (`<MouseWheel>`).

---

### B. Archivos Modificados

#### 1. `rhinote-win.pyw`
* **Motivo del cambio:** Conectar el callback `on_view_notes` del Notch a la ventana real de historial.
* **Detalle de las modificaciones:**
  - Se configuró un gestor de instancia única `history_instance` para evitar abrir múltiples ventanas de historial simultáneas al hacer clic en el Notch.
  - Al presionar `📋 Ver Notas` en el Notch, si la ventana ya existe, se refresca con los últimos datos y se trae al frente (`lift()`); si no existe, se instancia de inmediato.

---

## 3. Pruebas y Verificación

1. **Pruebas de filtrado y búsqueda:** Se comprobó que el método `search_text.set(...)` filtre adecuadamente el listado y que `refresh_notes()` actualice la vista sin errores.
2. **Pruebas de alternancia de filtros:** Se validó que el cambio entre estados `'active'` y `'archived'` funcione fluidamente.
3. **Control de duplicidad de ventanas:** Al hacer clic en abrir una nota que ya tiene una ventana visible, el sistema no abre una copia, sino que hace foco en la nota existente.

---

## 4. Estado del Proyecto y Preparación para la Fase 4

El sistema ahora cuenta con:
- Persistencia local automática (Fase 1).
- Acceso flotante Notch superior interactivo (Fase 2).
- Gestor e Historial de notas con búsqueda y archivo (Fase 3).

El siguiente y último paso planificado es la **Fase 4: Creación del Acceso Directo ejecutable en el Escritorio con ícono oficial**, para que puedas abrir todo el sistema con un solo clic sin necesidad de abrir editores de código ni consolas.
