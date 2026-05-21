"""
Queue Error Tooltip - Módulo 29
=================================
Log de eventos por fila con tooltip de errores de parsing.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, List, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class QueueErrorTooltip:
    """
    Muestra tooltip con el último error técnico específico de extracción de texto.
    """

    ERROR_SEVERITY = {
        'critical': {'color': '#dc2626', 'icon': '🔴', 'label': 'CRÍTICO'},
        'error': {'color': '#ef4444', 'icon': '🔴', 'label': 'ERROR'},
        'warning': {'color': '#f59e0b', 'icon': '⚠️', 'label': 'ADVERTENCIA'},
        'info': {'color': '#3b82f6', 'icon': 'ℹ️', 'label': 'INFO'},
        'success': {'color': '#22c55e', 'icon': '✅', 'label': 'ÉXITO'},
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._error_history: Dict[str, List[Dict]] = {}

    def add_error(self, item_id: str, error_data: Dict[str, Any]) -> None:
        """
        Añade un error al historial del ítem.
        
        Args:
            item_id: ID del ítem en cola
            error_data: Datos del error
        """
        if item_id not in self._error_history:
            self._error_history[item_id] = []

        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'severity': error_data.get('severity', 'info'),
            'stage': error_data.get('stage', 'unknown'),
            'message': error_data.get('message', ''),
            'details': error_data.get('details', {}),
            'retry_count': error_data.get('retry_count', 0),
        }

        self._error_history[item_id].append(error_entry)

        max_history = 10
        if len(self._error_history[item_id]) > max_history:
            self._error_history[item_id] = self._error_history[item_id][-max_history:]

    def get_latest_error(self, item_id: str) -> Optional[Dict]:
        """Retorna el último error del ítem."""
        history = self._error_history.get(item_id, [])
        return history[-1] if history else None

    def get_error_history(self, item_id: str) -> List[Dict]:
        """Retorna el historial de errores del ítem."""
        return self._error_history.get(item_id, [])

    def create_error_indicator(
        self,
        parent: tk.Widget,
        item_id: str
    ) -> Optional[tk.Label]:
        """
        Crea indicador visual de error.
        
        Args:
            parent: Widget padre
            item_id: ID del ítem
            
        Returns:
            Label con el indicador o None
        """
        latest_error = self.get_latest_error(item_id)

        if not latest_error:
            return None

        severity_config = self.ERROR_SEVERITY.get(
            latest_error['severity'],
            self.ERROR_SEVERITY['info']
        )

        indicator = tk.Label(
            parent,
            text=severity_config['icon'],
            font=('Segoe UI', 10),
            fg=severity_config['color'],
            cursor='hand2'
        )

        return indicator

    def create_error_tooltip_content(self, item_id: str) -> str:
        """
        Genera el contenido del tooltip de error.
        
        Args:
            item_id: ID del ítem
            
        Returns:
            String con el contenido formateado
        """
        history = self.get_error_history(item_id)

        if not history:
            return "✅ Sin errores"

        lines = ["📋 HISTORIAL DE ERRORES", ""]

        for entry in reversed(history[-5:]):
            severity = self.ERROR_SEVERITY.get(entry['severity'], self.ERROR_SEVERITY['info'])
            timestamp = entry['timestamp'][:19].replace('T', ' ')

            lines.append(f"{severity['icon']} [{timestamp}]")
            lines.append(f"   {entry['stage'].upper()}: {entry['message']}")

            if entry.get('retry_count', 0) > 0:
                lines.append(f"   ↳ Reintentos: {entry['retry_count']}")

            lines.append("")

        return "\n".join(lines)

    def has_errors(self, item_id: str) -> bool:
        """Verifica si el ítem tiene errores."""
        return item_id in self._error_history and len(self._error_history[item_id]) > 0

    def clear_errors(self, item_id: str) -> None:
        """Limpia el historial de errores del ítem."""
        if item_id in self._error_history:
            self._error_history[item_id] = []

    def get_error_count(self, item_id: str) -> int:
        """Retorna el número de errores del ítem."""
        return len(self._error_history.get(item_id, []))

    def get_all_items_with_errors(self) -> List[str]:
        """Retorna lista de IDs de ítems con errores."""
        return [
            item_id for item_id, errors in self._error_history.items()
            if len(errors) > 0
        ]