"""
KDP_MASTER - Surveillance Module: Rotating Log Manager
=======================================================
Mantiene logs rotados automáticamente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import gzip
import shutil
import logging
from typing import Optional, List
from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import deque

logger = logging.getLogger(__name__)


@dataclass
class LogFile:
    path: str
    size_bytes: int
    created_at: datetime
    rotated: bool = False


@dataclass
class RotatingLogConfig:
    log_dir: str = "logs"
    max_files: int = 10
    max_file_size_mb: float = 10.0
    compress_old: bool = True
    file_pattern: str = "app.log"


class RotatingLogManager:
    """
    Gestor de logs con rotación automática.
    """

    def __init__(self, config: Optional[RotatingLogConfig] = None):
        self.config = config or RotatingLogConfig()
        self._lock = None
        self._current_log: Optional[LogFile] = None
        self._log_history: deque = deque(maxlen=self.config.max_files)

    def _ensure_log_dir(self) -> None:
        """Asegura que exista el directorio de logs."""
        os.makedirs(self.config.log_dir, exist_ok=True)

    def get_log_path(self, suffix: str = "") -> str:
        """Genera path para nuevo log."""
        self._ensure_log_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.config.file_pattern}"
        if suffix:
            filename = f"{self.config.file_pattern}.{suffix}"
        elif not self._current_log:
            filename = f"{filename}.{timestamp}"
        return os.path.join(self.config.log_dir, filename)

    def rotate(self) -> str:
        """Rota el log actual."""
        if self._current_log and os.path.exists(self._current_log.path):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            rotated_name = f"{self.config.file_pattern}.{timestamp}"
            rotated_path = os.path.join(self.config.log_dir, rotated_name)
            
            shutil.move(self._current_log.path, rotated_path)
            
            if self.config.compress_old:
                self._compress_log(rotated_path)
                rotated_path = rotated_path + ".gz"
            
            self._log_history.append(LogFile(
                path=rotated_path,
                size_bytes=os.path.getsize(rotated_path),
                created_at=datetime.now(),
                rotated=True
            ))
            
            self._cleanup_old_logs()
            logger.info(f"Rotated log to {rotated_path}")

        new_path = self.get_log_path()
        self._current_log = LogFile(
            path=new_path,
            size_bytes=0,
            created_at=datetime.now()
        )
        return new_path

    def _compress_log(self, log_path: str) -> None:
        """Comprime un archivo de log."""
        try:
            compressed_path = log_path + ".gz"
            with open(log_path, 'rb') as f_in:
                with gzip.open(compressed_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            os.remove(log_path)
            logger.debug(f"Compressed {log_path}")
        except Exception as e:
            logger.error(f"Failed to compress log: {e}")

    def _cleanup_old_logs(self) -> None:
        """Limpia logs antiguos."""
        while len(self._log_history) > self.config.max_files:
            oldest = self._log_history.popleft()
            if os.path.exists(oldest.path):
                try:
                    os.remove(oldest.path)
                    logger.debug(f"Removed old log: {oldest.path}")
                except Exception as e:
                    logger.error(f"Failed to remove old log: {e}")

    def check_size(self) -> bool:
        """Verifica si debe rotar por tamaño."""
        if not self._current_log or not os.path.exists(self._current_log.path):
            return False
        
        size_mb = os.path.getsize(self._current_log.path) / (1024 * 1024)
        return size_mb >= self.config.max_file_size_mb

    def write(self, message: str) -> None:
        """Escribe al log actual con rotación automática."""
        if self.check_size():
            self.rotate()
        
        if not self._current_log:
            self._current_log = LogFile(
                path=self.get_log_path(),
                size_bytes=0,
                created_at=datetime.now()
            )
        
        try:
            with open(self._current_log.path, 'a') as f:
                f.write(message + '\n')
            
            self._current_log.size_bytes = os.path.getsize(self._current_log.path)
        except Exception as e:
            logger.error(f"Failed to write log: {e}")

    def get_all_logs(self) -> List[LogFile]:
        """Retorna todos los logs."""
        logs = []
        if self._current_log and os.path.exists(self._current_log.path):
            logs.append(self._current_log)
        
        logs.extend(list(self._log_history))
        return sorted(logs, key=lambda x: x.created_at, reverse=True)

    def get_stats(self) -> dict:
        """Retorna estadísticas."""
        logs = self.get_all_logs()
        total_size = sum(l.size_bytes for l in logs)
        return {
            "current_log": self._current_log.path if self._current_log else None,
            "total_logs": len(logs),
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "max_files": self.config.max_files,
            "max_size_mb": self.config.max_file_size_mb
        }

    def clear_old_logs(self, days: int = 30) -> int:
        """Limpia logs mayores a N días."""
        count = 0
        cutoff = datetime.now() - timedelta(days=days)
        
        for log in list(self._log_history):
            if log.created_at < cutoff and os.path.exists(log.path):
                try:
                    os.remove(log.path)
                    count += 1
                except Exception as e:
                    logger.error(f"Failed to remove {log.path}: {e}")
        
        logger.info(f"Cleared {count} old logs")
        return count


def create_log_manager(**kwargs) -> RotatingLogManager:
    return RotatingLogManager(RotatingLogConfig(**kwargs))