"""
RemovalReasonClassifier - Módulo 38
====================================
Clasifica automáticamente el motivo de eliminación.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import Dict, Any, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Clasifica el motivo por el cual se está eliminando un video de la cola.
Categorías: duplicate, obsolete, irrelevant, low_quality, error, user_request, space_saving, processed
Responde SOLO con JSON:
{"reason": "...", "confidence": 0.0-1.0, "sub_reasons": ["..."], "auto_generated": true/false}"""


REMOVAL_REASONS = [
    "duplicate", "obsolete", "irrelevant", "low_quality",
    "error", "user_request", "space_saving", "processed"
]


class RemovalReasonClassifier:
    """
    Clasifica el motivo de eliminación automáticamente.
    Usa IA para categorizar y generar insights.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def classify(
        self,
        video_data: Dict[str, Any],
        user_reason: Optional[str] = None
    ) -> AIAnalysisResult:
        """
        Clasifica el motivo de eliminación.

        Args:
            video_data: Datos del video
            user_reason: Razón proporcionada por usuario (opcional)

        Returns:
            Clasificación del motivo
        """
        if not self._client.is_available():
            return self._heuristic_classify(video_data, user_reason)

        context = self._build_context(video_data, user_reason)

        result = self._client.analyze(
            text=context,
            analysis_type="remove_reason",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._heuristic_classify(video_data, user_reason)
        else:
            return self._heuristic_classify(video_data, user_reason)

        return result

    def _build_context(self, video: Dict, user_reason: Optional[str]) -> str:
        """Construye contexto."""
        title = video.get("title", "")
        status = video.get("status", "unknown")
        category = video.get("category", "unknown")
        size = video.get("size", 0)
        processed = video.get("processed", False)

        context = f"""Video: {title}
Status: {status}
Category: {category}
Size: {size} MB
Already Processed: {processed}
"""

        if user_reason:
            context += f"\nUser provided reason: {user_reason}"

        return context

    def _heuristic_classify(self, video: Dict, user_reason: Optional[str]) -> AIAnalysisResult:
        """Clasificación heurística."""
        reason = "user_request"
        confidence = 0.8
        sub_reasons = []

        if user_reason:
            user_reason_lower = user_reason.lower()

            if "duplic" in user_reason_lower:
                reason = "duplicate"
                confidence = 0.95
            elif "obsoleto" in user_reason_lower or "outdated" in user_reason_lower:
                reason = "obsolete"
                confidence = 0.9
            elif "calidad" in user_reason_lower or "quality" in user_reason_lower:
                reason = "low_quality"
                confidence = 0.85
            elif "error" in user_reason_lower or "fallo" in user_reason_lower:
                reason = "error"
                confidence = 0.9
            elif "espacio" in user_reason_lower or "space" in user_reason_lower:
                reason = "space_saving"
                confidence = 0.9

        if reason == "user_request":
            status = video.get("status", "")

            if status == "failed":
                reason = "error"
                sub_reasons.append("Download failed")

            if video.get("processed", False):
                reason = "processed"
                sub_reasons.append("Already processed")

            if video.get("size", 0) > 1000:
                sub_reasons.append("Large file")

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"reason": reason}),
            score=confidence,
            metadata={
                "reason": reason,
                "confidence": confidence,
                "sub_reasons": sub_reasons,
                "auto_generated": True,
                "fallback": True
            }
        )


_singleton: Optional[RemovalReasonClassifier] = None


def get_removal_reason_classifier() -> RemovalReasonClassifier:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = RemovalReasonClassifier()
    return _singleton