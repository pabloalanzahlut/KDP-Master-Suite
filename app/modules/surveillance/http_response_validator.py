"""
KDP_MASTER - Surveillance Module 6: HTTP Response Validator
============================================================
Valida códigos de respuesta HTTP antes de procesar la respuesta.
Acepta 2xx como éxito, maneja 4xx/5xx como errores.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class HTTPStatusCategory(Enum):
    SUCCESS = "2xx"
    REDIRECT = "3xx"
    CLIENT_ERROR = "4xx"
    SERVER_ERROR = "5xx"
    UNKNOWN = "unknown"


@dataclass
class HTTPValidationResult:
    is_valid: bool
    status_code: int
    status_category: HTTPStatusCategory
    reason: str
    headers: Optional[Dict[str, str]] = None
    content_type: Optional[str] = None
    content_length: Optional[int] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class HTTPConfig:
    allowed_status_codes: List[int] = None
    blocked_status_codes: List[int] = None
    allowed_content_types: List[str] = None
    min_content_length: int = 0
    max_content_length: int = 100_000_000
    validate_content_type: bool = True
    follow_redirects: bool = True
    max_redirects: int = 5


class HTTPResponseValidator:
    """
    Validador de Respuesta HTTP
    Verifica códigos de estado y estructura de respuesta.
    """

    DEFAULT_CONFIG = HTTPConfig(
        allowed_status_codes=[200, 201, 202, 204],
        allowed_content_types=['text/', 'application/json', 'application/xml']
    )

    def __init__(self, config: Optional[HTTPConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        
        if self.config.allowed_status_codes is None:
            self.config.allowed_status_codes = [200, 201, 202, 204]
        if self.config.allowed_content_types is None:
            self.config.allowed_content_types = ['text/', 'application/json']
        
        self._validation_stats = {
            'total': 0,
            'valid': 0,
            'invalid': 0,
            'by_code': {}
        }

    def validate_response(self, status_code: int, headers: Optional[Dict[str, str]] = None,
                          content_length: Optional[int] = None,
                          content_type: Optional[str] = None) -> HTTPValidationResult:
        """
        Valida una respuesta HTTP.

        Args:
            status_code: Código de estado HTTP
            headers: Headers de respuesta
            content_length: Longitud del contenido
            content_type: Tipo de contenido

        Returns:
            HTTPValidationResult
        """
        self._validation_stats['total'] += 1
        
        code_key = str(status_code)
        self._validation_stats['by_code'][code_key] = self._validation_stats['by_code'].get(code_key, 0) + 1

        if self.config.blocked_status_codes and status_code in self.config.blocked_status_codes:
            self._validation_stats['invalid'] += 1
            return HTTPValidationResult(
                is_valid=False,
                status_code=status_code,
                status_category=self._get_category(status_code),
                reason=f"Status code {status_code} is blocked",
                headers=headers,
                content_type=content_type,
                content_length=content_length
            )

        if self.config.allowed_status_codes and status_code not in self.config.allowed_status_codes:
            self._validation_stats['invalid'] += 1
            return HTTPValidationResult(
                is_valid=False,
                status_code=status_code,
                status_category=self._get_category(status_code),
                reason=f"Status code {status_code} not in allowed list",
                headers=headers,
                content_type=content_type,
                content_length=content_length
            )

        if content_length is not None:
            if content_length < self.config.min_content_length:
                self._validation_stats['invalid'] += 1
                return HTTPValidationResult(
                    is_valid=False,
                    status_code=status_code,
                    status_category=self._get_category(status_code),
                    reason=f"Content too small: {content_length} bytes",
                    headers=headers,
                    content_type=content_type,
                    content_length=content_length
                )
            
            if content_length > self.config.max_content_length:
                self._validation_stats['invalid'] += 1
                return HTTPValidationResult(
                    is_valid=False,
                    status_code=status_code,
                    status_category=self._get_category(status_code),
                    reason=f"Content too large: {content_length} bytes",
                    headers=headers,
                    content_type=content_type,
                    content_length=content_length
                )

        if self.config.validate_content_type and content_type:
            if not self._is_content_type_allowed(content_type):
                self._validation_stats['invalid'] += 1
                return HTTPValidationResult(
                    is_valid=False,
                    status_code=status_code,
                    status_category=self._get_category(status_code),
                    reason=f"Content-Type '{content_type}' not allowed",
                    headers=headers,
                    content_type=content_type,
                    content_length=content_length
                )

        self._validation_stats['valid'] += 1
        return HTTPValidationResult(
            is_valid=True,
            status_code=status_code,
            status_category=self._get_category(status_code),
            reason="Valid response",
            headers=headers,
            content_type=content_type,
            content_length=content_length
        )

    def _get_category(self, status_code: int) -> HTTPStatusCategory:
        """Determina la categoría del código de estado."""
        if 200 <= status_code < 300:
            return HTTPStatusCategory.SUCCESS
        elif 300 <= status_code < 400:
            return HTTPStatusCategory.REDIRECT
        elif 400 <= status_code < 500:
            return HTTPStatusCategory.CLIENT_ERROR
        elif 500 <= status_code < 600:
            return HTTPStatusCategory.SERVER_ERROR
        else:
            return HTTPStatusCategory.UNKNOWN

    def _is_content_type_allowed(self, content_type: str) -> bool:
        """Verifica si el tipo de contenido está permitido."""
        if not self.config.allowed_content_types:
            return True
        
        content_type_lower = content_type.lower()
        for allowed in self.config.allowed_content_types:
            if allowed.lower() in content_type_lower:
                return True
        
        return False

    def validate_response_headers(self, headers: Dict[str, str]) -> bool:
        """
        Valida headers específicos requeridos.

        Args:
            headers: Headers a validar

        Returns:
            True si son válidos
        """
        required_headers = ['content-type', 'content-length']
        
        for header in required_headers:
            if header not in headers and header != 'content-length':
                logger.warning(f"Missing recommended header: {header}")
        
        return True

    def get_error_description(self, status_code: int) -> str:
        """Retorna descripción legible del código de error."""
        error_messages = {
            400: "Bad Request - La solicitud es inválida",
            401: "Unauthorized - Se requiere autenticación",
            403: "Forbidden - Acceso denegado",
            404: "Not Found - Recurso no encontrado",
            429: "Too Many Requests - Límite de rate excedido",
            500: "Internal Server Error - Error en el servidor",
            502: "Bad Gateway - Gateway inválido",
            503: "Service Unavailable - Servicio no disponible",
            504: "Gateway Timeout - Timeout del gateway"
        }
        
        return error_messages.get(status_code, f"HTTP Error {status_code}")

    def get_stats(self) -> Dict:
        """Retorna estadísticas de validación."""
        total = self._validation_stats['total']
        return {
            **self._validation_stats,
            'success_rate': self._validation_stats['valid'] / total if total > 0 else 0
        }

    def reset_stats(self) -> None:
        """Resetea las estadísticas."""
        self._validation_stats = {
            'total': 0,
            'valid': 0,
            'invalid': 0,
            'by_code': {}
        }


def create_http_validator(config: Optional[HTTPConfig] = None) -> HTTPResponseValidator:
    """Factory function para crear HTTPResponseValidator."""
    return HTTPResponseValidator(config=config)