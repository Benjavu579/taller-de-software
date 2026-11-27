# Informe Técnico - Fase 1: Implementación de Persistencia Centralizada y Auto-guardado SQLite

**Proyecto:** Rhinote  
**Fase:** 1 - Persistencia y Prevención de Pérdida de Notas  
**Fecha:** 2026-11-26  
**Autor:** Arquitecto de Software Senior  

---

## 1. Resumen Ejecutivo de la Fase

En esta fase se solucionó una de las principales deudas técnicas de Rhinote: la **ausencia de persistencia centralizada** y el riesgo constante de **pérdida de notas** al cerrar una ventana sin guardarla previamente como archivo `.txt` manual.

Siguiendo el modelo probado de aplicaciones modernas como *Windows Sticky Notes*, se dotó a Rhinote de un motor de persistencia local en SQLite transparente para el usuario. Ahora, cualquier texto escrito se guarda de manera automática e incremental en segundo plano, permitiendo recuperar notas cerradas, asociar colores y estados (`active`, `archived`, `deleted`).

Al mismo tiempo, **se mantuvo al 100% la compatibilidad con el guardado y apertura de archivos `.txt` / `.rhi` tradicionales**.

---

## 2. Archivos Creados y Modificados

### A. Archivos Creados

#### 1. `storage.py` (Nuevo)
* **Propósito:** Módulo desacoplado de la interfaz gráfica encargado de interactuar con la base de datos local SQLite.
* **Ubicación de los datos:**
  - En Windows: `%APPDATA%\Rhinote\rhinote.sqlite3`
  - En Linux/macOS: `~/.rhinote/rhinote.sqlite3`
* **Estructura de la tabla `notes`:**
  - `id`: Entero auto-incremental (clave primaria).
  - `title`: Título generado automáticamente a partir de la primera línea de la nota (o personalizado).
  - `content`: Texto completo de la nota.
  - `color`: Código de color pastel hexadecimal asignado a la nota.
  - `status`: Estado del registro (`active`, `archived`, `deleted`).
  - `created_at`: Fecha y hora de creación ISO 8601.
  - `updated_at`: Fecha y hora de última modificación ISO 8601.
* **Operaciones provistas:**
  - `create_note(content, color, title)`: Inserta un nuevo registro.
  - `update_note(note_id, content, title, color)`: Actualiza contenido y timestamp.
  - `get_note(note_id)`: Devuelve un `NoteRecord` estructurado.
  - `list_notes(status, search_query)`: Obtiene notas activas/archivadas ordenadas por fecha reciente de edición, con soporte para búsqueda.
  - `set_status(note_id, status)`: Permite archivar o enviar a papelera sin borrar físicamente.
  - `delete_permanently(note_id)`: Eliminación física en caso de que el usuario lo solicite explícitamente.

---

### B. Archivos Modificados

#### 1. `rhinote.py`
* **Motivo del cambio:** Integrar el widget de texto y el contenedor de ventana con el ciclo de vida de la base de datos sin romper los atajos ni la UI existente.
* **Detalle de las modificaciones realizadas:**
  1. **Inicialización del almacenamiento:** Se importó `NoteStorage` y se instanció un singleton global `STORAGE = NoteStorage()`.
  2. **Identificador de nota (`note_id`):**
     - `TextWidgetContainer` y sus subclases (`RhinoteApp`, `Rhinote`) ahora aceptan un parámetro opcional `note_id`.
     - Si se pasa un `note_id`, la ventana consulta la base de datos, precarga el contenido y restaura el color original con el que fue guardada.
  3. **Auto-guardado con Debounce:**
     - En `TextWidget`, el evento `<KeyRelease>` ahora delega en `on_key_release()`, el cual refresca el título y agenda un guardado con retraso de 1 segundo (`self.after(1000, self.persist_to_storage)`).
     - Si el usuario continúa escribiendo antes de ese segundo, el timer se reinicia, evitando saturar la base de datos con escrituras en cada pulsación de tecla.
  4. **Cierre seguro (`save_before_close`):**
     - Cuando el usuario cierra la ventana (con la cruz `WM_DELETE_WINDOW` o con `Ctrl-W`), se ejecuta inmediatamente `self.text_widget.persist_to_storage()`.
     - Esto asegura que **ningún dato se pierda**, incluso si el usuario cierra la nota abruptamente sin haberla exportado como `.txt`.
     - Si el usuario tenía un archivo de disco externo abierto (`.txt`) y con modificaciones pendientes, el sistema sigue consultando amablemente si desea guardar en disco dicho archivo externo.

---

## 3. Pruebas y Verificación

Se ejecutaron pruebas automatizadas sobre la capa de persistencia:
1. **Creación de notas:** Verificado (`create_note` asigna ID incremental).
2. **Actualización:** Verificado (`update_note` persiste contenido y actualiza `updated_at`).
3. **Listado y filtrado:** Verificado (`list_notes` recupera notas activas ordenadas por última edición).
4. **Sintaxis e importación:** `rhinote.py` y `storage.py` importan sin errores y mantienen retrocompatibilidad.

---

## 4. Estado del Proyecto y Preparación para la Fase 2

Con el almacenamiento SQLite y el sistema de notas con ID resuelto, la base de datos está completamente lista para alimentar:
1. El **Notch flotante superior** (Fase 2).
2. El **Panel de Historial de Notas** (Fase 3), donde se podrán listar, reabrir y archivar las notas guardadas.
