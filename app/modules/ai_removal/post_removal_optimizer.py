"""
PostRemovalOptimizer - Módulo 39
================================
Optimiza la cola después de eliminar elementos.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import List, Dict, Any, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Reorganiza la cola de descargas después de eliminar elementos.
Optimiza para: eficiencia de procesamiento, balance de categorías, prioridades, duración.
Responde SOLO con JSON:
{"reordered_queue": [...], "optimization_gains": {"time_saved_min": N, "balance_improvement": 0.0-1.0}, "reasoning": "..."}"""


class PostRemovalOptimizer:
    """
    Optimiza la cola después de eliminaciones.
    Reorganiza para máxima eficiencia.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def optimize(
        self,
        remaining_items: List[Dict[str, Any]],
        removed_count: int
    ) -> AIAnalysisResult:
        """
        Optimiza la cola después de eliminaciones.

        Args:
            remaining_items: Items restantes en cola
            removed_count: Número de items eliminados

        Returns:
            Cola optimizada con análisis
        """
        if not remaining_items:
            return self._empty_result()

        if not self._client.is_available():
            return self._heuristic_optimize(remaining_items, removed_count)

        context = self._build_context(remaining_items, removed_count)

        result = self._client.analyze(
            text=context,
            analysis_type="post_optimize",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._heuristic_optimize(remaining_items, removed_count)
        else:
            return self._heuristic_optimize(remaining_items, removed_count)

        return result

    def _build_context(self, items: List[Dict], removed: int) -> str:
        """Construye contexto."""
        context = f"Remaining items: {len(items)}\nRemoved: {removed}\n\nItems:\n"

        for item in items[:15]:
            title = item.get("title", "Unknown")
            priority = item.get("priority", 5)
            duration = item.get("duration", 0)
            category = item.get("category", "unknown")
            context += f"- {title} (pri: {priority}, dur: {duration}m, cat: {category})\n"

        return context

    def _heuristic_optimize(self, items: List[Dict], removed: int) -> AIAnalysisResult:
        """Optimización heurística."""
        optimized = sorted(
            items,
            key=lambda x: (
                -(x.get("priority", 5)),
                x.get("duration", 0)
            )
        )

        total_duration = sum(item.get("duration", 0) for item in items)
        avg_duration = total_duration / len(items) if items else 0

        time_saved = removed * avg_duration * 0.3

        category_balance = self._calculate_balance(items)

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"reordered_queue": optimized}),
            score=0.8,
            metadata={
                "reordered_queue": optimized,
                "optimization_gains": {
                    "time_saved_min": round(time_saved, 1),
                    "balance_improvement": category_balance
                },
                "reasoning": "Reordered by priority and duration",
                "fallback": True
            }
        )

    def _calculate_balance(self, items: List[Dict]) -> float:
        """Calcula balance de categorías."""
        if not items:
            return 0.0

        categories = {}
        for item in items:
            cat = item.get("category", "unknown")
            categories[cat] = categories.get(cat, 0) + 1

        if len(categories) <= 1:
            return 0.0

        variance = sum((c / len(items) - 1 / len(categories)) ** 2 for c in categories.values())
        return max(0.0, 1.0 - variance)

    def _empty_result(self) -> AIAnalysisResult:
        """Resultado para cola vacía."""
        return AIAnalysisResult(
            success=True,
            content="{}",
            score=0.0,
            metadata={
                "reordered_queue": [],
                "optimization_gains": {"time_saved_min": 0, "balance_improvement": 0},
                "reasoning": "Empty queue"
            }
        )


_singleton: Optional[PostRemovalOptimizer] = None


def get_post_removal_optimizer() -> PostRemovalOptimizer:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = PostRemovalOptimizer()
    return _singleton