"""
Módulo del Historial y Panel Gestor de Notas para Rhinote.
Permite consultar todas las notas guardadas (activas y archivadas),
realizar búsquedas en tiempo real, abrir cualquier nota para seguir editándola,
archivar notas o eliminarlas de forma definitiva.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

import rhinote
from storage import NoteRecord, NoteStorage


class HistoryWindow(tk.Toplevel):
    """Ventana del Gestor e Historial de Notas de Rhinote."""

    COLOR_BG = "#f5f5f7"
    COLOR_CARD = "#ffffff"
    COLOR_HEADER = "#1e1e24"
    COLOR_TEXT = "#222222"
    COLOR_MUTED = "#666666"

    def __init__(self, master: Optional[tk.Widget] = None) -> None:
        super().__init__(master)
        self.title("Rhinote - Historial de Notas Creadas")
        self.geometry("520x600")
        self.minsize(450, 400)
        self.config(bg=self.COLOR_BG)

        self.storage: NoteStorage = rhinote.STORAGE
        self.current_filter = "active"  # 'active' o 'archived'
        self.search_text = tk.StringVar()
        self.search_text.trace_add("write", lambda *args: self.refresh_notes())

        self._build_ui()
        self.refresh_notes()

    def _build_ui(self) -> None:
        """Construye la interfaz gráfica del panel de historial."""
        # 1. Encabezado superior
        header = tk.Frame(self, bg=self.COLOR_HEADER, pady=12, padx=16)
        header.pack(fill="x")

        title_lbl = tk.Label(
            header,
            text="📋 Notas Creadas",
            font=("Segoe UI", 14, "bold"),
            bg=self.COLOR_HEADER,
            fg="#ffffff"
        )
        title_lbl.pack(side="left")

        # Botón para crear nueva nota directamente desde aquí
        btn_new = tk.Button(
            header,
            text="➕ Nueva",
            font=("Segoe UI", 9, "bold"),
            bg="#f9a9f9",
            fg="#1e1e24",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self._handle_create_note
        )
        btn_new.pack(side="right")

        # 2. Barra de búsqueda y selector de pestañas (Activas / Archivadas)
        toolbar = tk.Frame(self, bg=self.COLOR_BG, padx=16, pady=10)
        toolbar.pack(fill="x")

        # Entrada de búsqueda
        search_frame = tk.Frame(toolbar, bg="#ffffff", highlightthickness=1, highlightbackground="#cccccc")
        search_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

        search_icon = tk.Label(search_frame, text="🔍", bg="#ffffff", fg=self.COLOR_MUTED)
        search_icon.pack(side="left", padx=5)

        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_text,
            font=("Segoe UI", 10),
            relief="flat",
            bg="#ffffff"
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=4)

        # Botón alternador de filtro (Activas / Archivadas)
        self.btn_filter = tk.Button(
            toolbar,
            text="Ver Archivadas",
            font=("Segoe UI", 9),
            bg="#e0e0e0",
            relief="flat",
            padx=8,
            pady=4,
            cursor="hand2",
            command=self._toggle_filter
        )
        self.btn_filter.pack(side="right")

        # 3. Área de lista de notas con scroll
        container_scroll = tk.Frame(self, bg=self.COLOR_BG)
        container_scroll.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.canvas = tk.Canvas(container_scroll, bg=self.COLOR_BG, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(container_scroll, orient="vertical", command=self.canvas.yview)
        self.notes_frame = tk.Frame(self.canvas, bg=self.COLOR_BG)

        self.notes_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.notes_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfig(self.canvas_window, width=event.width)
        )

        # Scroll con la rueda del ratón
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        if self.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _toggle_filter(self) -> None:
        """Alterna entre mostrar notas activas o notas archivadas."""
        if self.current_filter == "active":
            self.current_filter = "archived"
            self.btn_filter.config(text="Ver Activas", bg="#d0d0e0")
        else:
            self.current_filter = "active"
            self.btn_filter.config(text="Ver Archivadas", bg="#e0e0e0")
        self.refresh_notes()

    def refresh_notes(self) -> None:
        """Limpia y repuebla la lista de notas según los filtros."""
        # Limpiar widgets actuales
        for widget in self.notes_frame.winfo_children():
            widget.destroy()

        query = self.search_text.get().strip()
        notes = self.storage.list_notes(status=self.current_filter, search_query=query)

        if not notes:
            empty_lbl = tk.Label(
                self.notes_frame,
                text="No hay notas en esta sección." if not query else "No se encontraron coincidencias.",
                font=("Segoe UI", 10, "italic"),
                bg=self.COLOR_BG,
                fg=self.COLOR_MUTED,
                pady=40
            )
            empty_lbl.pack(fill="x")
            return

        for record in notes:
            self._render_note_card(record)

    def _render_note_card(self, record: NoteRecord) -> None:
        """Dibuja una tarjeta con estilo sticky note para cada nota."""
        card = tk.Frame(
            self.notes_frame,
            bg=record.color or "#ffffff",
            highlightthickness=1,
            highlightbackground="#d8d8d8",
            padx=12,
            pady=10,
            cursor="hand2"
        )
        card.pack(fill="x", pady=6)

        # Título y fecha
        top_row = tk.Frame(card, bg=record.color)
        top_row.pack(fill="x")

        lbl_title = tk.Label(
            top_row,
            text=record.title or "Sin Título",
            font=("Segoe UI", 11, "bold"),
            bg=record.color,
            fg=self.COLOR_TEXT,
            anchor="w"
        )
        lbl_title.pack(side="left", fill="x", expand=True)

        date_str = record.updated_at[:10] if record.updated_at else ""
        lbl_date = tk.Label(
            top_row,
            text=date_str,
            font=("Segoe UI", 8),
            bg=record.color,
            fg=self.COLOR_MUTED
        )
        lbl_date.pack(side="right")

        # Vista previa del contenido (2 líneas max)
        preview_text = record.content.strip()
        if len(preview_text) > 120:
            preview_text = preview_text[:120] + "..."

        lbl_content = tk.Label(
            card,
            text=preview_text or "(Nota vacía)",
            font=("Segoe UI", 9),
            bg=record.color,
            fg=self.COLOR_TEXT,
            anchor="w",
            justify="left"
        )
        lbl_content.pack(fill="x", pady=(4, 8))

        # Botones de acción en la tarjeta
        action_row = tk.Frame(card, bg=record.color)
        action_row.pack(fill="x")

        # Botón Abrir
        btn_open = tk.Button(
            action_row,
            text="📂 Abrir",
            font=("Segoe UI", 8, "bold"),
            bg="#ffffff",
            relief="groove",
            cursor="hand2",
            command=lambda r=record: self._open_note(r.id)
        )
        btn_open.pack(side="left", padx=(0, 6))

        # Botón Archivar / Restaurar
        is_archived = (record.status == "archived")
        btn_archive = tk.Button(
            action_row,
            text="↩️ Desarchivar" if is_archived else "📦 Archivar",
            font=("Segoe UI", 8),
            bg="#ffffff",
            relief="groove",
            cursor="hand2",
            command=lambda r=record, arch=is_archived: self._toggle_archive(r.id, arch)
        )
        btn_archive.pack(side="left", padx=(0, 6))

        # Botón Eliminar Permanente
        btn_delete = tk.Button(
            action_row,
            text="🗑️ Borrar",
            font=("Segoe UI", 8),
            bg="#ffe0e0",
            relief="groove",
            cursor="hand2",
            command=lambda r=record: self._delete_note(r.id)
        )
        btn_delete.pack(side="right")

        # Doble clic en cualquier parte de la tarjeta también abre la nota
        card.bind("<Double-Button-1>", lambda e, r=record: self._open_note(r.id))
        lbl_title.bind("<Double-Button-1>", lambda e, r=record: self._open_note(r.id))
        lbl_content.bind("<Double-Button-1>", lambda e, r=record: self._open_note(r.id))

    def _open_note(self, note_id: int) -> None:
        """Abre la nota en una ventana de edición de Rhinote."""
        # Comprobar si ya está abierta para no duplicarla
        for open_win in rhinote.NOTE_LIST:
            if getattr(open_win, "note_id", None) == note_id:
                open_win.toplevel.lift()
                open_win.text_widget.focus_set()
                return
        # Si no está abierta, se crea
        rhinote.Rhinote(note_id=note_id)

    def _toggle_archive(self, note_id: int, currently_archived: bool) -> None:
        """Cambia el estado entre activo y archivado."""
        new_status = "active" if currently_archived else "archived"
        self.storage.set_status(note_id, new_status)
        self.refresh_notes()

    def _delete_note(self, note_id: int) -> None:
        """Solicita confirmación antes de borrar definitivamente una nota."""
        if messagebox.askyesno(
            "Eliminar Nota",
            "¿Estás seguro de que deseas eliminar permanentemente esta nota?",
            parent=self
        ):
            self.storage.delete_permanently(note_id)
            self.refresh_notes()

    def _handle_create_note(self) -> None:
        """Crea una nueva nota y refresca la lista."""
        rhinote.Rhinote()
        self.after(500, self.refresh_notes)


if __name__ == "__main__":
    app_root = tk.Tk()
    app_root.withdraw()
    win = HistoryWindow(app_root)
    app_root.mainloop()
