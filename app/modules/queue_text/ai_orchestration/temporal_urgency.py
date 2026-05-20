"""
Temporal Urgency Classifier - IA Módulo 12
==========================================
Detecta fechas límite y prioriza automáticamente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class TemporalUrgencyClassifier:
    """
    Detecta fechas límite en títulos/descripciones.
    """

    DATE_PATTERNS = [
        r'(\d{1,2}/\d{1,2}/\d{2,4})',
        r'(\d{4}-\d{2}-\d{2})',
        r'(hoy|mañana|esta semana|próximo mes)',
    ]

    def __init__(self):
        self._urgency_keywords = {
            'urgent': ['urgente', 'ahora', 'inmediato', 'hoy', 'deadline'],
            'high': ['esta semana', 'próximo', 'pronto'],
            'medium': ['próximo mes', 'próximamente'],
            'low': ['futuro', 'eventualmente']
        }

    def classify_urgency(self, item: Dict) -> Dict:
        """Clasifica urgencia del ítem."""
        title = item.get('title', '').lower()
        description = item.get('description', '').lower()

        for level, keywords in self._urgency_keywords.items():
            if any(k in title or k in description for k in keywords):
                return {'level': level, 'score': self._get_score(level)}

        return {'level': 'low', 'score': 0.2}

    def _get_score(self, level: str) -> float:
        scores = {'urgent': 1.0, 'high': 0.7, 'medium': 0.4, 'low': 0.2}
        return scores.get(level, 0.2)

    def extract_deadline(self, item: Dict) -> str:
        """Extrae fecha límite si existe."""
        text = f"{item.get('title', '')} {item.get('description', '')}"
        for pattern in self.DATE_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        return None