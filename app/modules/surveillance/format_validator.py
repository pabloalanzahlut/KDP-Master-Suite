"""
KDP_MASTER - Surveillance Module 19: Format Validator
=====================================================
Validador de Formato de Transcripción: Verifica que el archivo descargado 
sea texto válido antes de guardarlo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import re
import chardet
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class FormatStatus(Enum):
    VALID_TEXT = "valid_text"
    BINARY_DATA = "binary_data"
    EMPTY = "empty"
    TOO_LARGE = "too_large"
    INVALID_ENCODING = "invalid_encoding"
    UNKNOWN = "unknown"


@dataclass
class FormatValidationResult:
    status: FormatStatus
    is_valid: bool
    encoding: Optional[str]
    confidence: float
    size_bytes: int
    line_count: int
    char_count: int
    has_null_bytes: bool
    sample_text: Optional[str] = None
    error_message: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class FormatConfig:
    max_size_mb: float = 10.0
    min_size_bytes: int = 1
    allowed_encodings: List[str] = None
    binary_threshold: float = 0.3  # Ratio of non-text bytes to consider binary
    sample_size: int = 1024  # Bytes to sample for format detection
    require_printable: bool = True
    max_control_chars_ratio: float = 0.1  # Max ratio of control characters


class FormatValidator:
    """
    Validador de Formato de Transcripción
    Verifica que el contenido sea texto válido antes de procesarlo.
    """

    DEFAULT_CONFIG = FormatConfig(
        allowed_encodings=['utf-8', 'ascii', 'latin-1', 'cp1252']
    )

    def __init__(self, config: Optional[FormatConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        if self.config.allowed_encodings is None:
            self.config.allowed_encodings = ['utf-8', 'ascii']
        
        self._stats = {
            'total_validations': 0,
            'valid_text': 0,
            'binary_data': 0,
            'empty': 0,
            'too_large': 0,
            'invalid_encoding': 0
        }

    def validate_format(self, data: bytes) -> FormatValidationResult:
        """
        Valida el formato de los datos.

        Args:
            data: Bytes a validar

        Returns:
            FormatValidationResult con resultado de validación
        """
        self._stats['total_validations'] += 1
        
        # Check size
        size_bytes = len(data)
        if size_bytes == 0:
            self._stats['empty'] += 1
            return FormatValidationResult(
                status=FormatStatus.EMPTY,
                is_valid=False,
                encoding=None,
                confidence=0.0,
                size_bytes=0,
                line_count=0,
                char_count=0,
                has_null_bytes=False,
                error_message="Empty data"
            )
        
        max_size_bytes = int(self.config.max_size_mb * 1024 * 1024)
        if size_bytes > max_size_bytes:
            self._stats['too_large'] += 1
            return FormatValidationResult(
                status=FormatStatus.TOO_LARGE,
                is_valid=False,
                encoding=None,
                confidence=0.0,
                size_bytes=size_bytes,
                line_count=0,
                char_count=0,
                has_null_bytes=False,
                error_message=f"Data too large: {size_bytes} bytes (max: {max_size_bytes})"
            )
        
        # Check for null bytes
        has_null_bytes = b'\x00' in data
        
        # Detect encoding
        encoding_info = chardet.detect(data)
        encoding = encoding_info['encoding']
        confidence = encoding_info['confidence']
        
        # Try to decode with detected encoding
        try:
            if encoding:
                text = data.decode(encoding)
            else:
                # Try common encodings
                for enc in self.config.allowed_encodings:
                    try:
                        text = data.decode(enc)
                        encoding = enc
                        confidence = 0.8  # Assume good confidence if we succeed
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    # None of the allowed encodings worked
                    self._stats['invalid_encoding'] += 1
                    return FormatValidationResult(
                        status=FormatStatus.INVALID_ENCODING,
                        is_valid=False,
                        encoding=encoding,
                        confidence=confidence,
                        size_bytes=size_bytes,
                        line_count=0,
                        char_count=0,
                        has_null_bytes=has_null_bytes,
                        error_message=f"Unable to decode with allowed encodings: {self.config.allowed_encodings}"
                    )
        except Exception as e:
            self._stats['invalid_encoding'] += 1
            return FormatValidationResult(
                status=FormatStatus.INVALID_ENCODING,
                is_valid=False,
                encoding=encoding,
                confidence=confidence,
                size_bytes=size_bytes,
                line_count=0,
                char_count=0,
                has_null_bytes=has_null_bytes,
                error_message=str(e)
            )
        
        # Analyze text content
        line_count = text.count('\n') + (1 if text and not text.endswith('\n') else 0)
        char_count = len(text)
        
        # Check for binary content (high ratio of non-printable/control chars)
        if self.config.require_printable:
            printable_chars = sum(1 for c in text if c.isprintable() or c.isspace())
            control_chars = sum(1 for c in text if ord(c) < 32 and c not in ['\n', '\r', '\t'])
            
            printable_ratio = printable_chars / len(text) if text else 0
            control_ratio = control_chars / len(text) if text else 0
            
            # Check for excessive control characters (potential binary)
            if control_ratio > self.config.max_control_chars_ratio:
                self._stats['binary_data'] += 1
                return FormatValidationResult(
                    status=FormatStatus.BINARY_DATA,
                    is_valid=False,
                    encoding=encoding,
                    confidence=confidence,
                    size_bytes=size_bytes,
                    line_count=line_count,
                    char_count=char_count,
                    has_null_bytes=has_null_bytes,
                    sample_text=text[:100] + "..." if len(text) > 100 else text,
                    error_message=f"High ratio of control characters: {control_ratio:.2%}"
                )
            
            # Check if enough printable content
            if printable_ratio < 0.7:  # At least 70% printable
                self._stats['binary_data'] += 1
                return FormatValidationResult(
                    status=FormatStatus.BINARY_DATA,
                    is_valid=False,
                    encoding=encoding,
                    confidence=confidence,
                    size_bytes=size_bytes,
                    line_count=line_count,
                    char_count=char_count,
                    has_null_bytes=has_null_bytes,
                    sample_text=text[:100] + "..." if len(text) > 100 else text,
                    error_message=f"Low ratio of printable characters: {printable_ratio:.2%}"
                )
        
        # If we got here, it's valid text
        self._stats['valid_text'] += 1
        return FormatValidationResult(
            status=FormatStatus.VALID_TEXT,
            is_valid=True,
            encoding=encoding,
            confidence=confidence,
            size_bytes=size_bytes,
            line_count=line_count,
            char_count=char_count,
            has_null_bytes=has_null_bytes,
            sample_text=text[:200] + "..." if len(text) > 200 else text
        )

    def validate_file(self, file_path: str) -> FormatValidationResult:
        """
        Valida el formato de un archivo.

        Args:
            file_path: Ruta al archivo a validar

        Returns:
            FormatValidationResult
        """
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            return self.validate_format(data)
        except Exception as e:
            return FormatValidationResult(
                status=FormatStatus.UNKNOWN,
                is_valid=False,
                encoding=None,
                confidence=0.0,
                size_bytes=0,
                line_count=0,
                char_count=0,
                has_null_bytes=False,
                error_message=f"Error reading file: {e}"
            )

    def is_valid_text(self, data: bytes) -> bool:
        """
        Verificación rápida si los datos son texto válido.

        Args:
            data: Bytes a verificar

        Returns:
            True si es texto válido
        """
        result = self.validate_format(data)
        return result.is_valid

    def get_stats(self) -> Dict:
        """Obtiene estadísticas del validador."""
        total = self._stats['total_validations']
        return {
            **self._stats,
            'valid_text_rate': self._stats['valid_text'] / total if total > 0 else 0,
            'binary_data_rate': self._stats['binary_data'] / total if total > 0 else 0,
            'empty_rate': self._stats['empty'] / total if total > 0 else 0,
            'too_large_rate': self._stats['too_large'] / total if total > 0 else 0,
            'invalid_encoding_rate': self._stats['invalid_encoding'] / total if total > 0 else 0
        }

    def reset_stats(self) -> None:
        """Resetea las estadísticas."""
        self._stats = {
            'total_validations': 0,
            'valid_text': 0,
            'binary_data': 0,
            'empty': 0,
            'too_large': 0,
            'invalid_encoding': 0
        }


def create_format_validator(config: Optional[FormatConfig] = None) -> FormatValidator:
    """Factory function para crear FormatValidator."""
    return FormatValidator(config=config)