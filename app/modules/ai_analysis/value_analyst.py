"""
AI Analysis - Módulo 64: Knowledge Value Analyst
================================================
Calificación predictiva (1-10) por IA sobre cuánto aportará cada
video de la cola a la "Matrix Maestra", permitiendo al usuario
descartar contenido de baja densidad informativa.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class ValueAssessment:
    title: str
    value_score: float
    knowledge_density: str
    unique_insights: List[str]
    recommendation: str
    reasoning: str


class KnowledgeValueAnalyst:
    """
    Analista de Valor de Conocimiento
    Califica predictivamente el aporte de cada video a la Matrix Maestra.
    """

    AI_SYSTEM_PROMPT = """Eres un analista de valor de conocimiento para KDP.
Evalúa cuánto aportará un video a la base de conocimiento:
1. Score de valor (1-10)
2. Densidad de conocimiento (high/medium/low)
3. Insights únicos identificados
4. Recomendación (include/skip/review)
5. Razonamiento

Responde SOLO con JSON: {"value_score": X, "density": "high/medium/low", "insights": ["..."], "recommendation": "include/skip/review", "reasoning": "..."}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client

    def assess(
        self,
        title: str,
        description: str = "",
        transcript_preview: str = ""
    ) -> ValueAssessment:
        """
        Evalúa el valor de conocimiento de un video.

        Args:
            title: Título del video
            description: Descripción
            transcript_preview: Preview de la transcripción

        Returns:
            ValueAssessment
        """
        value_score = self._estimate_value(title, description)
        density = self._estimate_density(title, description)
        insights = self._extract_insights(title)
        recommendation = "include" if value_score >= 6 else "review" if value_score >= 4 else "skip"
        reasoning = f"Score: {value_score}/10, Density: {density}"

        if self._ai and self._ai.is_available:
            ai_result = self._ai_assess(title, description, transcript_preview)
            if ai_result:
                value_score = ai_result.get("value_score", value_score)
                density = ai_result.get("density", density)
                insights = ai_result.get("insights", insights)
                recommendation = ai_result.get("recommendation", recommendation)
                reasoning = ai_result.get("reasoning", reasoning)

        return ValueAssessment(
            title=title,
            value_score=round(value_score, 1),
            knowledge_density=density,
            unique_insights=insights,
            recommendation=recommendation,
            reasoning=reasoning
        )

    def assess_batch(self, items: List[Dict[str, str]]) -> List[ValueAssessment]:
        """Evalúa un lote completo."""
        assessments = []
        for item in items:
            assessment = self.assess(
                item.get("title", ""),
                item.get("description", ""),
                item.get("transcript_preview", "")
            )
            assessments.append(assessment)
        return assessments

    def filter_by_value(self, items: List[Dict[str, str]], min_score: float = 6.0) -> Dict[str, List]:
        """Filtra items por valor mínimo."""
        high_value = []
        medium_value = []
        low_value = []

        for item in items:
            assessment = self.assess(item.get("title", ""), item.get("description", ""))

            item_result = {**item, "value_assessment": assessment}

            if assessment.value_score >= 8:
                high_value.append(item_result)
            elif assessment.value_score >= min_score:
                medium_value.append(item_result)
            else:
                low_value.append(item_result)

        return {"high": high_value, "medium": medium_value, "low": low_value}

    def _estimate_value(self, title: str, description: str = "") -> float:
        """Estima valor sin IA."""
        score = 5.0
        text = f"{title} {description}".lower()

        value_indicators = ["guide", "tutorial", "complete", "advanced", "strategy", "framework", "analysis", "research", "case study"]
        for indicator in value_indicators:
            if indicator in text:
                score += 0.8

        return min(10.0, max(1.0, score))

    def _estimate_density(self, title: str, description: str = "") -> str:
        """Estima densidad de conocimiento."""
        text = f"{title} {description}".lower()
        word_count = len(text.split())

        if word_count > 100:
            return "high"
        elif word_count > 30:
            return "medium"
        else:
            return "low"

    def _extract_insights(self, title: str) -> List[str]:
        """Extrae insights potenciales."""
        insights = []
        title_lower = title.lower()

        if "how to" in title_lower:
            insights.append("Procedimiento paso a paso")
        if "strategy" in title_lower:
            insights.append("Estrategia o framework")
        if "case study" in title_lower:
            insights.append("Caso de estudio real")
        if "analysis" in title_lower:
            insights.append("Análisis detallado")

        return insights if insights else ["Contenido general"]

    def _ai_assess(self, title: str, description: str, preview: str) -> Optional[Dict]:
        """Evaluación usando IA."""
        try:
            import json
            context = f"Title: {title}\nDescription: {description[:300]}\nPreview: {preview[:200]}"

            result = self._ai.analyze(
                text=context,
                task_type="density",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI value assessment failed: {e}")

        return None


def create_value_analyst(ai_client: Optional[OllamaAIClient] = None) -> KnowledgeValueAnalyst:
    """Factory function para crear el analista."""
    return KnowledgeValueAnalyst(ai_client=ai_client)


__all__ = [
    'KnowledgeValueAnalyst',
    'ValueAssessment',
    'create_value_analyst'
]