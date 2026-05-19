"""
MÃ³dulo 12: FailedDownloadCleaner
================================
Limpiador de residuos de descargas fallidas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class FailedDownloadCleaner:
    """Limpiador de descargas fallidas."""

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir or self._get_default_dir()

    def _get_default_dir(self) -> str:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(project_root, 'output')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.output_dir):
            return CleanResult(True, 'FailedDownloadCleaner', CleanCategory.ARCHIVOS, files_affected=0)

        patterns = ['.error', '.failed', '.crash']
        total_bytes = 0
        deleted = 0

        for f in os.listdir(self.output_dir):
            if any(f.endswith(p) for p in patterns):
                filepath = os.path.join(self.output_dir, f)
                try:
                    total_bytes += os.path.getsize(filepath)
                    os.remove(filepath)
                    deleted += 1
                except:
                    pass

        return CleanResult(True, 'FailedDownloadCleaner', CleanCategory.ARCHIVOS, bytes_freed=total_bytes, files_affected=deleted)


def create_cleaner(output_dir: Optional[str] = None) -> FailedDownloadCleaner:
    return FailedDownloadCleaner(output_dir=output_dir)
