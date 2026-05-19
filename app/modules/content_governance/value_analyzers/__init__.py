"""
Content Governance - Value Analyzers Module
===========================================
Módulos 11-20: Análisis de valor incremental y comparativo.
Determina si nuevo contenido aporta valor significativo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ValueDecision(Enum):
    OVERWRITE = "overwrite"
    FUSE = "fuse"
    KEEP_BOTH = "keep_both"
    DISCARD = "discard"
    REVIEW = "review"


class SimilarityLevel(Enum):
    IDENTICAL = "identical"
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    NONE = "none"


@dataclass
class ValueAnalysisResult:
    decision: ValueDecision
    confidence: float
    similarity_score: float
    incremental_value: float
    message: str
    details: Dict[str, Any]
    reasoning: Optional[str] = None


def _load_ai_client():
    """Carga cliente IA con fallback."""
    try:
        from app.modules.ai_analysis import OllamaAIClient
        return OllamaAIClient()
    except ImportError:
        logger.warning("ValueAnalyzers: Ollama no disponible, usando fallback local")
        return None


def cosine_similarity(text1: str, text2: str) -> float:
    """Calcula similitud cosina básica entre textos (fallback local)."""
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())

    if not words1 or not words2:
        return 0.0

    intersection = len(words1 & words2)
    union = len(words1 | words2)

    return intersection / union if union > 0 else 0.0


__all__ = [
    'ValueDecision',
    'SimilarityLevel',
    'ValueAnalysisResult',
    'cosine_similarity'
]

__version__ = '1.0.0'