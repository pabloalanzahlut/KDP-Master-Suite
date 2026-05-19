"""
SmartRemoveSuggester - Módulo 31
=================================
Sugiere qué elementos quitar de la cola usando IA.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import List, Dict, Any, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Eres un asistente de limpieza de cola KDP.
Analiza la cola de descargas y sugiere qué elementos quitar por baja relevancia o calidad.
Responde SOLO con JSON:
{"suggestions": [{"video_id": "...", "title": "...", "reason": "...", "priority": "high/medium/low", "savings_mb": N}], "total_savings_mb": N, "rationale": "..."}"""


FALLBACK_PROMPT = """Analiza estos items y sugiere qué quitar.
Formato requerido: JSON con suggestions[], total_savings_mb, rationale"""


class SmartRemoveSuggester:
    """
    Analiza la cola y sugiere qué elementos quitar.
    Usa Ollama para análisis semántico, fallback heurístico si no disponible.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def analyze(self, queue_items: List[Dict[str, Any]]) -> AIAnalysisResult:
        """
        Analiza la cola y sugiere elementos a quitar.

        Args:
            queue_items: Lista de items en cola

        Returns:
            AIAnalysisResult con sugerencias
        """
        if not queue_items:
            return self._fallback_empty()

        if not self._client.is_available():
            return self._fallback_heuristic(queue_items)

        context = self._build_context(queue_items)

        result = self._client.analyze(
            text=context,
            analysis_type="remove_suggest",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
                logger.info(f"AI suggestions: {len(parsed.get('suggestions', []))} items")
            except json.JSONDecodeError:
                logger.warning("Failed to parse AI response, using fallback")
                return self._fallback_heuristic(queue_items)
        else:
            return self._fallback_heuristic(queue_items)

        return result

    def _build_context(self, items: List[Dict[str, Any]]) -> str:
        """Construye contexto para el análisis IA."""
        context_parts = []

        for item in items[:20]:
            title = item.get("title", item.get("url", "Unknown"))
            status = item.get("status", "unknown")
            size = item.get("size", 0)
            duration = item.get("duration", 0)

            context_parts.append(
                f"ID: {item.get('id', 'N/A')}, Title: {title}, Status: {status}, "
                f"Size: {size}MB, Duration: {duration}min"
            )

        return "\n".join(context_parts)

    def _fallback_heuristic(self, items: List[Dict[str, Any]]) -> AIAnalysisResult:
        """Fallback heurístico cuando IA no disponible."""
        suggestions = []
        total_savings = 0

        for item in items:
            status = item.get("status", "")
            size = item.get("size", 0)
            title = item.get("title", "")

            reason = ""
            priority = "low"
            savings = 0

            if status == "failed":
                reason = "Download failed - no value"
                priority = "high"
                savings = size

            elif status == "completed" and item.get("processed", False):
                reason = "Already processed - can be removed"
                priority = "medium"
                savings = size

            elif size > 500:
                reason = "Large file - consider removing if already processed"
                priority = "low"
                savings = size

            if reason:
                suggestions.append({
                    "video_id": item.get("id", "unknown"),
                    "title": title,
                    "reason": reason,
                    "priority": priority,
                    "savings_mb": savings
                })
                total_savings += savings

        logger.info(f"Fallback suggestions: {len(suggestions)} items, {total_savings} MB")

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"suggestions": suggestions}),
            score=0.7,
            metadata={
                "suggestions": suggestions,
                "total_savings_mb": total_savings,
                "rationale": "Fallback heuristic analysis",
                "fallback": True
            }
        )

    def _fallback_empty(self) -> AIAnalysisResult:
        """Fallback para cola vacía."""
        return AIAnalysisResult(
            success=True,
            content="{}",
            score=0.0,
            metadata={
                "suggestions": [],
                "total_savings_mb": 0,
                "rationale": "Empty queue",
                "fallback": True
            }
        )


_singleton: Optional[SmartRemoveSuggester] = None


def get_smart_remove_suggester() -> SmartRemoveSuggester:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = SmartRemoveSuggester()
    return _singleton