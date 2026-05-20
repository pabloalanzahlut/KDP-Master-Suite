"""
Redundancy Recommender - IA Módulo 18
======================================
Sugiere quitar duplicados conceptuales de bajo valor.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Set

logger = logging.getLogger(__name__)


class RedundancyRecommender:
    """Sugiere eliminación por redundancia conceptual."""

    def find_redundant(self, items: List[Dict]) -> List[Dict]:
        """Encuentra ítems redundantes."""
        seen_topics: Set[str] = set()
        redundant = []

        for item in items:
            topics = item.get('topics', [])
            key = '-'.join(sorted(topics[:2]))

            if key in seen_topics:
                redundant.append(item)
            else:
                seen_topics.add(key)

        return redundant

    def get_merge_suggestion(self, items: List[Dict]) -> List[Dict]:
        """Sugiere fusión de ítems similares."""
        suggestions = []
        seen: Dict[str, List] = {}

        for item in items:
            key = item.get('channel', 'unknown')
            if key not in seen:
                seen[key] = []
            seen[key].append(item)

        for channel, channel_items in seen.items():
            if len(channel_items) > 3:
                suggestions.append({
                    'type': 'merge',
                    'channel': channel,
                    'count': len(channel_items),
                    'items': channel_items
                })

        return suggestions