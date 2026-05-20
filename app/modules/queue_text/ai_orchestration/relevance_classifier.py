"""
Relevance Priority Classifier - IA Módulo 15
===========================================
Asigna urgencia según alineación con categorías KDP.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Set

logger = logging.getLogger(__name__)


class RelevancePriorityClassifier:
    """
    Asigna urgencia basada en alineación con 18 categorías KDP.
    """

    KDP_CATEGORIES = {
        'marketing': ['marketing', 'ventas', 'publicidad', 'negocios'],
        'finanzas': ['inversión', 'crypto', 'bolsa', 'dinero', 'fiscalidad'],
        'tecnologia': ['programación', 'desarrollo', 'software', 'ia'],
        'salud': ['ejercicio', 'dieta', 'bienestar', 'salud'],
        'educacion': ['curso', 'tutorial', 'aprendizaje', 'educación'],
    }

    def __init__(self, user_categories: Set[str] = None):
        self._user_categories = user_categories or set(self.KDP_CATEGORIES.keys())

    def classify_relevance(self, item: Dict) -> Dict:
        """Clasifica relevancia del ítem."""
        title = item.get('title', '').lower()
        category_scores = {}

        for cat, keywords in self.KDP_CATEGORIES.items():
            score = sum(1 for kw in keywords if kw in title)
            if cat in self._user_categories:
                score *= 1.5
            category_scores[cat] = score

        max_score = max(category_scores.values()) if category_scores else 0

        return {
            'category': max(category_scores, key=category_scores.get) if max_score > 0 else 'general',
            'score': min(1.0, max_score / 3),
            'is_relevant': max_score > 0
        }

    def set_user_categories(self, categories: Set[str]) -> None:
        """Establece categorías prioritarias del usuario."""
        self._user_categories = categories