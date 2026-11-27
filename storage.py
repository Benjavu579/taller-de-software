"""
Módulo de almacenamiento y persistencia para Rhinote.
Gestiona el guardado automático de notas en una base de datos local SQLite,
permitiendo estados (activa, archivada), historial y respaldo transparente.
"""

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional


def get_default_db_path() -> Path:
    """Retorna la ruta predeterminada de la base de datos en AppData o en la carpeta local."""
    appdata = os.getenv('APPDATA')
    if appdata:
        base_dir = Path(appdata) / 'Rhinote'
    else:
        base_dir = Path.home() / '.rhinote'
    base_dir.mkdir(parents=True, exist_ok=True)
    return base_dir / 'rhinote.sqlite3'


@dataclass
class NoteRecord:
    id: int
    title: str
    content: str
    color: str
    status: str  # 'active', 'archived', 'deleted'
    created_at: str
    updated_at: str


class NoteStorage:
    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db_path = db_path or get_default_db_path()
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    color TEXT NOT NULL DEFAULT '#f9f9a9',
                    status TEXT NOT NULL DEFAULT 'active',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_notes_status ON notes(status)")
            conn.commit()

    @staticmethod
    def _now() -> str:
        return datetime.now().isoformat(timespec='seconds')

    def create_note(self, content: str = "", color: str = "#f9f9a9", title: str = "") -> int:
        now = self._now()
        effective_title = title.strip() or self._derive_title(content)
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO notes (title, content, color, status, created_at, updated_at)
                VALUES (?, ?, ?, 'active', ?, ?)
                """,
                (effective_title, content, color, now, now)
            )
            conn.commit()
            return cursor.lastrowid

    def update_note(self, note_id: int, content: str, title: Optional[str] = None, color: Optional[str] = None) -> None:
        now = self._now()
        effective_title = title.strip() if title and title.strip() else self._derive_title(content)
        with self._get_connection() as conn:
            if color:
                conn.execute(
                    """
                    UPDATE notes
                    SET content = ?, title = ?, color = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (content, effective_title, color, now, note_id)
                )
            else:
                conn.execute(
                    """
                    UPDATE notes
                    SET content = ?, title = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (content, effective_title, now, note_id)
                )
            conn.commit()

    def get_note(self, note_id: int) -> Optional[NoteRecord]:
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT id, title, content, color, status, created_at, updated_at FROM notes WHERE id = ?",
                (note_id,)
            ).fetchone()
            if row:
                return NoteRecord(
                    id=row['id'],
                    title=row['title'],
                    content=row['content'],
                    color=row['color'],
                    status=row['status'],
                    created_at=row['created_at'],
                    updated_at=row['updated_at']
                )
            return None

    def list_notes(self, status: Optional[str] = 'active', search_query: str = "") -> list[NoteRecord]:
        query = "SELECT id, title, content, color, status, created_at, updated_at FROM notes WHERE 1=1"
        params: list[str] = []
        if status:
            query += " AND status = ?"
            params.append(status)
        if search_query:
            query += " AND (title LIKE ? OR content LIKE ?)"
            params.append(f"%{search_query}%")
            params.append(f"%{search_query}%")
        query += " ORDER BY updated_at DESC"

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [
                NoteRecord(
                    id=r['id'],
                    title=r['title'],
                    content=r['content'],
                    color=r['color'],
                    status=r['status'],
                    created_at=r['created_at'],
                    updated_at=r['updated_at']
                )
                for r in rows
            ]

    def set_status(self, note_id: int, status: str) -> None:
        """Cambia el estado de una nota ('active', 'archived', 'deleted')."""
        now = self._now()
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE notes SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, note_id)
            )
            conn.commit()

    def delete_permanently(self, note_id: int) -> None:
        """Elimina físicamente una nota de la base de datos."""
        with self._get_connection() as conn:
            conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            conn.commit()

    @staticmethod
    def _derive_title(content: str) -> str:
        """Genera un título a partir de la primera línea no vacía de la nota."""
        lines = [line.strip() for line in content.strip().splitlines() if line.strip()]
        if not lines:
            return "Nota sin título"
        first_line = lines[0]
        return first_line[:40] + ('...' if len(first_line) > 40 else '')
