"""
Módulos IA P4-31: Programación Inteligente de Descarga
Sugiere cuándo baixar basándose en uso de PC.
"""
import logging
from typing import Dict, Optional, List
from dataclasses import dataclass
from datetime import datetime, time

logger = logging.getLogger(__name__)


@dataclass
class ScheduleRecommendation:
    """Recomendación de horario para descarga."""
    recommended_time: str
    confidence: float
    reason: str
    estimated_duration_hours: float


class SmartScheduler:
    """Scheduler inteligente de descargas."""

    OFF_PEAK_HOURS = [
        (0, 6, "Madrugada - PC probablemente inactivo"),
        (12, 14, "Hora del almuerzo - menor uso"),
        (19, 22, "Noche temprana - uso moderado")
    ]

    PEAK_HOURS = [
        (9, 12, "Mañana - trabajo activo"),
        (14, 18, "Tarde - horario laboral"),
        (22, 24, "Noche tardía")
    ]

    def __init__(self):
        self._schedule_count = 0

    def recommend_schedule(
        self,
        estimated_duration_minutes: int,
        user_activity_pattern: Optional[Dict] = None
    ) -> ScheduleRecommendation:
        """
        P4-31: Recomienda horario óptimo para descarga.
        Args:
            estimated_duration_minutes: Duración estimada en minutos
            user_activity_pattern: Patrón de actividad del usuario
        Returns:
            ScheduleRecommendation
        """
        self._schedule_count += 1

        current_hour = datetime.now().hour
        duration_hours = estimated_duration_minutes / 60

        best_window = None
        best_score = 0

        for start, end, reason in self.OFF_PEAK_HOURS:
            if start <= current_hour < end:
                score = 1.0
            elif current_hour < start:
                score = 0.7
            else:
                score = 0.3

            if score > best_score:
                best_score = score
                best_window = (start, end, reason)

        if not best_window:
            best_window = (0, 6, "Madrugada - siguiente oportunidad")
            best_score = 0.5

        return ScheduleRecommendation(
            recommended_time=f"{best_window[0]:02d}:00 - {best_window[1]:02d}:00",
            confidence=round(best_score, 2),
            reason=best_window[2],
            estimated_duration_hours=round(duration_hours, 1)
        )

    def is_good_time_to_download(self) -> bool:
        """Verifica si es buen momento para descargar."""
        hour = datetime.now().hour

        for start, end, _ in self.OFF_PEAK_HOURS:
            if start <= hour < end:
                return True

        return False

    def get_next_available_window(self) -> Dict:
        """Obtiene la próxima ventana disponible."""
        current_hour = datetime.now().hour

        for start, end, reason in self.OFF_PEAK_HOURS:
            if start > current_hour:
                return {
                    'start': start,
                    'end': end,
                    'reason': reason,
                    'waiting_hours': start - current_hour
                }

        next_day = self.OFF_PEAK_HOURS[0]
        return {
            'start': next_day[0],
            'end': next_day[1],
            'reason': next_day[2],
            'waiting_hours': (24 - current_hour) + next_day[0]
        }


def create_smart_scheduler() -> SmartScheduler:
    return SmartScheduler()


_global_scheduler: Optional[SmartScheduler] = None


def get_smart_scheduler() -> SmartScheduler:
    global _global_scheduler
    if _global_scheduler is None:
        _global_scheduler = create_smart_scheduler()
    return _global_scheduler