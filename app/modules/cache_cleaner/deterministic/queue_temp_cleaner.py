"""
MÃ³dulo 11: QueueTempCleaner - Limpiador de cola de procesamiento
"""
import os
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

class QueueTempCleaner:
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or self._get_default()

    def _get_default(self) -> str:
        p = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(p, 'data')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.data_dir):
            return CleanResult(True, 'QueueTempCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for f in os.listdir(self.data_dir):
            if f.endswith('.queue.tmp'):
                fp = os.path.join(self.data_dir, f)
                try:
                    total += os.path.getsize(fp)
                    os.remove(fp)
                    deleted += 1
                except: pass
        return CleanResult(True, 'QueueTempCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)

def create_cleaner(data_dir=None): return QueueTempCleaner(data_dir)
