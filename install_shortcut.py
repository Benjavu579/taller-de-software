"""
Script de instalación de acceso directo para Rhinote en Windows.
Crea un archivo de acceso directo (.lnk) en el Escritorio del usuario
que apunta directamente a rhinote-win.pyw utilizando pythonw.exe (sin consola),
asociándole el ícono oficial de Rhinote (rhinote_48x48.ico).
"""

import os
import sys
from pathlib import Path


def create_desktop_shortcut():
    current_dir = Path(__file__).parent.resolve()
    target_script = current_dir / "rhinote-win.pyw"
    icon_path = current_dir / "icons" / "rhinote_48x48.ico"

    # Encontrar la ruta de pythonw.exe correspondiente al entorno actual
    python_dir = Path(sys.executable).parent
    pythonw_path = python_dir / "pythonw.exe"
    if not pythonw_path.exists():
        pythonw_path = python_dir / "Scripts" / "pythonw.exe"
    if not pythonw_path.exists():
        pythonw_path = Path(sys.executable)  # Fallback a python.exe si no se halla pythonw

    # Ruta del escritorio del usuario
    desktop_dir = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"
    if not desktop_dir.exists():
        # En caso de entornos en español o redirigidos por OneDrive
        onedrive_desktop = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "OneDrive" / "Escritorio"
        if onedrive_desktop.exists():
            desktop_dir = onedrive_desktop
        else:
            onedrive_desktop_en = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "OneDrive" / "Desktop"
            if onedrive_desktop_en.exists():
                desktop_dir = onedrive_desktop_en

    shortcut_file = desktop_dir / "Rhinote.lnk"

    # Utilizar PowerShell nativo de Windows (WScript.Shell) para crear el archivo .lnk
    ps_command = f"""
    $WshShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut('{str(shortcut_file)}')
    $Shortcut.TargetPath = '{str(pythonw_path)}'
    $Shortcut.Arguments = '"{str(target_script)}"'
    $Shortcut.WorkingDirectory = '{str(current_dir)}'
    $Shortcut.IconLocation = '{str(icon_path)}, 0'
    $Shortcut.Description = 'Rhinote - Sticky Notes con Dynamic Notch'
    $Shortcut.Save()
    """

    import subprocess
    result = subprocess.run(["powershell", "-NoProfile", "-Command", ps_command], capture_output=True, text=True)

    if result.returncode == 0 and shortcut_file.exists():
        print(f" Acceso directo creado exitosamente en:\n  {shortcut_file}")
        return True
    else:
        print(" Error al crear el acceso directo:")
        print(result.stderr)
        return False


if __name__ == "__main__":
    create_desktop_shortcut()
