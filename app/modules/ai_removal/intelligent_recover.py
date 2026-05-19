"""
IntelligentRecover - Módulo 33
==============================
Recomienda restaurar elementos eliminados basándose en nueva relevancia.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import List, Dict, Any, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Eres un asistente de recuperación de contenido eliminado.
Analiza los elementos en papelera y detecta cuáles deberían restaurarse basándose en nueva relevancia.
Responde SOLO con JSON:
{"recover_suggestions": [{"item_id": "...", "video_id": "...", "reason": "...", "relevance_score": 0-10}], "total_suggestions": N}"""


class IntelligentRecover:
    """
    Recomienda qué elementos restaurar de la papelera.
    Usa IA para detectar relevancia recuperada.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def analyze(
        self,
        recycled_items: List[Dict[str, Any]],
        current_queue: List[Dict[str, Any]],
        recent_activity: Optional[List[Dict[str, Any]]] = None
    ) -> AIAnalysisResult:
        """
        Analiza items en papelera y sugiere restauraciones.

        Args:
            recycled_items: Items en papelera
            current_queue: Cola actual
            recent_activity: Actividad reciente (opcional)

        Returns:
            Sugerencias de recuperación
        """
        if not recycled_items:
            return self._empty_result()

        if not self._client.is_available():
            return self._fallback_heuristic(recycled_items, current_queue)

        context = self._build_context(recycled_items, current_queue, recent_activity)

        result = self._client.analyze(
            text=context,
            analysis_type="recover",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._fallback_heuristic(recycled_items, current_queue)
        else:
            return self._fallback_heuristic(recycled_items, current_queue)

        return result

    def _build_context(
        self,
        recycled: List[Dict],
        queue: List[Dict],
        activity: Optional[List]
    ) -> str:
        """Construye contexto."""
        context = "RECYCLED ITEMS:\n"
        for item in recycled[:10]:
            title = item.get("video_data", {}).get("title", "Unknown")
            deleted_at = item.get("deleted_at", "")
            context += f"- {title} (deleted: {deleted_at})\n"

        context += "\nCURRENT QUEUE:\n"
        for item in queue[:5]:
            context += f"- {item.get('title', 'Unknown')}\n"

        return context

    def _fallback_heuristic(
        self,
        recycled: List[Dict],
        queue: List[Dict]
    ) -> AIAnalysisResult:
        """Fallback heurístico."""
        suggestions = []
        current_titles = {item.get("title", "").lower() for item in queue}

        for item in recycled:
            video_title = item.get("video_data", {}).get("title", "").lower()

            if video_title in current_titles:
                suggestions.append({
                    "item_id": item.get("item_id"),
                    "video_id": item.get("video_id"),
                    "reason": "Related content in current queue",
                    "relevance_score": 9
                })

        if not suggestions:
            for item in recycled[:3]:
                suggestions.append({
                    "item_id": item.get("item_id"),
                    "video_id": item.get("video_id"),
                    "reason": "Recently deleted - high chance of needed",
                    "relevance_score": 6
                })

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"recover_suggestions": suggestions}),
            score=0.8,
            metadata={
                "recover_suggestions": suggestions,
                "total_suggestions": len(suggestions),
                "fallback": True
            }
        )

    def _empty_result(self) -> AIAnalysisResult:
        """Resultado para papelera vacía."""
        return AIAnalysisResult(
            success=True,
            content="{}",
            score=0.0,
            metadata={
                "recover_suggestions": [],
                "total_suggestions": 0,
                "rationale": "No recycled items"
            }
        )


_singleton: Optional[IntelligentRecover] = None


def get_intelligent_recover() -> IntelligentRecover:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = IntelligentRecover()
    return _singleton