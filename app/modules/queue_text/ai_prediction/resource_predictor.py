"""
Text Resource Predictor - IA Módulo 4
======================================
Estima RAM/CPU/tiempo específico para cada transcripción.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, Optional
from datetime import timedelta

logger = logging.getLogger(__name__)


class TextResourcePredictor:
    """
    Predice recursos necesarios por ítem de texto.
    """

    BASE_RAM_MB = 50
    RAM_PER_1K_WORDS = 30
    BASE_CPU_PERCENT = 5
    CPU_PER_1K_WORDS = 2

    def __init__(self):
        self._history: Dict = {}

    def predict_resources(self, item: Dict) -> Dict:
        """
        Predice recursos para el ítem.
        
        Args:
            item: Datos del ítem
            
        Returns:
            Dict con predicción de recursos
        """
        word_count = item.get('word_count', 0)
        complexity = item.get('complexity', 'medium')

        ram_mb = self.BASE_RAM_MB + (word_count / 1000) * self.RAM_PER_1K_WORDS
        cpu_percent = self.BASE_CPU_PERCENT + (word_count / 1000) * self.CPU_PER_1K_WORDS

        if complexity == 'high':
            ram_mb *= 1.5
            cpu_percent *= 1.3
        elif complexity == 'low':
            ram_mb *= 0.8
            cpu_percent *= 0.8

        return {
            'ram_mb': int(ram_mb),
            'cpu_percent': round(cpu_percent, 1),
            'estimated_time_seconds': int(word_count * 0.05),
            'complexity': complexity
        }

    def update_from_completion(self, item_id: str, actual: Dict) -> None:
        """Actualiza con datos reales para mejorar predicciones."""
        self._history[item_id] = actual

    def get_average_resources(self) -> Dict:
        """Retorna promedios históricos."""
        if not self._history:
            return {'ram_mb': 50, 'cpu_percent': 10, 'time': 60}

        total_ram = sum(h['ram_mb'] for h in self._history.values())
        total_cpu = sum(h['cpu_percent'] for h in self._history.values())
        total_time = sum(h.get('time', 60) for h in self._history.values())

        count = len(self._history)
        return {
            'ram_mb': int(total_ram / count),
            'cpu_percent': round(total_cpu / count, 1),
            'time': int(total_time / count)
        }