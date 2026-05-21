"""
KDP_MASTER - Surveillance Module: IO Manager
==============================================
Maneja errores de lectura/escritura de disco.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import logging
import shutil
from enum import Enum
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


class IOErrorType(Enum):
    READ_ERROR = "read_error"
    WRITE_ERROR = "write_error"
    PERMISSION_ERROR = "permission_error"
    DISK_FULL = "disk_full"
    FILE_NOT_FOUND = "file_not_found"
    UNKNOWN = "unknown"


@dataclass
class IOOperation:
    operation: str
    path: str
    success: bool
    error_type: Optional[IOErrorType]
    error_message: Optional[str]
    timestamp: datetime


@dataclass
class IOManagerConfig:
    max_retries: int = 3
    retry_delay: float = 1.0
    backup_on_error: bool = True
    create_parent_dirs: bool = True


class IOManager:
    """
    Gestor centralizado de operaciones IO con retry.
    """

    def __init__(self, config: Optional[IOManagerConfig] = None):
        self.config = config or IOManagerConfig()
        self._history: List[IOOperation] = []

    def _classify_error(self, error: Exception) -> IOErrorType:
        """Clasifica tipo de error IO."""
        error_str = str(error).lower()
        
        if "permission" in error_str or "access" in error_str:
            return IOErrorType.PERMISSION_ERROR
        if "no space" in error_str or "disk full" in error_str:
            return IOErrorType.DISK_FULL
        if "not found" in error_str or "no such file" in error_str:
            return IOErrorType.FILE_NOT_FOUND
        if "read" in error_str:
            return IOErrorType.READ_ERROR
        if "write" in error_str:
            return IOErrorType.WRITE_ERROR
        return IOErrorType.UNKNOWN

    def read_file(self, path: str, binary: bool = False) -> Optional[str]:
        """Lee archivo con manejo de errores."""
        mode = 'rb' if binary else 'r'
        
        for attempt in range(self.config.max_retries):
            try:
                with open(path, mode) as f:
                    content = f.read()
                
                self._history.append(IOOperation(
                    operation="read",
                    path=path,
                    success=True,
                    error_type=None,
                    error_message=None,
                    timestamp=datetime.now()
                ))
                return content
                
            except FileNotFoundError as e:
                self._record_error("read", path, e, IOErrorType.FILE_NOT_FOUND)
                return None
            except PermissionError as e:
                self._record_error("read", path, e, IOErrorType.PERMISSION_ERROR)
                return None
            except Exception as e:
                self._record_error("read", path, e, self._classify_error(e))
                if attempt < self.config.max_retries - 1:
                    import time
                    time.sleep(self.config.retry_delay)
        
        return None

    def write_file(self, path: str, content: str, binary: bool = False) -> bool:
        """Escribe archivo con manejo de errores."""
        if self.config.create_parent_dirs:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
        
        mode = 'wb' if binary else 'w'
        data = content.encode() if binary else content
        
        for attempt in range(self.config.max_retries):
            try:
                if self.config.backup_on_error and os.path.exists(path):
                    shutil.copy2(path, f"{path}.bak")
                
                with open(path, mode) as f:
                    f.write(data if not binary else content)
                
                self._history.append(IOOperation(
                    operation="write",
                    path=path,
                    success=True,
                    error_type=None,
                    error_message=None,
                    timestamp=datetime.now()
                ))
                return True
                
            except PermissionError as e:
                self._record_error("write", path, e, IOErrorType.PERMISSION_ERROR)
                return False
            except OSError as e:
                if "no space" in str(e).lower():
                    self._record_error("write", path, e, IOErrorType.DISK_FULL)
                    return False
                self._record_error("write", path, e, self._classify_error(e))
                if attempt < self.config.max_retries - 1:
                    import time
                    time.sleep(self.config.retry_delay)
            except Exception as e:
                self._record_error("write", path, e, self._classify_error(e))
                if attempt < self.config.max_retries - 1:
                    import time
                    time.sleep(self.config.retry_delay)
        
        return False

    def _record_error(self, operation: str, path: str, error: Exception, error_type: IOErrorType) -> None:
        self._history.append(IOOperation(
            operation=operation,
            path=path,
            success=False,
            error_type=error_type,
            error_message=str(error),
            timestamp=datetime.now()
        ))
        logger.error(f"IO Error [{operation}] {path}: {error_type.value} - {error}")

    def get_history(self, last: int = 50) -> List[IOOperation]:
        """Retorna historial de operaciones."""
        return self._history[-last:]

    def get_error_stats(self) -> Dict:
        """Retorna estadísticas de errores."""
        errors = [op for op in self._history if not op.success]
        by_type = {}
        
        for op in errors:
            if op.error_type:
                by_type[op.error_type.value] = by_type.get(op.error_type.value, 0) + 1
        
        return {
            "total_operations": len(self._history),
            "total_errors": len(errors),
            "success_rate": f"{((len(self._history) - len(errors)) / max(len(self._history), 1) * 100):.1f}%",
            "errors_by_type": by_type
        }


def create_io_manager(**kwargs) -> IOManager:
    return IOManager(IOManagerConfig(**kwargs))