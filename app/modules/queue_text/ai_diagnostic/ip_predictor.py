"""
IP Collision Predictor - IA Módulo 32
=====================================
Predice colisión de IP para fetching de subtítulos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from datetime import datetime, timedelta
from collections import deque

logger = logging.getLogger(__name__)


class IPCollisionPredictor:
    """Analiza frecuencia de solicitudes para evitar baneos."""

    def __init__(self, max_requests_per_minute: int = 30):
        self.max_requests_per_minute = max_requests_per_minute
        self._request_times: deque = deque(maxlen=1000)

    def record_request(self) -> None:
        """Registra una solicitud."""
        self._request_times.append(datetime.now())

    def predict_collision_risk(self) -> Dict:
        """Predice riesgo de colisión de IP."""
        now = datetime.now()
        recent = [t for t in self._request_times if (now - t) < timedelta(minutes=1)]

        rate = len(recent) / 60
        risk = rate / self.max_requests_per_minute

        return {
            'requests_per_minute': len(recent),
            'risk_level': 'high' if risk > 0.8 else 'medium' if risk > 0.5 else 'low',
            'collision_probability': risk,
            'recommendation': 'pause' if risk > 0.8 else 'slow' if risk > 0.5 else 'continue'
        }

    def suggest_pause_duration(self) -> int:
        """Sugiere duración de pausa."""
        prediction = self.predict_collision_risk()
        if prediction['risk_level'] == 'high':
            return 60
        elif prediction['risk_level'] == 'medium':
            return 30
        return 0