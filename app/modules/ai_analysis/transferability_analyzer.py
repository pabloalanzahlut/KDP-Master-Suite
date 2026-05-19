"""
Módulo 79: Transferability Analyzer
===================================
Evalúa si el conocimiento es transferible a otros nichos/industrias.
Usa Ollama cuando está disponible.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TransferabilityResult:
    transferability_score: float
    is_transferable: bool
    applicable_niches: List[str]
    transferable_skills: List[str]
    summary: str
    is_ai_generated: bool = False


class TransferabilityAnalyzer:
    TRANSFERABLE_KEYWORDS = ['principio', 'principle', 'concepto', 'concept', 'framework', 'metodología', 'strategy', 'modelo', 'proceso', 'best practice']
    NICHE_KEYWORDS = ['amazon', 'kdp', 'youtube', 'facebook', 'instagram', 'tiktok', 'shopify', 'etsy', 'Udemy', 'coursera']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> TransferabilityResult:
        self._analysis_count += 1
        text_lower = text.lower()
        
        transferable_count = sum(1 for kw in self.TRANSFERABLE_KEYWORDS if kw in text_lower)
        niche_specific = sum(1 for kw in self.NICHE_KEYWORDS if kw in text_lower)
        
        transfer_score = min(transferable_count / 5, 1.0)
        niche_penalty = min(niche_specific / 3, 0.5)
        
        final_score = max(min(transfer_score - niche_penalty + 0.3, 1.0), 0.0)
        
        applicable = []
        for kw in self.NICHE_KEYWORDS:
            if kw in text_lower:
                applicable.append(kw)
        
        return TransferabilityResult(
            transferability_score=final_score,
            is_transferable=final_score >= 0.5,
            applicable_niches=applicable[:5],
            transferable_skills=['estrategia', 'proceso', 'framework'] if transferable_count > 0 else [],
            summary=f"Transferibilidad: {int(final_score*100)}%. {'Aplicable a otros nichos' if final_score >= 0.5 else 'Especializado en nicho'}",
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> TransferabilityResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)
        prompt = """Evalúa si el conocimiento puede transferirse a otros nichos.
Responde SOLO con JSON: {"transferability_score": 0.0-1.0, "is_transferable": true/false, "applicable_niches": [...]}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return TransferabilityResult(
                    transferability_score=data.get('transferability_score', 0.5),
                    is_transferable=data.get('is_transferable', True),
                    applicable_niches=data.get('applicable_niches', [])[:5],
                    transferable_skills=data.get('transferable_skills', []),
                    summary=f"Transferibilidad: {int(data.get('transferability_score',0.5)*100)}% según IA",
                    is_ai_generated=True
                )
        except: pass
        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {"total_analyses": self._analysis_count, "model": "TransferabilityAnalyzer v1.0"}


def create_transferability_analyzer(ai_client=None) -> TransferabilityAnalyzer:
    return TransferabilityAnalyzer(ai_client=ai_client)


def get_transferability_analyzer():
    return create_transferability_analyzer()