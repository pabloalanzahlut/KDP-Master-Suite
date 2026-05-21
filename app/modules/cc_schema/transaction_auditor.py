"""
CC Schema Monitor - Módulo 53: Batch Transaction Auditor
========================================================
Registro detallado en base de datos de cada ítem de la cola con
IDs de transacción únicos, permitiendo rastrear el origen, duración
y resultado técnico de cada descarga.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import time
import sqlite3
import logging
import threading
import hashlib
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class TransactionStatus(Enum):
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TransactionRecord:
    transaction_id: str
    batch_id: str
    url: str
    video_id: str
    status: TransactionStatus
    started_at: str
    completed_at: Optional[str] = None
    duration_ms: int = 0
    bytes_downloaded: int = 0
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BatchTransactionAuditor:
    """
    Auditoría de Transacciones de Lote
    Registra y rastrea cada ítem de la cola con IDs únicos.
    """

    DB_VERSION = 1

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or self._get_default_db_path()
        self._lock = threading.Lock()
        self._init_db()

    def _get_default_db_path(self) -> str:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_dir, "data", "transaction_audit.db")

    def _init_db(self):
        """Inicializa la base de datos de auditoría."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path, timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id TEXT UNIQUE NOT NULL,
                batch_id TEXT NOT NULL,
                url TEXT NOT NULL,
                video_id TEXT,
                status TEXT NOT NULL,
                started_at TEXT NOT NULL,
                completed_at TEXT,
                duration_ms INTEGER DEFAULT 0,
                bytes_downloaded INTEGER DEFAULT 0,
                error TEXT,
                metadata TEXT DEFAULT '{}'
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_batch_id
            ON transactions(batch_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_status
            ON transactions(status)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_started_at
            ON transactions(started_at)
        """)

        conn.commit()
        conn.close()

    def start_transaction(
        self,
        batch_id: str,
        url: str,
        video_id: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Inicia una nueva transacción.

        Args:
            batch_id: ID del lote
            url: URL del video
            video_id: ID del video
            metadata: Metadatos adicionales

        Returns:
            transaction_id
        """
        transaction_id = hashlib.sha256(
            f"{batch_id}_{url}_{time.time()}".encode()
        ).hexdigest()[:16]

        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO transactions
                (transaction_id, batch_id, url, video_id, status, started_at, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                transaction_id, batch_id, url, video_id,
                TransactionStatus.STARTED.value,
                datetime.now().isoformat(),
                str(metadata or {})
            ))

            conn.commit()
            conn.close()

        logger.debug(f"Transaction started: {transaction_id}")
        return transaction_id

    def update_progress(
        self,
        transaction_id: str,
        bytes_downloaded: int
    ) -> bool:
        """Actualiza el progreso de una transacción."""
        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE transactions
                SET status = ?, bytes_downloaded = ?
                WHERE transaction_id = ?
            """, (
                TransactionStatus.IN_PROGRESS.value,
                bytes_downloaded,
                transaction_id
            ))

            conn.commit()
            conn.close()
            return True

    def complete_transaction(
        self,
        transaction_id: str,
        bytes_downloaded: int = 0,
        metadata: Optional[Dict] = None
    ) -> bool:
        """Marca una transacción como completada."""
        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT started_at FROM transactions WHERE transaction_id = ?
            """, (transaction_id,))

            row = cursor.fetchone()
            if not row:
                conn.close()
                return False

            started_at = datetime.fromisoformat(row[0])
            duration_ms = int((datetime.now() - started_at).total_seconds() * 1000)

            cursor.execute("""
                UPDATE transactions
                SET status = ?, completed_at = ?, duration_ms = ?, bytes_downloaded = ?, metadata = ?
                WHERE transaction_id = ?
            """, (
                TransactionStatus.COMPLETED.value,
                datetime.now().isoformat(),
                duration_ms,
                bytes_downloaded,
                str(metadata or {}),
                transaction_id
            ))

            conn.commit()
            conn.close()

        logger.debug(f"Transaction completed: {transaction_id}")
        return True

    def fail_transaction(
        self,
        transaction_id: str,
        error: str
    ) -> bool:
        """Marca una transacción como fallida."""
        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=30)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT started_at FROM transactions WHERE transaction_id = ?
            """, (transaction_id,))

            row = cursor.fetchone()
            if not row:
                conn.close()
                return False

            started_at = datetime.fromisoformat(row[0])
            duration_ms = int((datetime.now() - started_at).total_seconds() * 1000)

            cursor.execute("""
                UPDATE transactions
                SET status = ?, completed_at = ?, duration_ms = ?, error = ?
                WHERE transaction_id = ?
            """, (
                TransactionStatus.FAILED.value,
                datetime.now().isoformat(),
                duration_ms,
                error,
                transaction_id
            ))

            conn.commit()
            conn.close()

        logger.debug(f"Transaction failed: {transaction_id}")
        return True

    def get_batch_summary(self, batch_id: str) -> Dict[str, Any]:
        """Obtiene el resumen de un lote."""
        conn = sqlite3.connect(self.db_path, timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT status, COUNT(*), AVG(duration_ms), SUM(bytes_downloaded)
            FROM transactions
            WHERE batch_id = ?
            GROUP BY status
        """, (batch_id,))

        summary = {}
        for row in cursor.fetchall():
            summary[row[0]] = {
                "count": row[1],
                "avg_duration_ms": round(row[2] or 0, 2),
                "total_bytes": row[3] or 0
            }

        cursor.execute("""
            SELECT COUNT(*), AVG(duration_ms), SUM(bytes_downloaded)
            FROM transactions WHERE batch_id = ?
        """, (batch_id,))

        total = cursor.fetchone()
        conn.close()

        return {
            "batch_id": batch_id,
            "total_items": total[0],
            "avg_duration_ms": round(total[1] or 0, 2),
            "total_bytes": total[2] or 0,
            "by_status": summary
        }

    def get_transaction(self, transaction_id: str) -> Optional[TransactionRecord]:
        """Obtiene una transacción por ID."""
        conn = sqlite3.connect(self.db_path, timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT transaction_id, batch_id, url, video_id, status,
                   started_at, completed_at, duration_ms, bytes_downloaded, error, metadata
            FROM transactions WHERE transaction_id = ?
        """, (transaction_id,))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return TransactionRecord(
            transaction_id=row[0],
            batch_id=row[1],
            url=row[2],
            video_id=row[3],
            status=TransactionStatus(row[4]),
            started_at=row[5],
            completed_at=row[6],
            duration_ms=row[7],
            bytes_downloaded=row[8],
            error=row[9],
            metadata=eval(row[10]) if row[10] else {}
        )

    def get_recent_transactions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Obtiene transacciones recientes."""
        conn = sqlite3.connect(self.db_path, timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT transaction_id, batch_id, url, status, started_at, duration_ms, error
            FROM transactions
            ORDER BY started_at DESC
            LIMIT ?
        """, (limit,))

        transactions = []
        for row in cursor.fetchall():
            transactions.append({
                "transaction_id": row[0],
                "batch_id": row[1],
                "url": row[2],
                "status": row[3],
                "started_at": row[4],
                "duration_ms": row[5],
                "error": row[6]
            })

        conn.close()
        return transactions


def create_transaction_auditor(db_path: Optional[str] = None) -> BatchTransactionAuditor:
    """Factory function para crear el auditor."""
    return BatchTransactionAuditor(db_path=db_path)


__all__ = [
    'BatchTransactionAuditor',
    'TransactionStatus',
    'TransactionRecord',
    'create_transaction_auditor'
]