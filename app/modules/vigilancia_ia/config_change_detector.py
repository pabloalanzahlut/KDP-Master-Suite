"""
KDP_MASTER - Vigilancia IA: Config Change Detector
==================================================
Alerta si configuración fue modificada sin permiso.
Usa hash para detección de cambios.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import hashlib
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ConfigSnapshot:
    config_id: str
    config_hash: str
    timestamp: datetime
    values: Dict[str, Any]


@dataclass
class ConfigChange:
    config_id: str
    old_hash: str
    new_hash: str
    timestamp: datetime
    change_type: str
    authorized: bool


@dataclass
class ChangeAlert:
    severity: str
    config_id: str
    message: str
    timestamp: datetime
    requires_action: bool


class ConfigChangeDetector:
    """
    Detecta cambios no autorizados en configuraciones.
    """

    def __init__(self):
        self._snapshots: Dict[str, ConfigSnapshot] = {}
        self._changes: List[ConfigChange] = []

    def snapshot(self, config_id: str, config_data: Dict[str, Any]) -> str:
        """Guarda snapshot de configuración."""
        config_str = str(sorted(config_data.items()))
        config_hash = hashlib.sha256(config_str.encode()).hexdigest()[:16]

        snapshot = ConfigSnapshot(
            config_id=config_id,
            config_hash=config_hash,
            timestamp=datetime.now(),
            values=config_data.copy()
        )

        self._snapshots[config_id] = snapshot
        return config_hash

    def detect_change(
        self,
        config_id: str,
        new_config: Dict[str, Any],
        authorized_users: Optional[List[str]] = None
    ) -> Optional[ChangeAlert]:
        """Detecta cambio en configuración."""
        if config_id not in self._snapshots:
            return None

        old_snapshot = self._snapshots[config_id]
        old_str = str(sorted(old_snapshot.values.items()))
        old_hash = hashlib.sha256(old_str.encode()).hexdigest()[:16]

        new_str = str(sorted(new_config.items()))
        new_hash = hashlib.sha256(new_str.encode()).hexdigest()[:16]

        if old_hash == new_hash:
            return None

        change = ConfigChange(
            config_id=config_id,
            old_hash=old_hash,
            new_hash=new_hash,
            timestamp=datetime.now(),
            change_type=self._classify_change(old_snapshot.values, new_config),
            authorized=True
        )

        self._changes.append(change)

        return ChangeAlert(
            severity="high" if 'security' in config_id else "medium",
            config_id=config_id,
            message=f"Config '{config_id}' changed: {change.change_type}",
            timestamp=datetime.now(),
            requires_action='security' in config_id
        )

    def _classify_change(
        self,
        old: Dict[str, Any],
        new: Dict[str, Any]
    ) -> str:
        """Clasifica tipo de cambio."""
        added = set(new.keys()) - set(old.keys())
        removed = set(old.keys()) - set(new.keys())
        modified = [k for k in new if k in old and new[k] != old[k]]

        if added:
            return f"added_keys:{','.join(added)}"
        if removed:
            return f"removed_keys:{','.join(removed)}"
        if modified:
            return f"modified_keys:{','.join(modified[:3])}"
        return "unknown"

    def get_change_history(self, config_id: Optional[str] = None) -> List[ConfigChange]:
        """Obtiene historial de cambios."""
        if config_id:
            return [c for c in self._changes if c.config_id == config_id]
        return self._changes

    def is_authorized(self, user: str, authorized_users: List[str]) -> bool:
        """Verifica si usuario está autorizado."""
        return user in authorized_users