"""
MÃ³dulo 10: ApiResponseCleaner - Limpiador de respuestas HTTP cacheadas
"""
import os
from datetime import datetime
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

class ApiResponseCleaner:
    def __init__(self, cache_dir: Optional[str] = None, max_age_hours: int = 1):
        self.cache_dir = cache_dir or self._get_default()
        self.max_age_hours = max_age_hours

    def _get_default(self) -> str:
        p = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(p, 'data', 'api_cache')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.cache_dir):
            return CleanResult(True, 'ApiResponseCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for root, _, files in os.walk(self.cache_dir):
            for f in files:
                fp = os.path.join(root, f)
                try:
                    age = (datetime.now() - datetime.fromtimestamp(os.path.getmtime(fp))).total_seconds() / 3600
                    if age > self.max_age_hours:
                        total += os.path.getsize(fp)
                        os.remove(fp)
                        deleted += 1
                except: pass
        return CleanResult(True, 'ApiResponseCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)

def create_cleaner(cache_dir=None): return ApiResponseCleaner(cache_dir)
