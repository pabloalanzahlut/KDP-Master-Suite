"""
Encoding Validator - Módulo 8
=============================
Validador de encoding consistente.
Verifica que encoding sea compatible con el existente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
try:
    import chardet
except ImportError:
    chardet = None
from typing import Optional, Dict, Any
from . import ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class EncodingValidator:
    """
    Validador de encoding de archivos.
    Asegura consistencia UTF-8 para evitar problemas de codificación.
    """

    def __init__(self):
        self.preferred_encoding = 'utf-8'

    def validate(
        self,
        file_path: str,
        reference_encoding: Optional[str] = None
    ) -> ValidationResult:
        """
        Valida encoding del archivo.

        Args:
            file_path: Ruta del archivo
            reference_encoding: Encoding de referencia esperado

        Returns:
            ValidationResult con resultado de validación
        """
        if not os.path.exists(file_path):
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Archivo no encontrado",
                details={'file_path': file_path}
            )

        try:
            detected = self._detect_encoding(file_path)
            if not detected:
                return ValidationResult(
                    status=ComparisonResult.ERROR,
                    confidence=0.0,
                    message="No se pudo detectar encoding",
                    details={'file_path': file_path}
                )

            if reference_encoding:
                if detected.lower() == reference_encoding.lower():
                    return ValidationResult(
                        status=ComparisonResult.IDENTICAL,
                        confidence=1.0,
                        message="Encoding coincide con referencia",
                        details={
                            'detected_encoding': detected,
                            'reference_encoding': reference_encoding,
                            'action': 'proceed'
                        }
                    )
                else:
                    return ValidationResult(
                        status=ComparisonResult.DIFFERENT,
                        confidence=0.95,
                        message="Encoding diferente al esperado",
                        details={
                            'detected_encoding': detected,
                            'reference_encoding': reference_encoding,
                            'action': 'convert_encoding'
                        }
                    )

            if detected.lower() in ['utf-8', 'utf8']:
                return ValidationResult(
                    status=ComparisonResult.IDENTICAL,
                    confidence=1.0,
                    message="Encoding UTF-8 válido",
                    details={
                        'detected_encoding': detected,
                        'action': 'proceed'
                    }
                )

            return ValidationResult(
                status=ComparisonResult.DIFFERENT,
                confidence=0.80,
                message=f"Encoding no estándar: {detected}",
                details={
                    'detected_encoding': detected,
                    'recommended_encoding': self.preferred_encoding,
                    'action': 'convert_to_utf8'
                }
            )

        except Exception as e:
            logger.error(f"EncodingValidator: Error: {e}")
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message=f"Error validando encoding: {str(e)}",
                details={'file_path': file_path, 'error': str(e)}
            )

    def _detect_encoding(self, file_path: str) -> Optional[str]:
        """Detecta encoding del archivo."""
        try:
            with open(file_path, 'rb') as f:
                raw_data = f.read()
            result = chardet.detect(raw_data)
            return result.get('encoding') if result.get('confidence', 0) > 0.7 else None
        except Exception as e:
            logger.warning(f"Error detectando encoding: {e}")
            return None

    def convert_to_utf8(self, file_path: str) -> bool:
        """Convierte archivo a UTF-8."""
        try:
            with open(file_path, 'r', encoding=self._detect_encoding(file_path) or 'latin-1') as f:
                content = f.read()

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            logger.info(f"EncodingValidator: Convertido a UTF-8: {file_path}")
            return True
        except Exception as e:
            logger.error(f"EncodingValidator: Error convirtiendo: {e}")
            return False


def create_encoding_validator() -> EncodingValidator:
    """Factory function."""
    return EncodingValidator()


__all__ = ['EncodingValidator', 'create_encoding_validator']
__module_id__ = 8