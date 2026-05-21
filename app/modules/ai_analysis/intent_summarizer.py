"""
AI Analysis - Módulo 60: Batch Intent Summarizer
================================================
Generación de un párrafo ejecutivo antes de iniciar que describe
qué conocimiento nuevo se va a integrar en la base de datos tras
procesar esos 50 o 100 videos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class BatchSummary:
    batch_size: int
    executive_summary: str
    key_topics: List[str]
    estimated_knowledge_value: str
    categories: List[str]


class BatchIntentSummarizer:
    """
    Resumidor de Intención de Lote
    Genera resumen ejecutivo del conocimiento a integrar.
    """

    AI_SYSTEM_PROMPT = """Eres un resumidor ejecutivo de lotes de contenido.
Analiza los títulos de un lote de videos y genera:
1. Un párrafo ejecutivo describiendo el conocimiento a integrar
2. Temas clave identificados
3. Valor estimado del conocimiento (alto/medio/bajo)
4. Categorías principales

Responde SOLO con JSON: {"summary": "...", "topics": ["..."], "value": "alto/medio/bajo", "categories": ["..."]}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client

    def summarize(self, titles: List[str], descriptions: Optional[List[str]] = None) -> BatchSummary:
        """
        Genera resumen ejecutivo del lote.

        Args:
            titles: Lista de títulos
            descriptions: Lista de descripciones opcionales

        Returns:
            BatchSummary
        """
        batch_size = len(titles)

        if self._ai and self._ai.is_available:
            ai_result = self._ai_summarize(titles, descriptions)
            if ai_result:
                return BatchSummary(
                    batch_size=batch_size,
                    executive_summary=ai_result.get("summary", "Lote de contenido listo para procesar."),
                    key_topics=ai_result.get("topics", []),
                    estimated_knowledge_value=ai_result.get("value", "medio"),
                    categories=ai_result.get("categories", [])
                )

        summary = self._fallback_summary(titles)
        topics = self._extract_topics(titles)

        return BatchSummary(
            batch_size=batch_size,
            executive_summary=summary,
            key_topics=topics[:5],
            estimated_knowledge_value="medio",
            categories=list(set(t.split()[0] for t in titles[:3]))
        )

    def _ai_summarize(self, titles: List[str], descriptions: Optional[List[str]]) -> Optional[Dict]:
        """Resumen usando IA."""
        try:
            import json
            context = "Titles:\n" + "\n".join(f"- {t}" for t in titles[:20])
            if descriptions:
                context += "\n\nDescriptions:\n" + "\n".join(f"- {d[:100]}" for d in descriptions[:20] if d)

            result = self._ai.analyze(
                text=context,
                task_type="summary",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI summarization failed: {e}")

        return None

    def _fallback_summary(self, titles: List[str]) -> str:
        """Resumen fallback sin IA."""
        count = len(titles)
        if count == 0:
            return "No hay contenido para procesar."
        elif count == 1:
            return f"Procesando 1 video: {titles[0][:50]}..."
        else:
            return f"Lote de {count} videos listo para procesamiento. Temas diversos identificados."

    def _extract_topics(self, titles: List[str]) -> List[str]:
        """Extrae temas de los títulos."""
        common_words = {}
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "is", "are", "was", "were"}

        for title in titles:
            words = title.lower().split()
            for word in words:
                word = word.strip(".,!?\"'()[]{}")
                if len(word) > 3 and word not in stop_words:
                    common_words[word] = common_words.get(word, 0) + 1

        sorted_words = sorted(common_words.items(), key=lambda x: x[1], reverse=True)
        return [word for word, count in sorted_words[:10]]


def create_batch_summarizer(ai_client: Optional[OllamaAIClient] = None) -> BatchIntentSummarizer:
    """Factory function para crear el resumidor."""
    return BatchIntentSummarizer(ai_client=ai_client)


__all__ = [
    'BatchIntentSummarizer',
    'BatchSummary',
    'create_batch_summarizer'
]