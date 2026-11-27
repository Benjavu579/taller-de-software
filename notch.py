"""
Módulo Notch para Rhinote.
Ventana flotante superior inspirada en el 'Dynamic Island / Notch' de iPhone.
Permanece fija y discreta en el borde superior central de la pantalla y se
expande suavemente al pasar el mouse por encima (hover), revelando accesos rápidos:
- '➕ Nueva Nota': Abre una ventana flotante de nota.
- '📋 Ver Notas': Abre el historial/gestor de notas creadas.
"""

from __future__ import annotations

import tkinter as tk
from typing import Callable, Optional


class RhinoteNotch:
    """Widget flotante tipo Notch superior sin bordes del sistema operativo."""

    COLOR_BG = "#1e1e24"          # Fondo oscuro elegante estilo notch
    COLOR_PILL = "#2b2b36"        # Color de la pastilla/botones
    COLOR_PILL_HOVER = "#3f3f50"  # Hover de los botones
    COLOR_TEXT = "#f0f0f5"        # Texto blanco suave
    COLOR_ACCENT = "#f9a9f9"      # Acento característico de Rhinote

    # Dimensiones (Píxeles)
    COLLAPSED_W = 160
    COLLAPSED_H = 26
    EXPANDED_W = 320
    EXPANDED_H = 75

    def __init__(
        self,
        on_new_note: Optional[Callable[[], None]] = None,
        on_view_notes: Optional[Callable[[], None]] = None,
        root: Optional[tk.Tk] = None,
    ) -> None:
        self.on_new_note = on_new_note
        self.on_view_notes = on_view_notes

        # Si no se suministra un root existente, creamos la ventana principal
        self.root = root or tk.Tk()
        self.is_expanded = False
        self._animating = False

        self._init_window()
        self._build_ui()
        self._bind_events()

    def _init_window(self) -> None:
        """Configura la ventana como un overlay superior sin marcos."""
        self.root.overrideredirect(True)       # Quita la barra de título de Windows
        self.root.wm_attributes("-topmost", True)  # Siempre al frente
        self.root.config(bg=self.COLOR_BG)

        # Calculamos la posición centrada horizontalmente pegada al tope superior
        screen_w = self.root.winfo_screenwidth()
        self.x_pos = (screen_w - self.EXPANDED_W) // 2
        self.y_pos = 0

        # Inicia en estado colapsado
        x_init = (screen_w - self.COLLAPSED_W) // 2
        self.root.geometry(f"{self.COLLAPSED_W}x{self.COLLAPSED_H}+{x_init}+{self.y_pos}")

    def _build_ui(self) -> None:
        """Construye los elementos visuales del Notch."""
        self.container = tk.Frame(self.root, bg=self.COLOR_BG, cursor="hand2")
        self.container.pack(fill="both", expand=True)

        # 1. Cabecera colapsada (indicador discreto)
        self.header_frame = tk.Frame(self.container, bg=self.COLOR_BG, cursor="hand2")
        self.header_frame.pack(fill="x", pady=2)

        self.pill_indicator = tk.Label(
            self.header_frame,
            text="● Rhinote",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLOR_BG,
            fg=self.COLOR_ACCENT,
            cursor="hand2"
        )
        self.pill_indicator.pack(anchor="center")

        # 2. Contenedor de acciones expandidas (oculto en estado colapsado)
        self.actions_frame = tk.Frame(self.container, bg=self.COLOR_BG)

        self.btn_new = tk.Label(
            self.actions_frame,
            text="➕ Nueva Nota",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLOR_PILL,
            fg=self.COLOR_TEXT,
            padx=12,
            pady=6,
            relief="flat",
            cursor="hand2"
        )
        self.btn_new.pack(side="left", padx=10, expand=True, fill="x")

        self.btn_view = tk.Label(
            self.actions_frame,
            text="📋 Ver Notas",
            font=("Segoe UI", 9, "bold"),
            bg=self.COLOR_PILL,
            fg=self.COLOR_TEXT,
            padx=12,
            pady=6,
            relief="flat",
            cursor="hand2"
        )
        self.btn_view.pack(side="right", padx=10, expand=True, fill="x")

    def _bind_events(self) -> None:
        """Asocia la detección de hover sobre el notch y sus hijos."""
        self._bind_hover_recursive(self.root)

        # Clics en botones
        self.btn_new.bind("<Button-1>", lambda e: self._handle_new_note())
        self.btn_new.bind("<Enter>", lambda e: self.btn_new.config(bg=self.COLOR_PILL_HOVER))
        self.btn_new.bind("<Leave>", lambda e: self.btn_new.config(bg=self.COLOR_PILL))

        self.btn_view.bind("<Button-1>", lambda e: self._handle_view_notes())
        self.btn_view.bind("<Enter>", lambda e: self.btn_view.config(bg=self.COLOR_PILL_HOVER))
        self.btn_view.bind("<Leave>", lambda e: self.btn_view.config(bg=self.COLOR_PILL))

    def _bind_hover_recursive(self, widget: tk.Widget) -> None:
        """Propaga el detector de mouse sobre cada widget hijo."""
        widget.bind("<Enter>", self._on_mouse_enter, add="+")
        widget.bind("<Leave>", self._on_mouse_leave, add="+")
        for child in widget.winfo_children():
            self._bind_hover_recursive(child)

    def _on_mouse_enter(self, _event=None) -> None:
        """El mouse entra en el área del Notch -> se expande."""
        if not self.is_expanded:
            self.expand()

    def _on_mouse_leave(self, _event=None) -> None:
        """El mouse sale del área del Notch -> verificamos si realmente salió."""
        self.root.after(80, self._check_collapse)

    def _check_collapse(self) -> None:
        """Verifica coordenadas globales del puntero antes de colapsar."""
        x, y = self.root.winfo_pointerxy()
        win_x = self.root.winfo_rootx()
        win_y = self.root.winfo_rooty()
        win_w = self.root.winfo_width()
        win_h = self.root.winfo_height()

        # Si el cursor ya no está dentro de la ventana, colapsamos
        if not (win_x <= x <= win_x + win_w and win_y <= y <= win_y + win_h):
            self.collapse()

    def expand(self) -> None:
        """Expande el Notch mostrando las opciones."""
        self.is_expanded = True
        screen_w = self.root.winfo_screenwidth()
        x_exp = (screen_w - self.EXPANDED_W) // 2
        self.root.geometry(f"{self.EXPANDED_W}x{self.EXPANDED_H}+{x_exp}+{self.y_pos}")
        self.actions_frame.pack(fill="x", expand=True, pady=4)
        self.pill_indicator.config(text="✨ Rhinote Quick Actions")

    def collapse(self) -> None:
        """Contrae el Notch a su forma minimalista."""
        self.is_expanded = False
        self.actions_frame.pack_forget()
        self.pill_indicator.config(text="● Rhinote")
        screen_w = self.root.winfo_screenwidth()
        x_col = (screen_w - self.COLLAPSED_W) // 2
        self.root.geometry(f"{self.COLLAPSED_W}x{self.COLLAPSED_H}+{x_col}+{self.y_pos}")

    def _handle_new_note(self) -> None:
        """Acción de crear nueva nota."""
        self.collapse()
        if self.on_new_note:
            self.on_new_note()

    def _handle_view_notes(self) -> None:
        """Acción de ver notas creadas."""
        self.collapse()
        if self.on_view_notes:
            self.on_view_notes()

    def mainloop(self) -> None:
        """Inicia el ciclo de eventos si el notch es el root principal."""
        self.root.mainloop()


if __name__ == "__main__":
    # Test individual del Notch
    notch = RhinoteNotch(
        on_new_note=lambda: print("Nueva nota clickeada"),
        on_view_notes=lambda: print("Ver notas clickeada")
    )
    notch.mainloop()
