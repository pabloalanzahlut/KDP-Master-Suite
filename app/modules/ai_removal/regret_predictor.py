"""
RegretPredictor - Módulo 40
===========================
Predice la probabilidad de que el usuario se arrepienta de eliminar un video.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Predice la probabilidad de que el usuario se arrepienta de eliminar este video.
Analiza patrones históricos y características del video.
Responde SOLO con JSON:
{"regret_probability": 0.0-1.0, "risk_factors": ["..."], "protective_factors": ["..."], "recommendation": "block/warn/proceed"}"""


class RegretPredictor:
    """
    Predice arrepentimiento del usuario.
    Analiza patrones históricos para预decir si el usuario regretará la eliminación.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()
        self._history: List[Dict] = []

    def predict(
        self,
        video_data: Dict[str, Any],
        user_history: Optional[List[Dict[str, Any]]] = None
    ) -> AIAnalysisResult:
        """
        Predice probabilidad de arrepentimiento.

        Args:
            video_data: Datos del video a eliminar
            user_history: Historial de eliminaciones del usuario

        Returns:
            Predicción de arrepentimiento
        """
        if not self._client.is_available():
            return self._heuristic_predict(video_data, user_history)

        context = self._build_context(video_data, user_history)

        result = self._client.analyze(
            text=context,
            analysis_type="regret",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._heuristic_predict(video_data, user_history)
        else:
            return self._heuristic_predict(video_data, user_history)

        return result

    def record_outcome(self, video_id: str, user_regretted: bool):
        """
        Registra el resultado para aprendizaje.

        Args:
            video_id: ID del video
            user_regretted: Si el usuario se arrepintió
        """
        self._history.append({
            "video_id": video_id,
            "regretted": user_regretted,
            "timestamp": datetime.now()
        })

        if len(self._history) > 100:
            self._history = self._history[-100:]

        logger.info(f"Recorded outcome: {video_id} - regretted: {user_regretted}")

    def _build_context(self, video: Dict, history: Optional[List]) -> str:
        """Construye contexto."""
        title = video.get("title", "")
        category = video.get("category", "")
        duration = video.get("duration", 0)
        processed = video.get("processed", False)

        context = f"""Video to remove: {title}
Category: {category}
Duration: {duration} min
Processed: {processed}
"""

        if history:
            recent_regrets = sum(1 for h in history[-10:] if h.get("regretted", False))
            context += f"\nRecent removals: {len(history)}\nRegretted: {recent_regrets}"

        return context

    def _heuristic_predict(self, video: Dict, history: Optional[List]) -> AIAnalysisResult:
        """Predicción heurística."""
        risk_factors = []
        protective_factors = []
        probability = 0.1

        category = video.get("category", "").lower()
        if category in ["legal", "formula", "matrix"]:
            risk_factors.append("Critical category")
            probability += 0.4

        if video.get("processed", False):
            protective_factors.append("Already processed - lower chance of needing")

        if video.get("duration", 0) > 60:
            risk_factors.append("Long video - likely valuable")
            probability += 0.2

        if history:
            recent_regrets = sum(1 for h in history[-10:] if h.get("regretted", False))
            regret_rate = recent_regrets / len(history[-10:])
            probability += regret_rate * 0.3
            risk_factors.append(f"User has {regret_rate*100:.0f}% regret rate")

        if probability > 0.5:
            recommendation = "warn"
        elif probability > 0.3:
            recommendation = "block"
        else:
            recommendation = "proceed"

        probability = min(1.0, probability)

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"regret_probability": probability}),
            score=1.0 - probability,
            metadata={
                "regret_probability": probability,
                "risk_factors": risk_factors,
                "protective_factors": protective_factors,
                "recommendation": recommendation,
                "fallback": True
            }
        )


_singleton: Optional[RegretPredictor] = None


def get_regret_predictor() -> RegretPredictor:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = RegretPredictor()
    return _singleton