"""
MÃ³dulo 8: TtlCacheCleaner
=========================
Limpiador de cachÃ© con TTL vencido.
Elimina entradas de cachÃ© que han expirado.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import json
import logging
from typing import List, Optional
from datetime import datetime, timedelta
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class TtlCacheCleaner:
    """Limpiador de cachÃ© con TTL vencido."""

    def __init__(self, cache_dir: Optional[str] = None, default_ttl_hours: int = 24):
        self.cache_dir = cache_dir or self._get_default_cache_dir()
        self.default_ttl_hours = default_ttl_hours

    def _get_default_cache_dir(self) -> str:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(project_root, 'data', 'cache')

    def find_expired_entries(self) -> List[str]:
        """Encuentra entradas de cachÃ© expiradas."""
        expired = []
        if not os.path.exists(self.cache_dir):
            return expired

        for root, _, files in os.walk(self.cache_dir):
            for f in files:
                if not f.endswith('.json'):
                    continue
                filepath = os.path.join(root, f)
                try:
                    with open(filepath, 'r') as fp:
                        data = json.load(fp)
                    if 'expires_at' in data:
                        expires = datetime.fromisoformat(data['expires_at'])
                        if expires < datetime.now():
                            expired.append(filepath)
                except:
                    pass
        return expired

    def clean(self) -> CleanResult:
        expired = self.find_expired_entries()
        total_bytes = 0
        deleted = 0

        for path in expired:
            try:
                total_bytes += os.path.getsize(path)
                os.remove(path)
                deleted += 1
            except:
                pass

        return CleanResult(True, 'TtlCacheCleaner', CleanCategory.ARCHIVOS, bytes_freed=total_bytes, files_affected=deleted, metadata={'expired_entries': len(expired)})


def create_cleaner(cache_dir: Optional[str] = None) -> TtlCacheCleaner:
    return TtlCacheCleaner(cache_dir=cache_dir)
