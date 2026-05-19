"""
Módulo 95: Engagement Pattern Analyzer
======================================
Analiza patrones de engagement (enganche) del contenido.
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
class EngagementPatternResult:
    engagement_score: float
    pattern_type: str
    hooks_detected: List[str]
    summary: str
    is_ai_generated: bool = False


class EngagementPatternAnalyzer:
    HOOK_PATTERNS = [
        r'¿sabes\s+([^\?]+)',
        r'¿qué\s+pasa\s+si',
        r'imagina\s+([^\.]+)',
        r'¿qué\s+passaría\s+si',
        r'¿te\s+has\s+preguntado',
        r'error\s+común',
        'haz esto',
        'descubre',
        'aprende',
        'consejo',
        'secreto',
        'tip'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> EngagementPatternResult:
        self._analysis_count += 1
        hooks = []
        
        for pattern in self.HOOK_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                hooks.append(match.group(0)[:50])
        
        engagement = min(0.3 + len(hooks) * 0.15, 1.0)
        
        if len(hooks) >= 3:
            pattern = 'alto'
        elif len(hooks) >= 1:
            pattern = 'medio'
        else:
            pattern = 'bajo'
        
        return EngagementPatternResult(
            engagement_score=engagement,
            pattern_type=pattern,
            hooks_detected=hooks[:5],
            summary=f"Engagement: {pattern} ({int(engagement*100)}%). {len(hooks)} ganchos detectados",
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> EngagementPatternResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)
        prompt = "Analiza los patrones de engagement del contenido (ganchos, preguntas, frases pegadizas). Responde SOLO con JSON: {\"engagement_score\": 0.0-1.0, \"pattern_type\": \"alto/medio/bajo\", \"hooks_detected\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return EngagementPatternResult(data.get('engagement_score',0.5), data.get('pattern_type','medio'), data.get('hooks_detected',[]), f"Engagement: {data.get('pattern_type','medio')}", True)
        except: pass
        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {"total_analyses": self._analysis_count, "model": "EngagementPatternAnalyzer v1.0"}


def create_engagement_pattern_analyzer(ai_client=None) -> EngagementPatternAnalyzer:
    return EngagementPatternAnalyzer(ai_client=ai_client)


def get_engagement_pattern_analyzer():
    return create_engagement_pattern_analyzer()