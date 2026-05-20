"""
Pause IA - Pause Cause Analyzer
================================
Módulo PA2: Ollama interpreta los últimos 100 logs de red previos a la pausa
para informar si el usuario pausó debido a una degradación silenciosa del ancho de banda.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Optional, Dict, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class PauseCause(Enum):
    """Causa detectada de la pausa."""
    USER_REQUEST = "user_request"
    BANDWIDTH_DEGRADATION = "bandwidth_degradation"
    RATE_LIMIT = "rate_limit"
    NETWORK_ERROR = "network_error"
    RESOURCE_LIMIT = "resource_limit"
    IDLE_TIMEOUT = "idle_timeout"
    UNKNOWN = "unknown"


@dataclass
class CauseAnalysis:
    """Análisis de causa de pausa."""
    cause: PauseCause
    confidence: float
    details: str
    evidence: List[str]


class PauseCauseAnalyzer:
    """
    Analizador de causa de pausa.
    Interpreta logs de red para determinar por qué se pausó.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def analyze(self, recent_logs: List[str]) -> CauseAnalysis:
        """
        Analiza los logs recientes para determinar la causa.

        Args:
            recent_logs: Lista de últimos 100 logs de red

        Returns:
            CauseAnalysis con causa detectada
        """
        if self.ai_client and self.ai_client.is_available():
            return self._analyze_with_ai(recent_logs)
        return self._analyze_fallback(recent_logs)

    def _analyze_with_ai(self, logs: List[str]) -> CauseAnalysis:
        """Analiza usando Ollama."""
        log_text = "\n".join(logs[-50:])  # Últimos 50 para no sobrecargar

        prompt = f"""Analiza estos logs de red para determinar la causa de la pausa:

{log_text}

Responde SOLO con JSON:
{{"cause": "user_request/bandwidth_degradation/rate_limit/network_error/resource_limit/idle_timeout/unknown", "confidence": X.X, "details": "...", "evidence": ["...", "..."]}}"""

        try:
            result = self.ai_client.analyze(prompt, "pause_cause")
            if result.success:
                data = result.metadata
                return CauseAnalysis(
                    cause=PauseCause(data.get('cause', 'unknown')),
                    confidence=data.get('confidence', 0.5),
                    details=data.get('details', ''),
                    evidence=data.get('evidence', [])
                )
        except Exception as e:
            logger.warning(f"IA cause analysis failed: {e}")

        return self._analyze_fallback(logs)

    def _analyze_fallback(self, logs: List[str]) -> CauseAnalysis:
        """Analiza usando heurísticas."""
        log_text = " ".join(logs).lower()

        # Detectar patrones comunes
        if any(w in log_text for w in ['paused by user', 'manual pause', 'user requested']):
            return CauseAnalysis(
                cause=PauseCause.USER_REQUEST,
                confidence=0.95,
                details="Pausa solicitada manualmente por el usuario",
                evidence=["Logs indican pausa manual"]
            )

        if any(w in log_text for w in ['bandwidth', 'slow', 'degraded', 'throttled']):
            return CauseAnalysis(
                cause=PauseCause.BANDWIDTH_DEGRADATION,
                confidence=0.7,
                details="Detectada degradación de ancho de banda",
                evidence=[" keywords de ancho de banda en logs"]
            )

        if any(w in log_text for w in ['429', 'rate limit', 'too many requests']):
            return CauseAnalysis(
                cause=PauseCause.RATE_LIMIT,
                confidence=0.85,
                details="Límite de tasa alcanzado",
                evidence=["Código 429 o keywords de rate limit"]
            )

        if any(w in log_text for w in ['timeout', 'connection lost', 'network error']):
            return CauseAnalysis(
                cause=PauseCause.NETWORK_ERROR,
                confidence=0.8,
                details="Error de red detectado",
                evidence=["Errores de conexión en logs"]
            )

        return CauseAnalysis(
            cause=PauseCause.UNKNOWN,
            confidence=0.3,
            details="No se pudo determinar la causa",
            evidence=[]
        )


def get_pause_cause_analyzer(ai_client=None) -> PauseCauseAnalyzer:
    return PauseCauseAnalyzer(ai_client)