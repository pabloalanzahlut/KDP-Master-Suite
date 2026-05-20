"""
URL Length Validator - Módulo 39
=================================
Validación de longitud de URL para parsing de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Optional, Tuple, Dict
import logging
import re

logger = logging.getLogger(__name__)


class URLLengthValidator:
    """
    Valida longitud de URLs y alerta si superan caracteres estándar.
    """

    MAX_STANDARD_LENGTH = 2048
    MAX_RECOMMENDED_LENGTH = 1500

    def __init__(self):
        self._validation_enabled = True

    def validate_url(self, url: str) -> Tuple[bool, Optional[str]]:
        """
        Valida la longitud de la URL.
        
        Args:
            url: URL a validar
            
        Returns:
            (is_valid, warning_message)
        """
        if not self._validation_enabled:
            return True, None

        url_length = len(url)

        if url_length > self.MAX_STANDARD_LENGTH:
            return False, f"URL excede {self.MAX_STANDARD_LENGTH} caracteres"

        if url_length > self.MAX_RECOMMENDED_LENGTH:
            return True, f"URL larga ({url_length} chars). Considera acortar."

        if not self._is_valid_url_format(url):
            return False, "Formato de URL inválido"

        return True, None

    def _is_valid_url_format(self, url: str) -> bool:
        """Verifica formato básico de URL."""
        url_pattern = re.compile(
            r'^https?://'
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
            r'localhost|'
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
            r'(?::\d+)?'
            r'(?:/?|[/?]\S+)$',
            re.IGNORECASE
        )
        return bool(url_pattern.match(url))

    def create_validation_indicator(
        self,
        parent: tk.Widget,
        url: str
    ) -> Optional[tk.Label]:
        """
        Crea indicador visual de validación.
        
        Args:
            parent: Widget padre
            url: URL a validar
            
        Returns:
            Label con indicador o None
        """
        is_valid, warning = self.validate_url(url)

        if is_valid and not warning:
            return None

        color = '#ef4444' if not is_valid else '#f59e0b'
        icon = '❌' if not is_valid else '⚠️'
        message = warning or 'URL inválida'

        label = tk.Label(
            parent,
            text=f"{icon} {message}",
            font=('Segoe UI', 8),
            fg=color,
            bg='transparent'
        )

        return label

    def get_url_length_info(self, url: str) -> Dict[str, any]:
        """Retorna información de longitud."""
        length = len(url)
        return {
            'length': length,
            'is_valid': length <= self.MAX_STANDARD_LENGTH,
            'is_recommended': length <= self.MAX_RECOMMENDED_LENGTH,
            'over_by': max(0, length - self.MAX_STANDARD_LENGTH),
            'recommended_over': max(0, length - self.MAX_RECOMMENDED_LENGTH)
        }

    def enable(self) -> None:
        """Habilita validación."""
        self._validation_enabled = True

    def disable(self) -> None:
        """Deshabilita validación."""
        self._validation_enabled = False