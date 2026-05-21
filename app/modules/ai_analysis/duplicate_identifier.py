"""
AI Analysis - Módulo 62: Conceptual Duplicate Identifier
=======================================================
IA que detecta si dos videos en la cola tratan exactamente lo mismo
con diferentes palabras, sugiriendo fusionar los procesos para evitar
redundancia en los manuales.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class DuplicatePair:
    item1_index: int
    item2_index: int
    item1_title: str
    item2_title: str
    similarity_score: float
    is_conceptual_duplicate: bool
    reason: str


@dataclass
class DuplicateReport:
    total_items: int
    duplicate_pairs: List[DuplicatePair]
    unique_items: int
    redundancy_percent: float


class ConceptualDuplicateIdentifier:
    """
    Identificador de Duplicados Conceptuales
    Detecta videos que tratan lo mismo con diferentes palabras.
    """

    AI_SYSTEM_PROMPT = """Eres un detector de duplicados conceptuales.
Compara dos títulos de videos y determina:
1. Si son conceptualmente duplicados (true/false)
2. Score de similitud (0-100)
3. Razón de la similitud

Responde SOLO con JSON: {"is_duplicate": true/false, "similarity": X, "reason": "..."}}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client
        self._similarity_threshold = 70

    def find_duplicates(self, items: List[Dict[str, str]]) -> DuplicateReport:
        """
        Encuentra duplicados conceptuales en un lote.

        Args:
            items: Lista de items con title

        Returns:
            DuplicateReport
        """
        pairs = []
        total = len(items)

        for i in range(total):
            for j in range(i + 1, total):
                title1 = items[i].get("title", "")
                title2 = items[j].get("title", "")

                result = self._compare(title1, title2)

                if result.is_conceptual_duplicate:
                    pairs.append(result)

        unique_items = total - len(pairs)
        redundancy = (len(pairs) / max(1, total * (total - 1) / 2)) * 100

        return DuplicateReport(
            total_items=total,
            duplicate_pairs=pairs,
            unique_items=max(0, unique_items),
            redundancy_percent=round(redundancy, 1)
        )

    def _compare(self, title1: str, title2: str) -> DuplicatePair:
        """Compara dos títulos."""
        similarity = self._calculate_similarity(title1, title2)
        is_duplicate = similarity >= self._similarity_threshold

        reason = self._generate_reason(title1, title2, similarity)

        if self._ai and self._ai.is_available:
            ai_result = self._ai_compare(title1, title2)
            if ai_result:
                is_duplicate = ai_result.get("is_duplicate", is_duplicate)
                similarity = ai_result.get("similarity", similarity)
                reason = ai_result.get("reason", reason)

        return DuplicatePair(
            item1_index=0,
            item2_index=0,
            item1_title=title1,
            item2_title=title2,
            similarity_score=round(similarity, 1),
            is_conceptual_duplicate=is_duplicate,
            reason=reason
        )

    def _calculate_similarity(self, title1: str, title2: str) -> float:
        """Calcula similitud básica."""
        words1 = set(title1.lower().split())
        words2 = set(title2.lower().split())

        if not words1 or not words2:
            return 0.0

        intersection = words1 & words2
        union = words1 | words2

        jaccard = len(intersection) / len(union) * 100

        if len(words1) > 0 and len(words2) > 0:
            common_ratio = len(intersection) / min(len(words1), len(words2)) * 100
            return (jaccard + common_ratio) / 2

        return jaccard

    def _generate_reason(self, title1: str, title2: str, similarity: float) -> str:
        """Genera razón de similitud."""
        if similarity >= 80:
            return "Muy alta similitud temática"
        elif similarity >= 60:
            return "Similitud moderada, posible solapamiento"
        else:
            return "Temas diferentes"

    def _ai_compare(self, title1: str, title2: str) -> Optional[Dict]:
        """Comparación usando IA."""
        try:
            import json
            context = f"Title 1: {title1}\nTitle 2: {title2}"

            result = self._ai.analyze(
                text=context,
                task_type="coherence",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI duplicate comparison failed: {e}")

        return None


def create_duplicate_identifier(ai_client: Optional[OllamaAIClient] = None) -> ConceptualDuplicateIdentifier:
    """Factory function para crear el identificador."""
    return ConceptualDuplicateIdentifier(ai_client=ai_client)


__all__ = [
    'ConceptualDuplicateIdentifier',
    'DuplicatePair',
    'DuplicateReport',
    'create_duplicate_identifier'
]