"""
KDP_MASTER - Surveillance Module: Config Rollback
==================================================
Restaura configuración anterior si falla.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import json
import shutil
import logging
from typing import Optional, Dict, List, Any
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ConfigSnapshot:
    version: str
    timestamp: datetime
    config_data: Dict[str, Any]
    checksum: str
    description: str = ""


@dataclass
class RollbackResult:
    success: bool
    restored_version: str
    previous_version: str
    error: Optional[str] = None


class ConfigRollback:
    """
    Gestor de rollback para configuraciones.
    """

    def __init__(self, config_dir: str = "config_backups"):
        self.config_dir = config_dir
        os.makedirs(config_dir, exist_ok=True)
        self._snapshots: List[ConfigSnapshot] = []
        self._load_snapshots()

    def _load_snapshots(self) -> None:
        """Carga snapshots existentes."""
        if not os.path.exists(self.config_dir):
            return
        for f in sorted(os.listdir(self.config_dir)):
            if f.endswith('.json'):
                try:
                    with open(os.path.join(self.config_dir, f)) as fp:
                        data = json.load(fp)
                        self._snapshots.append(ConfigSnapshot(
                            version=data.get('version', f),
                            timestamp=datetime.fromisoformat(data.get('timestamp', datetime.now().isoformat())),
                            config_data=data.get('config', {}),
                            checksum=data.get('checksum', ''),
                            description=data.get('description', '')
                        ))
                except Exception as e:
                    logger.error(f"Failed to load snapshot {f}: {e}")

    def _compute_checksum(self, data: Dict) -> str:
        import hashlib
        return hashlib.md5(json.dumps(data, sort_keys=True).encode()).hexdigest()

    def save_snapshot(self, config: Dict[str, Any], description: str = "") -> str:
        """Guarda un snapshot de configuración."""
        version = datetime.now().strftime("%Y%m%d_%H%M%S")
        checksum = self._compute_checksum(config)
        
        snapshot = ConfigSnapshot(
            version=version,
            timestamp=datetime.now(),
            config_data=config,
            checksum=checksum,
            description=description
        )
        
        filepath = os.path.join(self.config_dir, f"{version}.json")
        with open(filepath, 'w') as f:
            json.dump({
                'version': version,
                'timestamp': snapshot.timestamp.isoformat(),
                'config': config,
                'checksum': checksum,
                'description': description
            }, f, indent=2)
        
        self._snapshots.append(snapshot)
        logger.info(f"Saved config snapshot: {version}")
        return version

    def rollback(self, version: Optional[str] = None) -> RollbackResult:
        """
        Restaura configuración a una versión específica.

        Args:
            version: Versión a restaurar (None = anterior)

        Returns:
            RollbackResult
        """
        if not self._snapshots:
            return RollbackResult(False, "", "", "No snapshots available")

        if version is None:
            if len(self._snapshots) < 2:
                return RollbackResult(False, "", "", "No previous version to rollback to")
            target = self._snapshots[-2]
            previous = self._snapshots[-1]
        else:
            target = next((s for s in self._snapshots if s.version == version), None)
            previous = self._snapshots[-1] if self._snapshots else None
            if not target:
                return RollbackResult(False, "", version, "Version not found")

        return RollbackResult(
            success=True,
            restored_version=target.version,
            previous_version=previous.version if previous else ""
        )

    def get_current_config(self) -> Optional[Dict[str, Any]]:
        """Obtiene la configuración más reciente."""
        if self._snapshots:
            return self._snapshots[-1].config_data
        return None

    def get_versions(self) -> List[Dict]:
        """Retorna lista de versiones disponibles."""
        return [
            {
                'version': s.version,
                'timestamp': s.timestamp.isoformat(),
                'description': s.description,
                'checksum': s.checksum
            }
            for s in reversed(self._snapshots)
        ]

    def delete_old_versions(self, keep_last: int = 5) -> int:
        """Elimina versiones antiguas."""
        deleted = 0
        to_delete = self._snapshots[:-keep_last]
        
        for snapshot in to_delete:
            filepath = os.path.join(self.config_dir, f"{snapshot.version}.json")
            if os.path.exists(filepath):
                os.remove(filepath)
                deleted += 1
        
        self._snapshots = self._snapshots[-keep_last:]
        return deleted


def create_rollback_manager(config_dir: str = "config_backups") -> ConfigRollback:
    return ConfigRollback(config_dir)