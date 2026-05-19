"""
KDP MASTER - Queue Auditor (Módulo 3)
=====================================
Auditoría de acciones masivas.
Registra todas las acciones en audit.log.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
import json
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


class AuditAction(Enum):
    SELECT_ALL = "select_all"
    SELECT_NONE = "select_none"
    SELECT_INVERT = "select_invert"
    SELECT_ITEM = "select_item"
    DESELECT_ITEM = "deselect_item"
    ADD_TO_QUEUE = "add_to_queue"
    REMOVE_FROM_QUEUE = "remove_from_queue"
    CLEAR_QUEUE = "clear_queue"
    FILTER_APPLY = "filter_apply"
    FILTER_CLEAR = "filter_clear"
    TEMPLATE_SAVE = "template_save"
    TEMPLATE_LOAD = "template_load"
    EXPORT_QUEUE = "export_queue"
    SORT_CHANGE = "sort_change"
    PRIORITY_CHANGE = "priority_change"
    BATCH_START = "batch_start"
    BATCH_PAUSE = "batch_pause"


class AuditSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class AuditEntry:
    timestamp: str
    action: str
    user: str
    items_affected: int
    details: Dict[str, Any]
    severity: str
    session_id: str


@dataclass
class AuditSession:
    session_id: str
    start_time: str
    end_time: Optional[str] = None
    total_actions: int = 0
    entries: List[AuditEntry] = field(default_factory=list)


class QueueAuditor:
    """
    Módulo 3: Auditoría de acciones masivas.
    Registra todas las acciones de usuario en log para compliance.
    """

    def __init__(self, log_dir: Optional[str] = None):
        self._log_dir = log_dir or self._get_default_log_dir()
        self._ensure_log_dir()
        
        self._session_id = self._generate_session_id()
        self._session = AuditSession(
            session_id=self._session_id,
            start_time=datetime.now().isoformat()
        )
        
        self._buffer: List[AuditEntry] = []
        self._buffer_size = 10

    def _get_default_log_dir(self) -> str:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        return os.path.join(base_dir, "logs")

    def _ensure_log_dir(self):
        Path(self._log_dir).mkdir(parents=True, exist_ok=True)

    def _generate_session_id(self) -> str:
        return f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    def log_action(
        self,
        action: AuditAction,
        items_affected: int,
        details: Optional[Dict[str, Any]] = None,
        severity: AuditSeverity = AuditSeverity.INFO,
        user: str = "system"
    ) -> AuditEntry:
        entry = AuditEntry(
            timestamp=datetime.now().isoformat(),
            action=action.value,
            user=user,
            items_affected=items_affected,
            details=details or {},
            severity=severity.value,
            session_id=self._session_id
        )

        self._buffer.append(entry)
        self._session.entries.append(entry)
        self._session.total_actions += 1

        if len(self._buffer) >= self._buffer_size:
            self._flush_buffer()

        logger.info(f"AUDIT: {action.value} - {items_affected} items - {severity.value}")
        
        return entry

    def _flush_buffer(self):
        if not self._buffer:
            return

        log_file = os.path.join(self._log_dir, "audit.log")
        
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                for entry in self._buffer:
                    f.write(json.dumps(asdict(entry), ensure_ascii=False) + "\n")
            
            self._buffer.clear()
            logger.debug(f"Flushed {len(self._buffer)} entries to audit.log")
            
        except Exception as e:
            logger.error(f"Failed to flush audit buffer: {e}")

    def log_select_all(self, item_count: int, user: str = "system"):
        return self.log_action(
            AuditAction.SELECT_ALL,
            item_count,
            {"selection_type": "all"},
            user=user
        )

    def log_select_none(self, item_count: int, user: str = "system"):
        return self.log_action(
            AuditAction.SELECT_NONE,
            item_count,
            {"selection_type": "none"},
            user=user
        )

    def log_invert_selection(self, before_count: int, after_count: int, user: str = "system"):
        return self.log_action(
            AuditAction.SELECT_INVERT,
            after_count,
            {"before": before_count, "after": after_count},
            user=user
        )

    def log_add_to_queue(self, url: str, item_count: int, user: str = "system"):
        return self.log_action(
            AuditAction.ADD_TO_QUEUE,
            item_count,
            {"url": url[:100]},
            user=user
        )

    def log_remove_from_queue(self, item_indices: List[int], user: str = "system"):
        return self.log_action(
            AuditAction.REMOVE_FROM_QUEUE,
            len(item_indices),
            {"indices": item_indices},
            user=user
        )

    def log_clear_queue(self, item_count: int, user: str = "system"):
        return self.log_action(
            AuditAction.CLEAR_QUEUE,
            item_count,
            {"cleared_items": item_count},
            severity=AuditSeverity.WARNING,
            user=user
        )

    def log_filter_apply(self, filter_criteria: Dict[str, Any], result_count: int, user: str = "system"):
        return self.log_action(
            AuditAction.FILTER_APPLY,
            result_count,
            filter_criteria,
            user=user
        )

    def log_template_save(self, template_name: str, config: Dict[str, Any], user: str = "system"):
        return self.log_action(
            AuditAction.TEMPLATE_SAVE,
            1,
            {"template_name": template_name, "config_keys": list(config.keys())},
            user=user
        )

    def log_template_load(self, template_name: str, items_loaded: int, user: str = "system"):
        return self.log_action(
            AuditAction.TEMPLATE_LOAD,
            items_loaded,
            {"template_name": template_name},
            user=user
        )

    def log_export(self, format: str, item_count: int, user: str = "system"):
        return self.log_action(
            AuditAction.EXPORT_QUEUE,
            item_count,
            {"format": format},
            user=user
        )

    def log_batch_start(self, items: int, user: str = "system"):
        return self.log_action(
            AuditAction.BATCH_START,
            items,
            {"batch_size": items},
            severity=AuditSeverity.INFO,
            user=user
        )

    def get_session_summary(self) -> Dict[str, Any]:
        return {
            "session_id": self._session_id,
            "start_time": self._session.start_time,
            "total_actions": self._session.total_actions,
            "entries_count": len(self._session.entries)
        }

    def get_recent_entries(self, count: int = 10) -> List[Dict[str, Any]]:
        return [asdict(e) for e in self._session.entries[-count:]]

    def get_entries_by_action(self, action: AuditAction) -> List[Dict[str, Any]]:
        return [
            asdict(e) for e in self._session.entries
            if e.action == action.value
        ]

    def get_entries_by_severity(self, severity: AuditSeverity) -> List[Dict[str, Any]]:
        return [
            asdict(e) for e in self._session.entries
            if e.severity == severity.value
        ]

    def export_session_log(self, output_path: Optional[str] = None) -> str:
        if output_path is None:
            output_path = os.path.join(
                self._log_dir,
                f"session_{self._session_id}.json"
            )

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(asdict(self._session), f, indent=2, ensure_ascii=False)

        logger.info(f"Session log exported to {output_path}")
        return output_path

    def close_session(self):
        self._flush_buffer()
        self._session.end_time = datetime.now().isoformat()

    def __del__(self):
        try:
            self.close_session()
        except:
            pass


def create_queue_auditor(log_dir: Optional[str] = None) -> QueueAuditor:
    """Factory function."""
    return QueueAuditor(log_dir=log_dir)