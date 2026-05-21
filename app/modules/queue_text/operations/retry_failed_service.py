"""
Retry Failed Service - Módulo 33
=================================
Botón "Reintentar Solo Fallidos" para extracción de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import List, Dict, Callable, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class RetryFailedService:
    """
    Servicio para reintentar únicamente ítems con error de parsing/CC.
    """

    def __init__(self):
        self._retry_history: Dict[str, int] = {}
        self._max_retries = 3

    def get_failed_items(self, items: List[Dict]) -> List[Dict]:
        """
        Filtra solo los ítems fallidos.
        
        Args:
            items: Lista de ítems de cola
            
        Returns:
            Lista de ítems fallidos
        """
        failed = []

        for item in items:
            status = item.get('status', '')
            if status in ['failed', 'error', 'timeout', 'rate_limit']:
                retry_count = self._retry_history.get(item.get('id', ''), 0)
                if retry_count < self._max_retries:
                    failed.append(item)

        logger.info(f"Found {len(failed)} failed items to retry")
        return failed

    def retry_item(self, item_id: str) -> bool:
        """
        Registra un reintento para el ítem.
        
        Args:
            item_id: ID del ítem
            
        Returns:
            True si se puede reintentar
        """
        current = self._retry_history.get(item_id, 0)

        if current >= self._max_retries:
            logger.warning(f"Item {item_id} exceeded max retries")
            return False

        self._retry_history[item_id] = current + 1
        logger.info(f"Retry {current + 1}/{self._max_retries} for item {item_id}")
        return True

    def reset_retry_count(self, item_id: str) -> None:
        """Resetea el contador de reintentos."""
        self._retry_history[item_id] = 0

    def get_retry_count(self, item_id: str) -> int:
        """Retorna el número de reintentos."""
        return self._retry_history.get(item_id, 0)

    def can_retry(self, item_id: str) -> bool:
        """Verifica si el ítem puede reintentarse."""
        return self._retry_history.get(item_id, 0) < self._max_retries