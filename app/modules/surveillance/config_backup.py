"""
KDP_MASTER - Surveillance Module: Config Backup
================================================
Guarda backup de configuración automáticamente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import json
import shutil
import logging
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class BackupInfo:
    path: str
    size_bytes: int
    created_at: datetime
    config_name: str


class ConfigBackup:
    """
    Gestor de backups de configuración.
    """

    def __init__(self, backup_dir: str = "config_backups"):
        self.backup_dir = backup_dir
        os.makedirs(backup_dir, exist_ok=True)

    def backup_file(self, source_path: str, config_name: Optional[str] = None) -> Optional[str]:
        """Hace backup de un archivo de configuración."""
        if not os.path.exists(source_path):
            logger.error(f"Source file not found: {source_path}")
            return None

        config_name = config_name or os.path.basename(source_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{config_name}.{timestamp}.bak"
        backup_path = os.path.join(self.backup_dir, backup_name)

        try:
            shutil.copy2(source_path, backup_path)
            logger.info(f"Backup created: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Failed to create backup: {e}")
            return None

    def backup_dict(self, config: Dict, name: str) -> str:
        """Guarda configuración como JSON."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(self.backup_dir, f"{name}.{timestamp}.json")
        
        with open(backup_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Config backup saved: {backup_path}")
        return backup_path

    def restore(self, backup_path: str, target_path: str) -> bool:
        """Restaura desde backup."""
        if not os.path.exists(backup_path):
            logger.error(f"Backup not found: {backup_path}")
            return False

        try:
            shutil.copy2(backup_path, target_path)
            logger.info(f"Restored from backup: {backup_path} -> {target_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to restore: {e}")
            return False

    def list_backups(self, config_name: Optional[str] = None) -> List[BackupInfo]:
        """Lista todos los backups."""
        backups = []
        
        for f in os.listdir(self.backup_dir):
            filepath = os.path.join(self.backup_dir, f)
            if os.path.isfile(filepath):
                stat = os.stat(filepath)
                
                if config_name:
                    if not f.startswith(config_name):
                        continue
                
                backups.append(BackupInfo(
                    path=filepath,
                    size_bytes=stat.st_size,
                    created_at=datetime.fromtimestamp(stat.st_mtime),
                    config_name=f.split('.')[0]
                ))
        
        return sorted(backups, key=lambda x: x.created_at, reverse=True)

    def cleanup_old(self, keep_last: int = 10) -> int:
        """Elimina backups antiguos."""
        backups = self.list_backups()
        deleted = 0
        
        for backup in backups[keep_last:]:
            try:
                os.remove(backup.path)
                deleted += 1
            except Exception as e:
                logger.error(f"Failed to delete {backup.path}: {e}")
        
        return deleted

    def get_latest(self, config_name: str) -> Optional[str]:
        """Obtiene el backup más reciente de un config."""
        backups = [b for b in self.list_backups() if b.config_name == config_name]
        if backups:
            return backups[0].path
        return None


def create_config_backup(backup_dir: str = "config_backups") -> ConfigBackup:
    return ConfigBackup(backup_dir)