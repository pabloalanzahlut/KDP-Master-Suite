"""
Subtitle Format Change Alert - IA Módulo 36
============================================
Alerta si un canal cambia formato de subtítulos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class SubtitleFormatChangeAlert:
    """Detecta cambios súbitos de formato VTT→SRT."""

    def __init__(self):
        self._format_history: Dict[str, str] = {}

    def check_format_change(self, channel: str, new_format: str) -> Dict:
        """Verifica si hubo cambio de formato."""
        previous_format = self._format_history.get(channel)

        if previous_format and previous_format != new_format:
            return {
                'changed': True,
                'previous': previous_format,
                'current': new_format,
                'alert': f"Formato cambiado de {previous_format} a {new_format}",
                'action_required': True
            }

        self._format_history[channel] = new_format
        return {'changed': False, 'action_required': False}

    def get_format_history(self) -> Dict:
        """Retorna historial de formatos."""
        return self._format_history.copy()