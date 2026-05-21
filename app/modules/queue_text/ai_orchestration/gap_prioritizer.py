"""
Knowledge Gap Prioritizer - IA Módulo 11
========================================
Auto-priorización por huecos de conocimiento en KB local.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Set

logger = logging.getLogger(__name__)


class KnowledgeGapPrioritizer:
    """
    Reordena cola colocando contenido que rellena lagunas en KB.
    """

    def __init__(self):
        self._known_topics: Set[str] = set()

    def set_known_topics(self, topics: Set[str]) -> None:
        """Establece temas conocidos en la KB."""
        self._known_topics = topics

    def prioritize(self, items: List[Dict]) -> List[Dict]:
        """
        Prioriza ítems que cubren temas desconocidos.
        
        Args:
            items: Lista de ítems de cola
            
        Returns:
            Lista reordenada
        """
        scored_items = []

        for item in items:
            topics = item.get('topics', [])
            unknown_count = sum(1 for t in topics if t not in self._known_topics)
            score = unknown_count / max(1, len(topics))
            scored_items.append((score, item))

        scored_items.sort(key=lambda x: x[0], reverse=True)
        return [item for _, item in scored_items]

    def add_known_topic(self, topic: str) -> None:
        """Añade tema conocido."""
        self._known_topics.add(topic)