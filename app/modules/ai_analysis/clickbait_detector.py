"""
AI Analysis - Módulo 58: Clickbait Preventive Detector
=====================================================
Análisis por IA de los metadatos antes de iniciar cada descarga
en la cola para advertir si el contenido es "basura" o irrelevante,
sugiriendo omitirlo para ahorrar recursos.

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
class ClickbaitResult:
    title: str
    is_clickbait: bool
    confidence: float
    clickbait_signals: List[str]
    quality_score: float
    recommendation: str


class ClickbaitPreventiveDetector:
    """
    Detección Preventiva de Clickbait
    Analiza metadatos pre-descarga para detectar contenido de baja calidad.
    """

    CLICKBAIT_PATTERNS = [
        r"you won't believe", r"shocking", r"secret", r"they don't want you to know",
        r"this one trick", r"miracle", r"amazing", r"incredible", r"unbelievable",
        r"number \d+ will shock you", r"what happens next", r"gone wrong",
        r"click here", r"subscribe now", r"like and share", r"don't forget to"
    ]

    QUALITY_INDICATORS = [
        r"tutorial", r"guide", r"how to", r"step by step", r"complete",
        r"explained", r"analysis", r"review", r"case study", r"research"
    ]

    AI_SYSTEM_PROMPT = """Eres un detector de clickbait y contenido de baja calidad.
Analiza el título y descripción de un video para determinar:
1. Si es clickbait (true/false)
2. Confianza (0-100)
3. Señales de clickbait detectadas
4. Score de calidad (1-10)
5. Recomendación (download/skip/review)

Responde SOLO con JSON: {"is_clickbait": true/false, "confidence": X, "signals": ["..."], "quality_score": Y, "recommendation": "download/skip/review"}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client

    def detect(
        self,
        title: str,
        description: str = "",
        thumbnail_url: str = ""
    ) -> ClickbaitResult:
        """
        Detecta si un video es clickbait.

        Args:
            title: Título del video
            description: Descripción
            thumbnail_url: URL de la miniatura

        Returns:
            ClickbaitResult
        """
        signals = self._detect_signals(title)
        quality_score = self._calculate_quality(title, description)
        is_clickbait = len(signals) >= 2 or quality_score < 4.0
        confidence = min(95, len(signals) * 25 + (10 - quality_score) * 5)

        if is_clickbait:
            recommendation = "skip"
        elif quality_score < 6:
            recommendation = "review"
        else:
            recommendation = "download"

        if self._ai and self._ai.is_available:
            ai_result = self._ai_detect(title, description)
            if ai_result:
                is_clickbait = ai_result.get("is_clickbait", is_clickbait)
                confidence = ai_result.get("confidence", confidence)
                signals = ai_result.get("signals", signals)
                quality_score = ai_result.get("quality_score", quality_score)
                recommendation = ai_result.get("recommendation", recommendation)

        return ClickbaitResult(
            title=title,
            is_clickbait=is_clickbait,
            confidence=round(confidence, 1),
            clickbait_signals=signals,
            quality_score=round(quality_score, 1),
            recommendation=recommendation
        )

    def _detect_signals(self, title: str) -> List[str]:
        """Detecta señales de clickbait."""
        signals = []
        title_lower = title.lower()

        for pattern in self.CLICKBAIT_PATTERNS:
            if re.search(pattern, title_lower):
                signals.append(pattern)

        if title.isupper() and len(title) > 20:
            signals.append("ALL_CAPS_TITLE")

        if title.count("!") > 2:
            signals.append("EXCESSIVE_EXCLAMATION")

        if len(title) > 80:
            signals.append("OVERLY_LONG_TITLE")

        return signals

    def _calculate_quality(self, title: str, description: str = "") -> float:
        """Calcula score de calidad."""
        score = 5.0
        text = f"{title} {description}".lower()

        for indicator in self.QUALITY_INDICATORS:
            if indicator in text:
                score += 1.0

        if len(description) > 100:
            score += 0.5

        return min(10.0, max(1.0, score))

    def _ai_detect(self, title: str, description: str) -> Optional[Dict]:
        """Detección usando IA."""
        try:
            import json
            context = f"Title: {title}\nDescription: {description[:500]}"

            result = self._ai.analyze(
                text=context,
                task_type="noise",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI clickbait detection failed: {e}")

        return None

    def filter_queue(self, items: List[Dict[str, str]]) -> Dict[str, List[Dict]]:
        """
        Filtra una cola completa, separando clickbait de contenido válido.

        Args:
            items: Lista de items con title y url

        Returns:
            Dict con 'valid', 'clickbait', 'review'
        """
        valid = []
        clickbait = []
        review = []

        for item in items:
            result = self.detect(item.get("title", ""), item.get("description", ""))

            item_result = {**item, "clickbait_result": result}

            if result.recommendation == "skip":
                clickbait.append(item_result)
            elif result.recommendation == "review":
                review.append(item_result)
            else:
                valid.append(item_result)

        return {"valid": valid, "clickbait": clickbait, "review": review}


def create_clickbait_detector(ai_client: Optional[OllamaAIClient] = None) -> ClickbaitPreventiveDetector:
    """Factory function para crear el detector."""
    return ClickbaitPreventiveDetector(ai_client=ai_client)


__all__ = [
    'ClickbaitPreventiveDetector',
    'ClickbaitResult',
    'create_clickbait_detector'
]