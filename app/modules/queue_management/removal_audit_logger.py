"""
RemovalAuditLogger - Módulo 23
==============================
Registro de auditoría para eliminaciones de cola.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
import os
from typing import Optional, Dict, Any, List
from datetime import datetime
from dataclasses import dataclass, field, asdict
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class RemovalAuditEntry:
    audit_id: str
    video_id: str
    video_title: str
    user_id: str
    reason: str
    category: str
    timestamp: str  # ISO format string
    video_state: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    restored: bool = False
    restored_at: Optional[str] = None  # ISO format string


class RemovalAuditLogger:
    """
    Gestor de auditoría de eliminaciones.
    Registra todas las eliminaciones con trazabilidad completa.
    """

    def __init__(self, audit_dir: Optional[str] = None):
        if audit_dir:
            self.audit_dir = Path(audit_dir)
        else:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            self.audit_dir = Path(base_dir) / "logs" / "audit"

        self.audit_dir.mkdir(parents=True, exist_ok=True)
        self.audit_file = self.audit_dir / "removal_audit.jsonl"
        self._counter = 0

    def log_removal(
        self,
        video_id: str,
        video_title: str,
        user_id: str,
        reason: str,
        category: str,
        video_state: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Registra una eliminación.

        Args:
            video_id: ID del video
            video_title: Título del video
            user_id: ID del usuario
            reason: Razón de eliminación
            category: Categoría del video
            video_state: Estado del video al eliminar
            metadata: Metadatos adicionales

        Returns:
            ID de auditoría
        """
        self._counter += 1
        audit_id = f"REM-{datetime.now().strftime('%Y%m%d')}-{self._counter:06d}"

        entry = RemovalAuditEntry(
            audit_id=audit_id,
            video_id=video_id,
            video_title=video_title,
            user_id=user_id,
            reason=reason,
            category=category,
            timestamp=datetime.now().isoformat(),
            video_state=video_state,
            metadata=metadata or {}
        )

        self._write_entry(entry)
        logger.info(f"Removal logged: {audit_id} - {video_id}")
        return audit_id

    def log_restoration(self, audit_id: str) -> bool:
        """
        Registra la restauración de un elemento eliminado.

        Args:
            audit_id: ID de auditoría original

        Returns:
            True si se encontró y actualizó
        """
        entries = self._read_all_entries()

        for entry in entries:
            if entry["audit_id"] == audit_id:
                entry["restored"] = True
                entry["restored_at"] = datetime.now().isoformat()
                self._rewrite_file(entries)
                logger.info(f"Restoration logged: {audit_id}")
                return True

        return False

    def get_audit_entry(self, audit_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene una entrada de auditoría por ID."""
        entries = self._read_all_entries()
        for entry in entries:
            if entry["audit_id"] == audit_id:
                return entry
        return None

    def get_removals_by_user(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Obtiene eliminaciones por usuario."""
        entries = self._read_all_entries()
        user_entries = [e for e in entries if e["user_id"] == user_id]
        return user_entries[-limit:]

    def get_removals_by_reason(self, reason: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Obtiene eliminaciones por razón."""
        entries = self._read_all_entries()
        reason_entries = [e for e in entries if e["reason"] == reason]
        return reason_entries[-limit:]

    def get_recent_removals(self, hours: int = 24, limit: int = 100) -> List[Dict[str, Any]]:
        """Obtiene eliminaciones recientes."""
        entries = self._read_all_entries()
        cutoff = datetime.now().timestamp() - (hours * 3600)

        recent = [
            e for e in entries
            if datetime.fromisoformat(e["timestamp"]).timestamp() > cutoff
        ]
        return recent[-limit:]

    def get_statistics(self) -> Dict[str, Any]:
        """Obtiene estadísticas de eliminaciones."""
        entries = self._read_all_entries()

        total = len(entries)
        restored = sum(1 for e in entries if e.get("restored", False))

        reason_counts: Dict[str, int] = {}
        category_counts: Dict[str, int] = {}

        for entry in entries:
            reason_counts[entry.get("reason", "unknown")] = \
                reason_counts.get(entry.get("reason", "unknown"), 0) + 1
            category_counts[entry.get("category", "unknown")] = \
                category_counts.get(entry.get("category", "unknown"), 0) + 1

        return {
            "total_removals": total,
            "total_restored": restored,
            "restoration_rate": restored / total if total > 0 else 0,
            "by_reason": reason_counts,
            "by_category": category_counts
        }

    def _write_entry(self, entry: RemovalAuditEntry):
        """Escribe entrada al archivo JSONL."""
        with open(self.audit_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(entry)) + "\n")

    def _read_all_entries(self) -> List[Dict[str, Any]]:
        """Lee todas las entradas del archivo."""
        if not self.audit_file.exists():
            return []

        entries = []
        with open(self.audit_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
        return entries

    def _rewrite_file(self, entries: List[Dict[str, Any]]):
        """Reescribe el archivo con las entradas actualizadas."""
        with open(self.audit_file, "w", encoding="utf-8") as f:
            for entry in entries:
                f.write(json.dumps(entry) + "\n")


_singleton: Optional[RemovalAuditLogger] = None


def get_removal_audit_logger() -> RemovalAuditLogger:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = RemovalAuditLogger()
    return _singleton