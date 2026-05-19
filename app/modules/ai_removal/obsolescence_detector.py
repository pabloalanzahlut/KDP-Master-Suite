"""
ObsolescenceDetector - Módulo 34
=================================
Detecta contenido obsoleto o desactualizado en la cola.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
import re
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Eres un detective de información obsoleta para KDP.
Analiza videos en cola y detecta contenido desactualizado o irrelevante.
Responde SOLO con JSON:
{"stale_items": [{"video_id": "...", "title": "...", "reason": "...", "severity": "high/medium/low", "suggested_action": "remove/keep/review"}], "total_stale": N}"""


class ObsolescenceDetector:
    """
    Detecta contenido obsoleto en la cola.
    Usa IA + heuristics para identificar items desactualizados.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()
        self._stale_keywords = [
            "2020", "2021", "2022", "outdated", "deprecated",
            "old version", "legacy", "beta", "alpha"
        ]

    def scan(
        self,
        queue_items: List[Dict[str, Any]],
        reference_date: Optional[str] = None
    ) -> AIAnalysisResult:
        """
        Escanea la cola en busca de items obsoletos.

        Args:
            queue_items: Items en cola
            reference_date: Fecha de referencia (opcional)

        Returns:
            Lista de items obsoletos
        """
        if not queue_items:
            return self._empty_result()

        if not self._client.is_available():
            return self._heuristic_scan(queue_items)

        context = self._build_context(queue_items)

        result = self._client.analyze(
            text=context,
            analysis_type="obsolete",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._heuristic_scan(queue_items)
        else:
            return self._heuristic_scan(queue_items)

        return result

    def _build_context(self, items: List[Dict]) -> str:
        """Construye contexto para análisis."""
        context = "QUEUE ITEMS:\n"
        for item in items[:15]:
            title = item.get("title", "Unknown")
            uploaded = item.get("uploaded_at", "unknown")
            status = item.get("status", "unknown")
            context += f"- {title} (uploaded: {uploaded}, status: {status})\n"
        return context

    def _heuristic_scan(self, items: List[Dict]) -> AIAnalysisResult:
        """Escaneo heurístico."""
        stale = []

        for item in items:
            title = item.get("title", "").lower()
            uploaded = item.get("uploaded_at", "")

            reason = ""
            severity = "low"
            action = "keep"

            if any(kw in title for kw in self._stale_keywords):
                reason = "Contains outdated keywords in title"
                severity = "high"
                action = "remove"

            if uploaded:
                try:
                    upload_date = datetime.fromisoformat(uploaded.replace("Z", "+00:00"))
                    age_days = (datetime.now() - upload_date.replace(tzinfo=None)).days

                    if age_days > 730:
                        reason = f"Uploaded {age_days} days ago (>2 years)"
                        severity = "medium"
                        action = "review"
                except:
                    pass

            if item.get("status") == "failed":
                reason = "Failed download - no value"
                severity = "high"
                action = "remove"

            if reason:
                stale.append({
                    "video_id": item.get("id", "unknown"),
                    "title": item.get("title", "Unknown"),
                    "reason": reason,
                    "severity": severity,
                    "suggested_action": action
                })

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"stale_items": stale}),
            score=0.7,
            metadata={
                "stale_items": stale,
                "total_stale": len(stale),
                "fallback": True
            }
        )

    def _empty_result(self) -> AIAnalysisResult:
        """Resultado para cola vacía."""
        return AIAnalysisResult(
            success=True,
            content="{}",
            score=0.0,
            metadata={"stale_items": [], "total_stale": 0}
        )


_singleton: Optional[ObsolescenceDetector] = None


def get_obsolescence_detector() -> ObsolescenceDetector:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = ObsolescenceDetector()
    return _singleton