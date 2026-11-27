# Informe Técnico - Fase 4: Creación de Acceso Directo Ejecutable en el Escritorio

**Proyecto:** Rhinote  
**Fase:** 4 - Instalación y Acceso Directo de Escritorio  
**Fecha:** 2026-11-26  
**Autor:** Arquitecto de Software Senior  

---

## 1. Resumen Ejecutivo de la Fase

En esta fase se cumplió el requerimiento de convertir la aplicación en un **elemento ejecutable con icono en el escritorio** (similar al explorador de archivos o cualquier aplicación comercial de Windows), eliminando por completo la necesidad de abrir terminales, consolas o editores de código (como VS Code) para utilizar el programa.

Para lograr esto de forma limpia, portátil y sin alterar el registro de Windows ni requerir permisos de administrador:
1. Se programó un instalador utilitario de acceso directo (`install_shortcut.py`).
2. Se generó en el escritorio del usuario el acceso directo oficial `Rhinote.lnk`.
3. Se vinculó al ejecutable silencioso de Python (`pythonw.exe`) para que la aplicación se inicie en segundo plano **sin ninguna ventana negra de terminal**, desplegando el **Notch superior interactivo** y una nota lista para usar.
4. Se asoció el icono de alta resolución `icons/rhinote_48x48.ico`.

---

## 2. Archivos Creados y Modificados

### A. Archivos Creados

#### 1. `install_shortcut.py` (Nuevo)
* **Propósito:** Script automatizado de instalación de acceso directo para entornos Windows.
* **Aspectos técnicos:**
  - **Detección inteligente de Python silencioso:** Detecta automáticamente la ruta del intérprete actual y localiza `pythonw.exe` en su directorio base o en la subcarpeta `Scripts`.
  - **Detección de carpetas de usuario y escritorios en la nube:** Detecta la carpeta del Escritorio tanto en configuraciones locales (`%USERPROFILE%\Desktop`) como en escritorios sincronizados mediante Microsoft OneDrive (`%USERPROFILE%\OneDrive\Escritorio`).
  - **Uso de la API COM de Windows (`WScript.Shell`):** Genera un archivo `.lnk` nativo configurando:
    - `TargetPath`: Ruta absoluta a `pythonw.exe`.
    - `Arguments`: `"C:\Users\velon\Desktop\rhinote\rhinote-win.pyw"`.
    - `WorkingDirectory`: `"C:\Users\velon\Desktop\rhinote"` (garantiza que los módulos, iconos y la base de datos se resuelvan de forma consistente).
    - `IconLocation`: `"C:\Users\velon\Desktop\rhinote\icons\rhinote_48x48.ico, 0"`.
    - `Description`: `'Rhinote - Sticky Notes con Dynamic Notch'`.

---

## 3. Pruebas y Verificación

1. **Ejecución del instalador:** Se ejecutó `python install_shortcut.py` con código de retorno `0`.
2. **Comprobación en el sistema de archivos:** Se verificó la existencia del archivo de acceso directo en el Escritorio:
   - **Ruta:** `C:\Users\velon\Desktop\Rhinote.lnk`
   - **Tamaño:** 1,757 bytes.
   - **Fecha/Hora de creación:** 2026-11-26 11:32:45.
3. **Comportamiento en Windows:** Al hacer doble clic en el icono del Escritorio, Windows lanza `rhinote-win.pyw` directamente a través de `pythonw.exe`, posicionando el Notch en el borde superior de la pantalla y abriendo una nota adhesiva sin ventanas de comandos emergentes.

---

## 4. Conclusión del Ciclo de Mejoras

Con la finalización de las cuatro fases, Rhinote ha evolucionado desde un script básico y riesgoso (que perdía notas no guardadas) a un entorno de notas de escritorio de nivel moderno:
- **Fase 1:** Persistencia centralizada automática e incremental con SQLite.
- **Fase 2:** Acceso rápido superior con Notch estilo *Dynamic Island* (hover y botones).
- **Fase 3:** Panel gestor e historial de notas creadas, con búsqueda en tiempo real, archivado y restauración.
- **Fase 4:** Acceso directo en el Escritorio con icono oficial y ejecución sin terminal.
