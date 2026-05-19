"""
MÃ³dulo 13: BackupTempCleaner
============================
Limpiador de backups temporales.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class BackupTempCleaner:
    """Limpiador de archivos .backup.tmp."""

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or self._get_default_dir()

    def _get_default_dir(self) -> str:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(project_root, 'data')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.data_dir):
            return CleanResult(True, 'BackupTempCleaner', CleanCategory.ARCHIVOS, files_affected=0)

        total_bytes = 0
        deleted = 0

        for f in os.listdir(self.data_dir):
            if f.endswith('.backup.tmp') or f.endswith('.backup'):
                filepath = os.path.join(self.data_dir, f)
                try:
                    total_bytes += os.path.getsize(filepath)
                    os.remove(filepath)
                    deleted += 1
                except:
                    pass

        return CleanResult(True, 'BackupTempCleaner', CleanCategory.ARCHIVOS, bytes_freed=total_bytes, files_affected=deleted)


def create_cleaner(data_dir: Optional[str] = None) -> BackupTempCleaner:
    return BackupTempCleaner(data_dir=data_dir)
