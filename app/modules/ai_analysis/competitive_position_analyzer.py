"""
Módulo 99: Competitive Position Analyzer
==========================================
Analiza el posicionamiento competitivo del contenido.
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
class CompetitivePositionResult:
    position: str
    differentiators: List[str]
    competitive_mentions: int
    summary: str
    is_ai_generated: bool = False


class CompetitivePositionAnalyzer:
    COMPETITIVE_KEYWORDS = ['competidor', 'competitor', 'rival', 'alternativa', 'alternative', 'comparación', 'comparison', 'vs', 'versus', 'mejor que', 'better than', 'único', 'unique', 'diferente', 'different', 'destacado', 'outstanding']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> CompetitivePositionResult:
        self._analysis_count += 1
        text_lower = text.lower()
        
        differentiators = []
        if 'único' in text_lower or 'unique' in text_lower: differentiators.append('Único')
        if 'mejor' in text_lower or 'best' in text_lower: differentiators.append('Superior')
        if 'diferente' in text_lower or 'different' in text_lower: differentiators.append('Diferente')
        if 'innovador' in text_lower or 'innovative' in text_lower: differentiators.append('Innovador')
        
        competitive_count = sum(1 for kw in self.COMPETITIVE_KEYWORDS if kw in text_lower)
        
        if len(differentiators) >= 2:
            position = 'diferenciado'
        elif len(differentiators) == 1:
            position = 'moderado'
        else:
            position = 'genérico'
        
        return CompetitivePositionResult(
            position=position,
            differentiators=differentiators[:4],
            competitive_mentions=competitive_count,
            summary=f"Posicionamiento: {position}. Diferenciadores: {', '.join(differentiators) if differentiators else 'Ninguno'}. Menciones competitivas: {competitive_count}",
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> CompetitivePositionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)
        prompt = "Analiza el posicionamiento competitivo del contenido. Responde SOLO con JSON: {\"position\": \"diferenciado/moderado/genérico\", \"differentiators\": [...], \"competitive_mentions\": N}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return CompetitivePositionResult(data.get('position','genérico'), data.get('differentiators',[]), data.get('competitive_mentions',0), f"Posición: {data.get('position','genérico')}", True)
        except: pass
        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {"total_analyses": self._analysis_count, "model": "CompetitivePositionAnalyzer v1.0"}


def create_competitive_position_analyzer(ai_client=None) -> CompetitivePositionAnalyzer:
    return CompetitivePositionAnalyzer(ai_client=ai_client)


def get_competitive_position_analyzer():
    return create_competitive_position_analyzer()