"""
Backup Manager - Módulo 5
=========================
Sistema de backup automático pre-escritura.
Crea copia de seguridad antes de cualquier sobrescritura.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import shutil
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from . import ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class BackupManager:
    """
    Gestor de backups pre-escritura.
    Protege contra pérdida de datos durante actualización.
    """

    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = backup_dir
        os.makedirs(backup_dir, exist_ok=True)

    def create_backup(self, file_path: str, backup_suffix: Optional[str] = None) -> ValidationResult:
        """
        Crea backup de archivo antes de sobrescribir.

        Args:
            file_path: Ruta del archivo a respaldar
            backup_suffix: Sufijo opcional para el backup

        Returns:
            ValidationResult con resultado del backup
        """
        if not os.path.exists(file_path):
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Archivo no encontrado para backup",
                details={'file_path': file_path}
            )

        filename = os.path.basename(file_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        suffix = backup_suffix or timestamp

        backup_filename = f"{os.path.splitext(filename)[0]}_{suffix}{os.path.splitext(filename)[1]}"
        backup_path = os.path.join(self.backup_dir, backup_filename)

        try:
            shutil.copy2(file_path, backup_path)
            logger.info(f"BackupManager: Backup creado: {backup_path}")
            return ValidationResult(
                status=ComparisonResult.NEW,
                confidence=1.0,
                message="Backup creado exitosamente",
                details={
                    'original_file': file_path,
                    'backup_file': backup_path,
                    'backup_size': os.path.getsize(backup_path),
                    'action': 'proceed_with_overwrite'
                }
            )
        except Exception as e:
            logger.error(f"BackupManager: Error creando backup: {e}")
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message=f"Error creando backup: {str(e)}",
                details={'file_path': file_path, 'error': str(e)}
            )

    def restore_backup(self, backup_path: str, target_path: str) -> bool:
        """Restaura archivo desde backup."""
        try:
            if not os.path.exists(backup_path):
                logger.error(f"Backup no encontrado: {backup_path}")
                return False
            shutil.copy2(backup_path, target_path)
            logger.info(f"BackupManager: Restaurado: {backup_path} -> {target_path}")
            return True
        except Exception as e:
            logger.error(f"BackupManager: Error restaurando: {e}")
            return False

    def list_backups(self, filename_pattern: Optional[str] = None) -> List[Dict[str, Any]]:
        """Lista backups disponibles."""
        backups = []
        if not os.path.exists(self.backup_dir):
            return backups

        for file in os.listdir(self.backup_dir):
            if filename_pattern and filename_pattern not in file:
                continue
            file_path = os.path.join(self.backup_dir, file)
            stat = os.stat(file_path)
            backups.append({
                'filename': file,
                'path': file_path,
                'size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_mtime).isoformat()
            })

        return sorted(backups, key=lambda x: x['created'], reverse=True)

    def cleanup_old_backups(self, days: int = 30) -> int:
        """Elimina backups mayores a N días."""
        cleaned = 0
        cutoff = datetime.now().timestamp() - (days * 86400)

        for file in os.listdir(self.backup_dir):
            file_path = os.path.join(self.backup_dir, file)
            if os.path.getmtime(file_path) < cutoff:
                try:
                    os.remove(file_path)
                    cleaned += 1
                except:
                    pass

        logger.info(f"BackupManager: Limpiados {cleaned} backups antiguos")
        return cleaned


def create_backup_manager(backup_dir: str = "backups") -> BackupManager:
    """Factory function."""
    return BackupManager(backup_dir)


__all__ = ['BackupManager', 'create_backup_manager']
__module_id__ = 5