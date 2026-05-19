"""
CategoryImpactAnalyzer - Módulo 35
==================================
Analiza el impacto de eliminar un video en las categorías KDP.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import Dict, Any, List, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Calcula el impacto de eliminar un video en la distribución de las 18 categorías KDP.
Analiza: Legalidad, Fórmulas, Matriz, Ciencia, Tecnología, Historia, Salud, Finanzas, Marketing, etc.
Responde SOLO con JSON:
{"category_affected": "...", "current_distribution": {...}, "post_removal_distribution": {...}, "balance_change": "positive/negative/neutral", "severity": "critical/high/medium/low"}"""


class CategoryImpactAnalyzer:
    """
    Analiza impacto en categorías KDP al eliminar contenido.
    Mantiene balance temático de la colección.
    """

    KDP_CATEGORIES = [
        "legal", "formula", "matrix", "science", "technology",
        "history", "health", "finance", "marketing", "business",
        "psychology", "education", "programming", "investing",
        "productivity", "entrepreneurship", "leadership", "personal_dev"
    ]

    CRITICAL_CATEGORIES = {"legal", "formula", "matrix"}

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def analyze(
        self,
        video_data: Dict[str, Any],
        current_distribution: Dict[str, int]
    ) -> AIAnalysisResult:
        """
        Analiza el impacto en categorías.

        Args:
            video_data: Datos del video a eliminar
            current_distribution: Distribución actual de categorías

        Returns:
            Análisis de impacto
        """
        if not self._client.is_available():
            return self._heuristic_analysis(video_data, current_distribution)

        context = self._build_context(video_data, current_distribution)

        result = self._client.analyze(
            text=context,
            analysis_type="category_impact",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._heuristic_analysis(video_data, current_distribution)
        else:
            return self._heuristic_analysis(video_data, current_distribution)

        return result

    def _build_context(self, video: Dict, distribution: Dict) -> str:
        """Construye contexto."""
        category = video.get("category", "unknown")
        title = video.get("title", "")

        context = f"""Video to remove: {title}
Category: {category}

Current distribution:
"""

        for cat, count in distribution.items():
            context += f"- {cat}: {count}\n"

        return context

    def _heuristic_analysis(self, video: Dict, distribution: Dict) -> AIAnalysisResult:
        """Análisis heurístico."""
        category = video.get("category", "unknown").lower()
        current_count = distribution.get(category, 0)

        severity = "low"
        balance_change = "neutral"

        if category in self.CRITICAL_CATEGORIES:
            if current_count <= 1:
                severity = "critical"
                balance_change = "negative"
            elif current_count <= 3:
                severity = "high"
                balance_change = "negative"
            else:
                severity = "medium"

        new_distribution = distribution.copy()
        if category in new_distribution:
            new_distribution[category] -= 1

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"balance_change": balance_change}),
            score=1.0 if severity == "low" else 0.5,
            metadata={
                "category_affected": category,
                "current_distribution": distribution,
                "post_removal_distribution": new_distribution,
                "balance_change": balance_change,
                "severity": severity,
                "fallback": True
            }
        )


_singleton: Optional[CategoryImpactAnalyzer] = None


def get_category_impact_analyzer() -> CategoryImpactAnalyzer:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = CategoryImpactAnalyzer()
    return _singleton