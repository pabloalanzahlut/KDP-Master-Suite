"""
KDP_MASTER - Surveillance Module: Permission Validator
=====================================================
Verifica permisos de escritura y lectura.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import logging
import tempfile
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class PermissionStatus(Enum):
    OK = "ok"
    NO_READ = "no_read"
    NO_WRITE = "no_write"
    NO_EXECUTE = "no_execute"
    PARTIAL = "partial"


@dataclass
class PermissionCheck:
    path: str
    readable: bool
    writable: bool
    executable: bool
    status: PermissionStatus
    timestamp: datetime


@dataclass
class PermissionValidatorConfig:
    test_write: bool = True
    test_read: bool = True
    create_temp_file: bool = False


class PermissionValidator:
    """
    Validador de permisos del sistema de archivos.
    """

    def __init__(self, config: Optional[PermissionValidatorConfig] = None):
        self.config = config or PermissionValidatorConfig()
        self._lock = None
        self._check_history: List[PermissionCheck] = []

    def check(self, path: str) -> PermissionCheck:
        """Verifica permisos de un path."""
        if os.path.isdir(path):
            path = os.path.join(path, '.kdp_check')

        result = PermissionCheck(
            path=path,
            readable=False,
            writable=False,
            executable=False,
            status=PermissionStatus.NO_READ,
            timestamp=datetime.now()
        )

        if not os.path.exists(path):
            parent = os.path.dirname(path)
            if os.path.exists(parent):
                path = parent

        result.readable = os.access(path, os.R_OK)
        result.writable = os.access(path, os.W_OK)
        result.executable = os.access(path, os.X_OK)

        if result.readable and result.writable and result.executable:
            result.status = PermissionStatus.OK
        elif result.readable and result.writable:
            result.status = PermissionStatus.PARTIAL
        elif not result.readable and result.writable:
            result.status = PermissionStatus.NO_READ
        elif result.readable and not result.writable:
            result.status = PermissionStatus.NO_WRITE
        elif not result.executable:
            result.status = PermissionStatus.NO_EXECUTE
        else:
            result.status = PermissionStatus.NO_READ

        self._check_history.append(result)
        return result

    def can_write(self, path: str) -> bool:
        """Verifica rápidamente si puede escribir."""
        if os.path.isdir(path):
            test_file = os.path.join(path, '.kdp_write_test')
        else:
            test_file = path

        if os.path.exists(test_file):
            return os.access(test_file, os.W_OK)

        parent = os.path.dirname(test_file)
        return os.access(parent, os.W_OK)

    def can_read(self, path: str) -> bool:
        """Verifica rápidamente si puede leer."""
        return os.access(path, os.R_OK)

    def test_write_operation(self, path: str, content: str = "test") -> bool:
        """Prueba escritura creando archivo temporal."""
        if not self.config.test_write:
            return self.can_write(path)

        parent = path if os.path.isdir(path) else os.path.dirname(path)
        if not parent:
            parent = "."

        try:
            test_file = os.path.join(parent, '.kdp_write_test.tmp')
            with open(test_file, 'w') as f:
                f.write(content)
            os.remove(test_file)
            return True
        except Exception as e:
            logger.debug(f"Write test failed: {e}")
            return False

    def check_multiple(self, paths: List[str]) -> List[PermissionCheck]:
        """Verifica múltiples paths."""
        return [self.check(p) for p in paths]

    def get_writable_dirs(self, paths: List[str]) -> List[str]:
        """Retorna solo directorios con permisos de escritura."""
        return [p for p in paths if self.can_write(p)]

    def get_stats(self) -> Dict:
        """Retorna estadísticas."""
        if not self._check_history:
            return {"total_checks": 0}
        
        ok = sum(1 for c in self._check_history if c.status == PermissionStatus.OK)
        partial = sum(1 for c in self._check_history if c.status == PermissionStatus.PARTIAL)
        
        return {
            "total_checks": len(self._check_history),
            "ok": ok,
            "partial": partial,
            "success_rate": f"{(ok / len(self._check_history) * 100):.1f}%"
        }


def create_permission_validator(**kwargs) -> PermissionValidator:
    return PermissionValidator(PermissionValidatorConfig(**kwargs))