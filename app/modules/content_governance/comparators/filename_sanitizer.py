"""
Filename Sanitizer - Módulo 10
==============================
Sanitizador de nombres de archivo.
Elimina caracteres inválidos para el SO destino.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import re
import logging
from typing import Optional, Dict, Any
from . import ValidationResult, ComparisonResult, sanitize_filename

logger = logging.getLogger(__name__)


class FilenameSanitizer:
    """
    Sanitizador de nombres de archivo.
    Prevenir errores en sistemas operativos con caracteres inválidos.
    """

    def __init__(self):
        self.max_length = 255

    def validate_and_sanitize(
        self,
        filename: str,
        preserve_extension: bool = True
    ) -> ValidationResult:
        """
        Valida y sanitiza nombre de archivo.

        Args:
            filename: Nombre de archivo a sanitizar
            preserve_extension: Mantener extensión original

        Returns:
            ValidationResult con resultado de sanitización
        """
        if not filename:
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Nombre de archivo vacío",
                details={'action': 'use_default_filename'}
            )

        original = filename

        if preserve_extension:
            name, ext = os.path.splitext(filename)
            sanitized_name = sanitize_filename(name)
            sanitized = sanitized_name + ext
        else:
            sanitized = sanitize_filename(filename)

        if len(sanitized) > self.max_length:
            name, ext = os.path.splitext(sanitized)
            available = self.max_length - len(ext)
            sanitized = name[:available] + ext

        if sanitized != original:
            logger.info(f"FilenameSanitizer: Sanitizado '{original}' -> '{sanitized}'")
            return ValidationResult(
                status=ComparisonResult.DIFFERENT,
                confidence=1.0,
                message="Nombre sanitizado",
                details={
                    'original': original,
                    'sanitized': sanitized,
                    'changes_made': self._get_changes(original, sanitized),
                    'action': 'use_sanitized'
                }
            )

        return ValidationResult(
            status=ComparisonResult.IDENTICAL,
            confidence=1.0,
            message="Nombre de archivo válido",
            details={
                'filename': sanitized,
                'action': 'proceed'
            }
        )

    def _get_changes(self, original: str, sanitized: str) -> list:
        """Identifica cambios realizados."""
        changes = []
        invalid_chars = r'[<>:"|?*]'

        for char in invalid_chars:
            if char in original:
                changes.append(f"removed_invalid_char: {char}")

        if original.strip('. ') != sanitized.strip('. '):
            changes.append("trimmed_whitespace_or_dots")

        if len(original) > self.max_length:
            changes.append("truncated_to_max_length")

        return changes

    def is_safe(self, filename: str) -> bool:
        """Verifica si nombre de archivo es seguro."""
        result = self.validate_and_sanitize(filename)
        return result.status in [ComparisonResult.IDENTICAL, ComparisonResult.NEW]


def create_filename_sanitizer() -> FilenameSanitizer:
    """Factory function."""
    return FilenameSanitizer()


__all__ = ['FilenameSanitizer', 'create_filename_sanitizer']
__module_id__ = 10