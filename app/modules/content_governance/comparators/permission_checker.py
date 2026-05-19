"""
Permission Checker - Módulo 9
=============================
Verificador de permisos de lectura/escritura.
Valida permisos antes de intentar escritura.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
import stat
import sys
from typing import Optional, Dict, Any
from . import ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class PermissionChecker:
    """
    Verificador de permisos de archivos.
    Asegura que se puedan leer/escribir archivos.
    """

    def __init__(self):
        pass

    def validate(self, file_path: str, operation: str = "write") -> ValidationResult:
        """
        Valida permisos de archivo.

        Args:
            file_path: Ruta del archivo
            operation: Operación a validar ('read' | 'write' | 'execute')

        Returns:
            ValidationResult con resultado de validación
        """
        if not os.path.exists(file_path):
            return ValidationResult(
                status=ComparisonResult.NEW,
                confidence=1.0,
                message="Archivo no existe - verificar permisos del directorio",
                details={
                    'file_path': file_path,
                    'operation': operation,
                    'directory': os.path.dirname(file_path) or '.',
                    'action': 'check_directory_permissions'
                }
            )

        try:
            file_stat = os.stat(file_path)
            mode = file_stat.st_mode

            if operation == "read":
                can_read = os.access(file_path, os.R_OK)
                if can_read:
                    return ValidationResult(
                        status=ComparisonResult.IDENTICAL,
                        confidence=1.0,
                        message="Permisos de lectura verificados",
                        details={
                            'file_path': file_path,
                            'mode': oct(stat.S_IMODE(mode)),
                            'action': 'proceed'
                        }
                    )
                else:
                    return ValidationResult(
                        status=ComparisonResult.ERROR,
                        confidence=1.0,
                        message="Sin permisos de lectura",
                        details={
                            'file_path': file_path,
                            'mode': oct(stat.S_IMODE(mode)),
                            'action': 'fix_permissions'
                        }
                    )

            elif operation == "write":
                can_write = os.access(file_path, os.W_OK)
                if can_write:
                    return ValidationResult(
                        status=ComparisonResult.IDENTICAL,
                        confidence=1.0,
                        message="Permisos de escritura verificados",
                        details={
                            'file_path': file_path,
                            'mode': oct(stat.S_IMODE(mode)),
                            'action': 'proceed'
                        }
                    )
                else:
                    return ValidationResult(
                        status=ComparisonResult.ERROR,
                        confidence=1.0,
                        message="Sin permisos de escritura",
                        details={
                            'file_path': file_path,
                            'mode': oct(stat.S_IMODE(mode)),
                            'is_readonly': not (mode & stat.S_IWUSR),
                            'action': 'fix_permissions'
                        }
                    )

            return ValidationResult(
                status=ComparisonResult.IDENTICAL,
                confidence=1.0,
                message="Permisos verificados",
                details={'file_path': file_path, 'action': 'proceed'}
            )

        except Exception as e:
            logger.error(f"PermissionChecker: Error: {e}")
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message=f"Error verificando permisos: {str(e)}",
                details={'file_path': file_path, 'error': str(e)}
            )

    def validate_directory(self, dir_path: str, operation: str = "write") -> ValidationResult:
        """Valida permisos de directorio."""
        if not os.path.exists(dir_path):
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Directorio no existe",
                details={'dir_path': dir_path}
            )

        can_write = os.access(dir_path, os.W_OK)

        if operation == "write" and not can_write:
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=1.0,
                message="Sin permisos de escritura en directorio",
                details={
                    'dir_path': dir_path,
                    'action': 'create_directory_or_fix_permissions'
                }
            )

        return ValidationResult(
            status=ComparisonResult.IDENTICAL,
            confidence=1.0,
            message="Permisos de directorio verificados",
            details={'dir_path': dir_path, 'action': 'proceed'}
        )


def create_permission_checker() -> PermissionChecker:
    """Factory function."""
    return PermissionChecker()


__all__ = ['PermissionChecker', 'create_permission_checker']
__module_id__ = 9