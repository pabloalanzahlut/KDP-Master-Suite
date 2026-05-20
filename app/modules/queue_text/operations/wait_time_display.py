"""
Queue Wait Time Display - Módulo 38
====================================
Tiempo de espera en cola para pipeline de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Dict, Optional, List
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class QueueWaitTimeDisplay:
    """
    Muestra cuánto tiempo lleva un ítem esperando su turno.
    """

    def __init__(self, parent: tk.Widget):
        self.parent = parent

    def format_wait_time(self, queued_at: str) -> str:
        """
        Formatea el tiempo de espera.
        
        Args:
            queued_at: Timestamp ISO del momento encolado
            
        Returns:
            String formateado (ej: "5m", "2h", "1d")
        """
        try:
            queued_dt = datetime.fromisoformat(queued_at.replace('Z', '+00:00'))
            now = datetime.now(queued_dt.tzinfo)
            wait = now - queued_dt

            if wait < timedelta(minutes=1):
                return "<1m"
            elif wait < timedelta(hours=1):
                minutes = int(wait.total_seconds() / 60)
                return f"{minutes}m"
            elif wait < timedelta(days=1):
                hours = int(wait.total_seconds() / 3600)
                return f"{hours}h"
            else:
                days = wait.days
                return f"{days}d"

        except Exception as e:
            logger.warning(f"Format wait time error: {e}")
            return "?"

    def create_wait_time_label(
        self,
        parent: tk.Widget,
        queued_at: str,
        size: int = 8
    ) -> tk.Label:
        """
        Crea label con tiempo de espera.
        
        Args:
            parent: Widget padre
            queued_at: Timestamp de cuando se encoló
            size: Tamaño de fuente
            
        Returns:
            Label de tkinter
        """
        wait_time = self.format_wait_time(queued_at)
        color = self._get_color_for_wait(wait_time)

        label = tk.Label(
            parent,
            text=wait_time,
            font=('Segoe UI', size),
            fg=color,
            bg='transparent'
        )

        return label

    def _get_color_for_wait(self, wait_time: str) -> str:
        """Retorna color según tiempo de espera."""
        if wait_time.endswith('d'):
            return '#ef4444'
        elif wait_time.endswith('h'):
            return '#f59e0b'
        elif wait_time.endswith('m'):
            return '#10b981'
        return '#94a3b8'

    def get_total_wait_time(self, items: List[Dict]) -> str:
        """Retorna tiempo total de espera."""
        if not items:
            return "0m"

        now = datetime.now()
        total_seconds = 0

        for item in items:
            queued_at = item.get('queued_at', '')
            if queued_at:
                try:
                    queued_dt = datetime.fromisoformat(queued_at.replace('Z', '+00:00'))
                    total_seconds += (now - queued_dt).total_seconds()
                except:
                    pass

        avg_seconds = total_seconds / len(items) if items else 0

        if avg_seconds < 60:
            return f"{int(avg_seconds)}s"
        elif avg_seconds < 3600:
            return f"{int(avg_seconds/60)}m"
        else:
            return f"{int(avg_seconds/3600)}h"