"""
AI Analysis - Módulo 57: Strategic Priority Classifier
=====================================================
La IA escanea los títulos de la cola y sugiere mover al principio
los videos que contienen información urgente o de mayor valor
para el nicho KDP configurado.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class PriorityScore:
    title: str
    url: str
    strategic_score: float
    urgency_score: float
    combined_score: float
    reason: str
    should_boost: bool


class StrategicPriorityClassifier:
    """
    Clasificador de Prioridad Estratégica
    Sugiere reordenar la cola basado en valor estratégico.
    """

    URGENCY_KEYWORDS = [
        "urgent", "breaking", "alert", "warning", "new", "just released",
        "limited", "expires", "deadline", "today", "now", "critical"
    ]

    VALUE_KEYWORDS = [
        "guide", "tutorial", "complete", "ultimate", "masterclass",
        "strategy", "framework", "system", "blueprint", "formula",
        "step-by-step", "comprehensive", "advanced", "deep dive"
    ]

    AI_SYSTEM_PROMPT = """Eres un clasificador de prioridad estratégica para contenido KDP.
Analiza el título y determina:
1. Score estratégico (1-10) basado en valor para KDP
2. Score de urgencia (1-10)
3. Si debería moverse al principio de la cola
4. Razón breve

Responde SOLO con JSON: {"strategic_score": X, "urgency_score": Y, "boost": true/false, "reason": "..."}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client

    def classify(
        self,
        title: str,
        url: str = "",
        kdp_niche: str = ""
    ) -> PriorityScore:
        """
        Clasifica la prioridad estratégica de un video.

        Args:
            title: Título del video
            url: URL del video
            kdp_niche: Nicho KDP configurado

        Returns:
            PriorityScore
        """
        strategic_score = self._calculate_strategic_score(title, kdp_niche)
        urgency_score = self._calculate_urgency_score(title)
        combined_score = (strategic_score * 0.7) + (urgency_score * 0.3)
        should_boost = combined_score >= 7.0

        reason = self._generate_reason(title, strategic_score, urgency_score, kdp_niche)

        if self._ai and self._ai.is_available:
            ai_result = self._ai_classify(title, kdp_niche)
            if ai_result:
                strategic_score = ai_result.get("strategic_score", strategic_score)
                urgency_score = ai_result.get("urgency_score", urgency_score)
                combined_score = (strategic_score * 0.7) + (urgency_score * 0.3)
                should_boost = ai_result.get("boost", should_boost)
                reason = ai_result.get("reason", reason)

        return PriorityScore(
            title=title,
            url=url,
            strategic_score=round(strategic_score, 1),
            urgency_score=round(urgency_score, 1),
            combined_score=round(combined_score, 1),
            reason=reason,
            should_boost=should_boost
        )

    def classify_batch(self, items: List[Dict[str, str]], kdp_niche: str = "") -> List[PriorityScore]:
        """Clasifica un lote de items."""
        results = []
        for item in items:
            title = item.get("title", item.get("url", ""))
            url = item.get("url", "")
            results.append(self.classify(title, url, kdp_niche))
        return results

    def _calculate_strategic_score(self, title: str, niche: str = "") -> float:
        """Calcula score estratégico basado en keywords."""
        title_lower = title.lower()
        score = 5.0

        for keyword in self.VALUE_KEYWORDS:
            if keyword in title_lower:
                score += 0.5

        if niche and niche.lower() in title_lower:
            score += 2.0

        return min(10.0, max(1.0, score))

    def _calculate_urgency_score(self, title: str) -> float:
        """Calcula score de urgencia."""
        title_lower = title.lower()
        score = 3.0

        for keyword in self.URGENCY_KEYWORDS:
            if keyword in title_lower:
                score += 1.5

        year_match = re.search(r'202[5-9]', title)
        if year_match:
            score += 1.0

        return min(10.0, max(1.0, score))

    def _generate_reason(self, title: str, strategic: float, urgency: float, niche: str) -> str:
        """Genera razón para el score."""
        reasons = []

        if strategic >= 7:
            reasons.append("Alto valor educativo")
        if urgency >= 7:
            reasons.append("Contenido urgente/reciente")
        if niche and niche.lower() in title.lower():
            reasons.append(f"Coincide con nicho: {niche}")

        return ", ".join(reasons) if reasons else "Valor estándar"

    def _ai_classify(self, title: str, niche: str) -> Optional[Dict]:
        """Clasificación usando IA."""
        try:
            import json
            context = f"Title: {title}\nNiche: {niche}"

            result = self._ai.analyze(
                text=context,
                task_type="urgency",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI classification failed: {e}")

        return None


def create_priority_classifier(ai_client: Optional[OllamaAIClient] = None) -> StrategicPriorityClassifier:
    """Factory function para crear el clasificador."""
    return StrategicPriorityClassifier(ai_client=ai_client)


__all__ = [
    'StrategicPriorityClassifier',
    'PriorityScore',
    'create_priority_classifier'
]