"""
ReplacementRecommender - Módulo 37
==================================
Sugiere alternativas cuando se elimina un video.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import List, Dict, Any, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Al quitar un video, busca alternativas mejores del mismo tema.
Analiza el contenido del video eliminado y sugiere opciones similares o superiores.
Responde SOLO con JSON:
{"replacements": [{"source": "...", "title": "...", "url": "...", "reason": "...", "quality_score": 0-10}], "total_replacements": N}"""


class ReplacementRecommender:
    """
    Recomienda alternativas cuando se elimina un video.
    Sugiere contenido similar o mejor.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def suggest(
        self,
        video_data: Dict[str, Any],
        available_alternatives: Optional[List[Dict[str, Any]]] = None
    ) -> AIAnalysisResult:
        """
        Sugiere alternativas para un video eliminado.

        Args:
            video_data: Datos del video eliminado
            available_alternatives: Alternativas disponibles (opcional)

        Returns:
            Lista de recomendaciones
        """
        if not available_alternatives:
            return self._empty_result()

        if not self._client.is_available():
            return self._heuristic_suggestion(video_data, available_alternatives)

        context = self._build_context(video_data, available_alternatives)

        result = self._client.analyze(
            text=context,
            analysis_type="replacement",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._heuristic_suggestion(video_data, available_alternatives)
        else:
            return self._heuristic_suggestion(video_data, available_alternatives)

        return result

    def _build_context(self, video: Dict, alternatives: List[Dict]) -> str:
        """Construye contexto."""
        title = video.get("title", "")
        category = video.get("category", "")

        context = f"""Removed video: {title}
Category: {category}

Available alternatives:
"""
        for alt in alternatives[:10]:
            alt_title = alt.get("title", "Unknown")
            alt_source = alt.get("source", "unknown")
            context += f"- {alt_title} (source: {alt_source})\n"

        return context

    def _heuristic_suggestion(self, video: Dict, alternatives: List[Dict]) -> AIAnalysisResult:
        """Sugerencia heurística."""
        category = video.get("category", "").lower()
        title_keywords = set(video.get("title", "").lower().split())

        matches = []

        for alt in alternatives:
            alt_category = alt.get("category", "").lower()
            alt_title = alt.get("title", "").lower()

            if alt_category == category:
                score = 8
            else:
                common = title_keywords.intersection(set(alt_title.split()))
                score = min(10, len(common) * 2)

            if score > 3:
                matches.append({
                    "source": alt.get("source", "unknown"),
                    "title": alt.get("title", "Unknown"),
                    "url": alt.get("url", ""),
                    "reason": f"Category match: {alt_category}" if alt_category == category else "Keyword similarity",
                    "quality_score": score
                })

        matches.sort(key=lambda x: x["quality_score"], reverse=True)

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"replacements": matches}),
            score=0.7,
            metadata={
                "replacements": matches[:5],
                "total_replacements": len(matches),
                "fallback": True
            }
        )

    def _empty_result(self) -> AIAnalysisResult:
        """Resultado para sin alternativas."""
        return AIAnalysisResult(
            success=True,
            content="{}",
            score=0.0,
            metadata={"replacements": [], "total_replacements": 0}
        )


_singleton: Optional[ReplacementRecommender] = None


def get_replacement_recommender() -> ReplacementRecommender:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = ReplacementRecommender()
    return _singleton