"""
Strategic Value Analyzer - IA Módulo 21
========================================
Análisis de valor estratégico para transcripciones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Set

logger = logging.getLogger(__name__)


class StrategicValueAnalyzer:
    """Asigna score de relevancia basado en potencial para categorías KDP."""

    def __init__(self, user_categories: Set[str] = None):
        self._user_categories = user_categories or set()

    def analyze_value(self, item: Dict) -> Dict:
        """Analiza valor estratégico del ítem."""
        title = item.get('title', '').lower()
        description = item.get('description', '').lower()

        kdp_keywords = {
            'marketing': ['marketing', 'ventas', 'conversion', 'funnel'],
            'finanzas': ['inversion', 'cripto', 'renta', 'impuestos'],
            'tecnologia': ['programacion', 'python', 'ia', 'desarrollo'],
            'salud': ['ejercicio', 'nutricion', 'bienestar'],
            'educacion': ['curso', 'tutorial', 'aprendizaje']
        }

        scores = {}
        for cat, keywords in kdp_keywords.items():
            score = sum(1 for kw in keywords if kw in title or kw in description)
            if cat in self._user_categories:
                score *= 1.5
            scores[cat] = score

        max_score = max(scores.values()) if scores else 0
        primary_category = max(scores, key=scores.get) if max_score > 0 else 'general'

        return {
            'strategic_score': min(1.0, max_score / 5),
            'primary_category': primary_category,
            'is_strategic': max_score > 0,
            'potential': 'high' if max_score > 3 else 'medium' if max_score > 1 else 'low'
        }

    def set_user_categories(self, categories: Set[str]) -> None:
        """Establece categorías del usuario."""
        self._user_categories = categories