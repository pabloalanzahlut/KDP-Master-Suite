"""
Text Memory Optimizer - IA Módulo 2
===================================
Advierte si la cola actual excederá RAM disponible durante chunking.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import psutil
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class TextMemoryOptimizer:
    """
    Monitor de memoria RAM para el proceso de chunking.
    """

    def __init__(self, warning_threshold: float = 0.8, critical_threshold: float = 0.9):
        self.warning_threshold = warning_threshold
        self.critical_threshold = critical_threshold
        self._chunk_memory_estimate = 50 * 1024 * 1024

    def get_current_memory_usage(self) -> Dict:
        """Retorna uso actual de memoria."""
        process = psutil.Process()
        mem_info = process.memory_info()

        total_mem = psutil.virtual_memory()

        return {
            'rss_mb': mem_info.rss / (1024 * 1024),
            'vms_mb': mem_info.vms / (1024 * 1024),
            'percent': process.memory_percent(),
            'total_available_mb': total_mem.available / (1024 * 1024),
            'total_percent': total_mem.percent
        }

    def estimate_chunk_memory(self, word_count: int) -> int:
        """Estima memoria necesaria para chunking."""
        return int(word_count * 500)

    def check_queue_memory(self, items: List[Dict]) -> Dict:
        """
        Verifica si la cola excederá RAM disponible.
        
        Args:
            items: Lista de ítems en cola
            
        Returns:
            Dict con advertencia y detalles
        """
        current_mem = self.get_current_memory_usage()
        available_mb = current_mem['total_available_mb']

        total_needed = sum(
            self.estimate_chunk_memory(item.get('word_count', 0))
            for item in items
        ) / (1024 * 1024)

        used_percent = (total_needed + current_mem['rss_mb']) / (current_mem['rss_mb'] + available_mb)

        if used_percent >= self.critical_threshold:
            status = 'critical'
            message = f"CRÍTICO: Cola ocupará {total_needed:.0f}MB (disponible {available_mb:.0f}MB)"
        elif used_percent >= self.warning_threshold:
            status = 'warning'
            message = f"Advertencia: Cola ocupará {total_needed:.0f}MB (disponible {available_mb:.0f}MB)"
        else:
            status = 'ok'
            message = f"Memoria OK: {total_needed:.0f}MB de {available_mb:.0f}MB disponibles"

        return {
            'status': status,
            'message': message,
            'needed_mb': total_needed,
            'available_mb': available_mb,
            'percent_used': used_percent * 100
        }

    def suggest_batch_size(self, available_mb: float) -> int:
        """Sugiere tamaño de lote óptimo."""
        mem_per_item = self._chunk_memory_estimate / (1024 * 1024)
        return min(50, int(available_mb / mem_per_item * 0.7))