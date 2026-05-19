"""
MÃ³dulo Cognitivo 1: Space Predictor
====================================
IA predice GB recuperables analizando cachÃ©.
Fallback: anÃ¡lisis regex de tamaÃ±o de carpetas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import Optional, Dict, Any
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class SpacePredictor:
    """
    Predice espacio a liberar anÃ¡lisis de cachÃ©.
    Usa Ollama si disponible, fallback regex local.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._fallback_enabled = True

    def _analyze_with_ai(self, cache_dirs: Dict[str, int]) -> Dict[str, Any]:
        """AnÃ¡lisis con IA (Ollama)."""
        if not self.ai_client or not self.ai_client.is_available():
            return self._analyze_fallback(cache_dirs)

        prompt = f"""Analiza el siguiente diccionario de directorios de cachÃ© y sus tamaÃ±os en bytes:
{cache_dirs}

Responde SOLO con JSON:
{{"predicted_gb": X.X, "confidence": "high/medium/low", "top_cleanup_targets": ["dir1", "dir2"], "rationale": "..."}}"""

        try:
            result = self.ai_client.analyze(str(cache_dirs), "space_predictor", prompt)
            if result.success:
                return result.metadata
        except Exception as e:
            logger.warning(f"IA no disponible: {e}")

        return self._analyze_fallback(cache_dirs)

    def _analyze_fallback(self, cache_dirs: Dict[str, int]) -> Dict[str, Any]:
        """AnÃ¡lisis fallback (regex/heurÃ­sticas)."""
        total = sum(cache_dirs.values())
        predicted_gb = total / (1024**3) * 0.7

        sorted_dirs = sorted(cache_dirs.items(), key=lambda x: x[1], reverse=True)
        top_targets = [d[0] for d in sorted_dirs[:3]]

        return {
            'predicted_gb': round(predicted_gb, 2),
            'confidence': 'medium',
            'top_cleanup_targets': top_targets,
            'rationale': 'AnÃ¡lisis heurÃ­stico: ~70% del tamaÃ±o total es recuperable'
        }

    def predict(self, cache_dirs: Dict[str, int]) -> Dict[str, Any]:
        """Predice espacio a liberar."""
        if self.ai_client:
            return self._analyze_with_ai(cache_dirs)
        return self._analyze_fallback(cache_dirs)

    def clean(self) -> CleanResult:
        """Ejecuta predicciÃ³n y retorna resultado."""
        from ..cache_orchestrator import CacheOrchestrator
        orchestrator = CacheOrchestrator()
        space = orchestrator.get_space_summary()

        prediction = self.predict(space)

        return CleanResult(
            success=True,
            module_name='SpacePredictor',
            category=CleanCategory.IA,
            bytes_freed=int(prediction.get('predicted_gb', 0) * 1024**3),
            files_affected=0,
            metadata=prediction
        )


def create_predictor(ai_client=None) -> SpacePredictor:
    return SpacePredictor(ai_client=ai_client)
