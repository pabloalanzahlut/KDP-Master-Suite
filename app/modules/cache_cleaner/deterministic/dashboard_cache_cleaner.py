"""
MÃ³dulo 14: DashboardCacheCleaner
=================================
Limpiador de cachÃ© del dashboard web.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class DashboardCacheCleaner:
    """Limpiador de cachÃ© del dashboard Flask."""

    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = cache_dir or self._get_default_dir()

    def _get_default_dir(self) -> str:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(project_root, 'data', 'dashboard_cache')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.cache_dir):
            return CleanResult(True, 'DashboardCacheCleaner', CleanCategory.ARCHIVOS, files_affected=0)

        total_bytes = 0
        deleted = 0

        for root, _, files in os.walk(self.cache_dir):
            for f in files:
                filepath = os.path.join(root, f)
                try:
                    total_bytes += os.path.getsize(filepath)
                    os.remove(filepath)
                    deleted += 1
                except:
                    pass

        return CleanResult(True, 'DashboardCacheCleaner', CleanCategory.ARCHIVOS, bytes_freed=total_bytes, files_affected=deleted)


def create_cleaner(cache_dir: Optional[str] = None) -> DashboardCacheCleaner:
    return DashboardCacheCleaner(cache_dir=cache_dir)
