"""
Short Text Merger - IA Módulo 30
================================
Sugiere merge de transcripciones cortas del mismo tema.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class ShortTextMerger:
    """Identifica textos cortos del mismo tema para fusionar."""

    MIN_WORDS = 500

    def find_merge_candidates(self, items: List[Dict]) -> List[Dict]:
        """Encuentra candidatos a fusión."""
        candidates = []
        topic_groups: Dict[str, List[Dict]] = {}

        for item in items:
            word_count = item.get('word_count', 0)
            if word_count >= self.MIN_WORDS:
                continue

            topic = item.get('channel', 'unknown')
            if topic not in topic_groups:
                topic_groups[topic] = []
            topic_groups[topic].append(item)

        for topic, group_items in topic_groups.items():
            if len(group_items) >= 2:
                total_words = sum(i.get('word_count', 0) for i in group_items)
                if total_words >= self.MIN_WORDS:
                    candidates.append({
                        'type': 'merge',
                        'topic': topic,
                        'count': len(group_items),
                        'total_words': total_words,
                        'items': group_items
                    })

        return candidates