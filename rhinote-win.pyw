#!/usr/bin/env pythonw

"""
Rhinote Windows (no console) wrapper.
Inicia el Notch flotante superior interactivo con accesos directos a crear y ver notas.
"""

import tkinter as tk
import rhinote
from notch import RhinoteNotch


def main():
    root = tk.Tk()
    root.withdraw()  # Ocultamos la ventana root básica

    history_instance = [None]  # Contenedor para mantener una sola instancia del historial

    def open_new_note():
        rhinote.Rhinote()

    def open_history():
        import history_window
        if history_instance[0] is not None and history_instance[0].winfo_exists():
            history_instance[0].lift()
            history_instance[0].refresh_notes()
        else:
            history_instance[0] = history_window.HistoryWindow(root)

    # El notch usa una Toplevel dedicada
    notch_win = tk.Toplevel(root)
    notch = RhinoteNotch(
        on_new_note=open_new_note,
        on_view_notes=open_history,
        root=notch_win
    )

    # Abrimos una nota inicial para conveniencia inmediata
    rhinote.Rhinote()

    root.mainloop()


if __name__ == '__main__':
    main()

