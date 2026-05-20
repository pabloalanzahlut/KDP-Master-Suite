"""
Text Token Estimator - IA Módulo 3
==================================
Estima coste de tokens Ollama para análisis de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class TextTokenEstimator:
    """
    Calcula tokens Ollama estimados para la cola actual.
    """

    TOKENS_PER_WORD = 1.3

    def __init__(self):
        self._cost_per_1k_tokens = 0.001

    def estimate_tokens(self, text: str) -> int:
        """Estima tokens para el texto."""
        word_count = len(text.split())
        return int(word_count * self.TOKENS_PER_WORD)

    def estimate_queue_tokens(self, items: List[Dict]) -> Dict:
        """
        Estima tokens para la cola completa.
        
        Args:
            items: Lista de ítems
            
        Returns:
            Dict con estimación de tokens y coste
        """
        total_tokens = 0
        total_words = 0

        for item in items:
            text = item.get('text', '')
            if text:
                words = len(text.split())
                total_words += words
                total_tokens += self.estimate_tokens(text)

        cost_estimate = (total_tokens / 1000) * self._cost_per_1k_tokens

        return {
            'total_tokens': total_tokens,
            'total_words': total_words,
            'estimated_cost': cost_estimate,
            'avg_tokens_per_item': total_tokens // len(items) if items else 0
        }

    def estimate_chunk_tokens(self, text: str, chunk_size: int = 2000) -> int:
        """Estima tokens por chunk."""
        chunks = self._split_text(text, chunk_size)
        return self.estimate_tokens(chunks[0]) if chunks else 0

    def _split_text(self, text: str, chunk_size: int) -> List[str]:
        """Divide texto en chunks."""
        words = text.split()
        return [' '.join(words[i:i + chunk_size // 5]) for i in range(0, len(words), chunk_size // 5)]

    def set_cost_per_1k_tokens(self, cost: float) -> None:
        """Establece coste por 1000 tokens."""
        self._cost_per_1k_tokens = cost