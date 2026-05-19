"""
Módulo 83: Example Freshness Analyzer
======================================
Evalúa si los ejemplos son recientes o desactualizados.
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
class FreshnessResult:
    freshness_score: float
    is_fresh: bool
    examples_dates: List[str]
    outdated_examples: List[str]
    summary: str
    is_ai_generated: bool = False


class ExampleFreshnessAnalyzer:
    RECENT_KEYWORDS = ['2024', '2025', '2026', 'reciente', 'recientísimo', 'latest', 'actualizado', 'nuevo', 'nueva', 'this year', 'año']
    OUTDATED_KEYWORDS = ['2018', '2019', '2020', '2021', '2022', 'antiguo', 'old', 'obsoleto', 'desactualizado', 'outdated']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> FreshnessResult:
        self._analysis_count += 1
        text_lower = text.lower()
        
        recent_count = sum(1 for kw in self.RECENT_KEYWORDS if kw in text_lower)
        outdated_count = sum(1 for kw in self.OUTDATED_KEYWORDS if kw in text_lower)
        
        dates_found = re.findall(r'\b(20\d{2})\b', text)
        
        freshness = 0.5
        if recent_count > outdated_count:
            freshness = min(0.7 + (recent_count * 0.05), 1.0)
        elif outdated_count > recent_count:
            freshness = max(0.5 - (outdated_count * 0.1), 0.1)
        
        outdated = [f"202{str(i)}" for i in range(2, 3) if f"202{i}" in text]
        
        return FreshnessResult(
            freshness_score=freshness,
            is_fresh=freshness >= 0.5,
            examples_dates=list(set(dates_found))[:5],
            outdated_examples=outdated[:3],
            summary=f"Freshness: {int(freshness*100)}%. Fechas: {', '.join(list(set(dates_found))[:3]) if dates_found else 'No detectadas'}",
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> FreshnessResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)
        prompt = """Evalúa si los ejemplos del contenido son recientes o antiguos.
Responde SOLO con JSON: {"freshness_score": 0.0-1.0, "is_fresh": true/false, "examples_dates": [...]}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return FreshnessResult(
                    freshness_score=data.get('freshness_score', 0.5),
                    is_fresh=data.get('is_fresh', True),
                    examples_dates=data.get('examples_dates', [])[:5],
                    outdated_examples=data.get('outdated_examples', [])[:3],
                    summary=f"Freshness: {int(data.get('freshness_score',0.5)*100)}% según IA",
                    is_ai_generated=True
                )
        except: pass
        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {"total_analyses": self._analysis_count, "model": "ExampleFreshnessAnalyzer v1.0"}


def create_example_freshness_analyzer(ai_client=None) -> ExampleFreshnessAnalyzer:
    return ExampleFreshnessAnalyzer(ai_client=ai_client)


def get_example_freshness_analyzer():
    return create_example_freshness_analyzer()