"""
CC Schema Monitor - Módulo 45: Persistencia Atómica de Sesión
=============================================================
Guarda el puntero exacto de descarga (byte-range) para recuperación
ante apagón. El proceso continúa exactamente donde quedó sin re-descargar.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import time
import json
import sqlite3
import logging
import threading
import hashlib
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class SessionState(Enum):
    PENDING = "pending"
    DOWNLOADING = "downloading"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    RECOVERED = "recovered"


@dataclass
class DownloadPointer:
    url: str
    video_id: str
    bytes_downloaded: int
    total_bytes: int
    current_file: str
    last_update: str
    state: str


@dataclass
class SessionCheckpoint:
    session_id: str
    batch_id: str
    pointers: List[DownloadPointer]
    created_at: str
    last_updated: str
    total_items: int
    completed_items: int
    failed_items: int


class SessionPersistenceManager:
    """
    Gestor de Persistencia Atómica de Sesión
    Guarda puntero exacto de descarga para recuperación ante fallos.
    """

    DB_VERSION = 1

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or self._get_default_db_path()
        self._lock = threading.Lock()
        self._current_session_id = None
        self._init_db()

    def _get_default_db_path(self) -> str:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_dir, "data", "session_persistence.db")

    def _init_db(self):
        """Inicializa la base de datos de sesiones."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path, timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                batch_id TEXT,
                status TEXT DEFAULT 'active',
                total_items INTEGER DEFAULT 0,
                completed_items INTEGER DEFAULT 0,
                failed_items INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now')),
                last_updated TEXT DEFAULT (datetime('now'))
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS download_pointers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                url TEXT NOT NULL,
                video_id TEXT,
                bytes_downloaded INTEGER DEFAULT 0,
                total_bytes INTEGER DEFAULT 0,
                current_file TEXT,
                state TEXT DEFAULT 'pending',
                last_update TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_session_id
            ON download_pointers(session_id)
        """)

        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_session_url
            ON download_pointers(session_id, url)
        """)

        conn.commit()
        conn.close()

    def create_session(self, batch_id: str, total_items: int) -> str:
        """
        Crea una nueva sesión de descarga.

        Args:
            batch_id: Identificador del lote
            total_items: Número total de items en el lote

        Returns:
            session_id: Identificador único de sesión
        """
        session_id = hashlib.sha256(
            f"{batch_id}_{time.time()}".encode()
        ).hexdigest()[:16]

        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO sessions (session_id, batch_id, total_items, status)
                VALUES (?, ?, ?, 'active')
            """, (session_id, batch_id, total_items))

            conn.commit()
            conn.close()

        self._current_session_id = session_id
        logger.info(f"Session created: {session_id} for batch {batch_id}")
        return session_id

    def update_pointer(
        self,
        url: str,
        video_id: str,
        bytes_downloaded: int,
        total_bytes: int,
        current_file: str,
        state: str = "downloading"
    ) -> bool:
        """
        Actualiza el puntero de descarga.

        Args:
            url: URL del video
            video_id: ID del video
            bytes_downloaded: Bytes descargados hasta ahora
            total_bytes: Total de bytes del archivo
            current_file: Archivo actual siendo procesado
            state: Estado de la descarga

        Returns:
            True si se actualizó correctamente
        """
        if not self._current_session_id:
            logger.warning("No active session for updating pointer")
            return False

        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO download_pointers
                (session_id, url, video_id, bytes_downloaded, total_bytes, current_file, state, last_update)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (
                self._current_session_id, url, video_id,
                bytes_downloaded, total_bytes, current_file, state
            ))

            cursor.execute("""
                UPDATE sessions SET last_updated = datetime('now')
                WHERE session_id = ?
            """, (self._current_session_id,))

            conn.commit()
            conn.close()

        return True

    def get_recovery_point(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene el punto de recuperación para una sesión.

        Args:
            session_id: Identificador de sesión

        Returns:
            Dict con punteros de recuperación o None
        """
        conn = sqlite3.connect(self.db_path, timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT session_id, batch_id, total_items, completed_items, failed_items
            FROM sessions WHERE session_id = ?
        """, (session_id,))

        session = cursor.fetchone()
        if not session:
            conn.close()
            return None

        cursor.execute("""
            SELECT url, video_id, bytes_downloaded, total_bytes, current_file, state
            FROM download_pointers
            WHERE session_id = ?
            ORDER BY last_update DESC
        """, (session_id,))

        pointers = []
        for row in cursor.fetchall():
            pointers.append({
                "url": row[0],
                "video_id": row[1],
                "bytes_downloaded": row[2],
                "total_bytes": row[3],
                "current_file": row[4],
                "state": row[5]
            })

        conn.close()

        return {
            "session_id": session[0],
            "batch_id": session[1],
            "total_items": session[2],
            "completed_items": session[3],
            "failed_items": session[4],
            "pointers": pointers
        }

    def recover_session(self, session_id: str) -> Tuple[bool, str, List[Dict]]:
        """
        Recupera una sesión anterior.

        Args:
            session_id: Identificador de sesión a recuperar

        Returns:
            Tupla (success, message, pending_urls)
        """
        recovery = self.get_recovery_point(session_id)
        if not recovery:
            return False, "Session not found", []

        pending_urls = []
        for pointer in recovery["pointers"]:
            if pointer["state"] in ["downloading", "pending"]:
                if pointer["bytes_downloaded"] > 0:
                    pending_urls.append({
                        "url": pointer["url"],
                        "video_id": pointer["video_id"],
                        "resume_from": pointer["bytes_downloaded"]
                    })
                else:
                    pending_urls.append({
                        "url": pointer["url"],
                        "video_id": pointer["video_id"],
                        "resume_from": 0
                    })

        if pending_urls:
            self._current_session_id = session_id
            logger.info(f"Session recovered: {session_id}, {len(pending_urls)} pending items")
            return True, f"Recovered {len(pending_urls)} pending items", pending_urls
        else:
            return False, "No pending items to recover", []

    def complete_item(self, url: str) -> bool:
        """Marca un item como completado."""
        if not self._current_session_id:
            return False

        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE download_pointers SET state = 'completed', last_update = datetime('now')
                WHERE session_id = ? AND url = ?
            """, (self._current_session_id, url))

            cursor.execute("""
                UPDATE sessions
                SET completed_items = completed_items + 1, last_updated = datetime('now')
                WHERE session_id = ?
            """, (self._current_session_id,))

            conn.commit()
            conn.close()

        return True

    def fail_item(self, url: str) -> bool:
        """Marca un item como fallido."""
        if not self._current_session_id:
            return False

        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE download_pointers SET state = 'failed', last_update = datetime('now')
                WHERE session_id = ? AND url = ?
            """, (self._current_session_id, url))

            cursor.execute("""
                UPDATE sessions
                SET failed_items = failed_items + 1, last_updated = datetime('now')
                WHERE session_id = ?
            """, (self._current_session_id,))

            conn.commit()
            conn.close()

        return True

    def close_session(self, session_id: Optional[str] = None) -> bool:
        """Cierra una sesión."""
        sid = session_id or self._current_session_id
        if not sid:
            return False

        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE sessions SET status = 'completed', last_updated = datetime('now')
                WHERE session_id = ?
            """, (sid,))

            conn.commit()
            conn.close()

        logger.info(f"Session closed: {sid}")
        return True

    def list_active_sessions(self) -> List[Dict[str, Any]]:
        """Lista sesiones activas."""
        conn = sqlite3.connect(self.db_path, timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT session_id, batch_id, total_items, completed_items, failed_items, created_at, last_updated
            FROM sessions
            WHERE status = 'active'
            ORDER BY last_updated DESC
        """)

        sessions = []
        for row in cursor.fetchall():
            sessions.append({
                "session_id": row[0],
                "batch_id": row[1],
                "total_items": row[2],
                "completed_items": row[3],
                "failed_items": row[4],
                "created_at": row[5],
                "last_updated": row[6]
            })

        conn.close()
        return sessions


def create_session_persistence(db_path: Optional[str] = None) -> SessionPersistenceManager:
    """Factory function para crear el gestor de persistencia."""
    return SessionPersistenceManager(db_path=db_path)


__all__ = [
    'SessionPersistenceManager',
    'SessionState',
    'DownloadPointer',
    'SessionCheckpoint',
    'create_session_persistence'
]