"""
Cognitive Noise Filter - IA Módulo 23
======================================
Filtro de ruido cognitivo para transcripciones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict

logger = logging.getLogger(__name__)


class CognitiveNoiseFilter:
    """Marca textos como clickbait o bajo contenido informativo."""

    CLICKBAIT_PATTERNS = [
        r'no vas a creer',
        r'Increíble',
        r'esto cambió todo',
        r'secreto revelado',
        r'haz esto ahora',
        r'100%',
        r'garantizado'
    ]

    LOW_VALUE_PATTERNS = [
        r'suscribete',
        r'dale like',
        r'comenta',
        r'sigueme',
        r'gracias por ver'
    ]

    def analyze(self, text: str) -> Dict:
        """Analiza si el texto es ruido cognitivo."""
        text_lower = text.lower()

        clickbait_score = sum(1 for p in self.CLICKBAIT_PATTERNS if re.search(p, text_lower))
        low_value_score = sum(1 for p in self.LOW_VALUE_PATTERNS if p in text_lower)

        is_clickbait = clickbait_score >= 2
        is_low_value = low_value_score >= 3

        return {
            'is_noise': is_clickbait or is_low_value,
            'is_clickbait': is_clickbait,
            'clickbait_score': clickbait_score,
            'low_value_score': low_value_score,
            'confidence': min(1.0, (clickbait_score + low_value_score) / 5)
        }