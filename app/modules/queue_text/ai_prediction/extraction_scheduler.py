"""
Best Extraction Time Finder - IA Módulo 5
===========================================
Sugiere mejor momento de extracción basado en historial de velocidad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, time
from collections import defaultdict

logger = logging.getLogger(__name__)


class BestExtractionTimeFinder:
    """
    Analiza historial de velocidad de red para sugerir horario óptimo.
    """

    def __init__(self):
        self._hourly_stats: Dict[int, List[float]] = defaultdict(list)

    def add_speed_sample(self, hour: int, speed_mbps: float) -> None:
        """Añade muestra de velocidad."""
        self._hourly_stats[hour].append(speed_mbps)

    def get_best_hours(self) -> List[int]:
        """Retorna las mejores horas para extracción."""
        if not self._hourly_stats:
            return [2, 3, 4, 5]

        hourly_avg = {}
        for hour, speeds in self._hourly_stats.items():
            hourly_avg[hour] = sum(speeds) / len(speeds)

        sorted_hours = sorted(hourly_avg.items(), key=lambda x: x[1], reverse=True)
        return [h[0] for h in sorted_hours[:4]]

    def suggest_next_slot(self) -> Dict:
        """Sugiere el próximo slot óptimo."""
        current_hour = datetime.now().hour
        best_hours = self.get_best_hours()

        for hour in best_hours:
            if hour > current_hour or hour < 6:
                return {
                    'hour': hour,
                    'reason': f"Mejor velocidad típica a las {hour}:00",
                    'eta_hours': hour - current_hour if hour > current_hour else 24 - current_hour + hour
                }

        return {
            'hour': best_hours[0] if best_hours else 2,
            'reason': "Fuera de horas pico",
            'eta_hours': 0
        }