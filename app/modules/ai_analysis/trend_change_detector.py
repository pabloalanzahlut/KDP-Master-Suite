"""
Módulo 88: Trend Change Detector
================================
Detecta menciones a tendencias emergentes y cambios de tendencia.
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
class TrendItem:
    trend: str
    direction: str
    context: str


@dataclass
class TrendChangeResult:
    trends: List[TrendItem]
    total_count: int
    emerging: int
    declining: int
    summary: str
    is_ai_generated: bool = False


class TrendChangeDetector:
    TREND_PATTERNS = [
        r'(?:tendencia|trend)\s+(?:emergente|emerging|nueva|new)\s+([^\.]+)',
        r'(?:creciente|growing|al alza|on the rise)\s+([^\.]+)',
        r'(?:decline|declinando|en declive)\s+([^\.]+)',
        r'(?:futuro|future|próximo|next)\s+([^\.]+)',
        r'(?:cambio|change|shift)\s+en\s+([^\.]+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> TrendChangeResult:
        self._detection_count += 1
        trends = []
        emerging = 0
        declining = 0
        
        text_lower = text.lower()
        
        if any(k in text_lower for k in ['tendencia', 'trend', 'emergente', 'emerging', 'nueva', 'new', 'creciente', 'growing']):
            emerging += 1
            trends.append(TrendItem("Tendencia detectada", "emerging", text[:80]))
        
        if any(k in text_lower for k in ['declive', 'decline', 'disminuyendo', 'decreasing']):
            declining += 1
            trends.append(TrendItem("Declive detectado", "declining", text[:80]))
        
        return TrendChangeResult(
            trends=trends[:10],
            total_count=len(trends),
            emerging=emerging,
            declining=declining,
            summary=f"Se identificaron {len(trends)} tendencias. {emerging} emergentes, {declining} en declive",
            is_ai_generated=False
        )

    def detect_with_ai(self, text: str) -> TrendChangeResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)
        prompt = "Identifica tendencias emergentes y cambios de tendencia en el contenido. Responde SOLO con JSON: {\"trends\": [{\"trend\": \"...\", \"direction\": \"emerging/declining\"}], \"emerging\": N, \"declining\": N}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [TrendItem(t.get('trend',''), t.get('direction','unknown'), '') for t in data.get('trends',[])]
                return TrendChangeResult(items, len(items), data.get('emerging',0), data.get('declining',0), f"Se detectaron {len(items)} tendencias", True)
        except: pass
        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {"total_detections": self._detection_count, "model": "TrendChangeDetector v1.0"}


def create_trend_change_detector(ai_client=None) -> TrendChangeDetector:
    return TrendChangeDetector(ai_client=ai_client)


def get_trend_change_detector():
    return create_trend_change_detector()