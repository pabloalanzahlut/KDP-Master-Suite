"""
MÃ³dulo 5: LogRotator - Rotador de logs con compresiÃ³n
"""
import os
import gzip
import shutil
from datetime import datetime
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

class LogRotator:
    def __init__(self, log_dir: Optional[str] = None, max_age_days: int = 30, compress: bool = True):
        self.log_dir = log_dir or self._get_default()
        self.max_age_days = max_age_days
        self.compress = compress

    def _get_default(self) -> str:
        p = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(p, 'logs')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.log_dir):
            return CleanResult(True, 'LogRotator', CleanCategory.RAPIDA, files_affected=0)
        
        total, deleted, saved = 0, 0, 0
        for f in os.listdir(self.log_dir):
            if not f.endswith('.log'):
                continue
            fp = os.path.join(self.log_dir, f)
            try:
                age = (datetime.now() - datetime.fromtimestamp(os.path.getmtime(fp))).days
                if age > self.max_age_days:
                    size = os.path.getsize(fp)
                    if self.compress:
                        gz = fp + '.gz'
                        with open(fp, 'rb') as fi:
                            with gzip.open(gz, 'wb') as fo:
                                shutil.copyfileobj(fi, fo)
                        compressed = os.path.getsize(gz)
                        os.remove(fp)
                        saved += (size - compressed)
                    else:
                        os.remove(fp)
                        saved += size
                    deleted += 1
            except: pass
        return CleanResult(True, 'LogRotator', CleanCategory.RAPIDA, bytes_freed=saved, files_affected=deleted)

def create_rotator(log_dir=None): return LogRotator(log_dir)
