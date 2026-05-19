"""
Módulo 86: Success Metric Extractor
===================================
Extrae cómo el autor define el éxito (KPIs, métricas objetivo).
Usa Ollama cuando está disponible, fallback local.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SuccessMetricItem:
    metric: str
    value: str
    context: str


@dataclass
class SuccessMetricResult:
    metrics: List[SuccessMetricItem]
    total_count: int
    summary: str
    is_ai_generated: bool = False


class SuccessMetricExtractor:
    SUCCESS_PATTERNS = [
        r'(?:éxito|success)\s+(?:se|mide|definido)\s+como\s+([^\.]+)',
        r'(?:objetivo|goal|target)\s+[:\-]?\s*([^\.]+)',
        r'(?:lograr|achieve)\s+([^\.]+?)\s+(?:al|por)\s+mes',
        r'(?:meta|target)\s+([^\.]+?)\s+(?:al|por)\s+(?:mes|año|año)',
        r'(?:rentabilidad|profitability)\s+([^\.]+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> SuccessMetricResult:
        self._extraction_count += 1
        metrics = []
        
        for pattern in self.SUCCESS_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                metrics.append(SuccessMetricItem(
                    metric=match.group(1).strip()[:50] if match.lastindex else match.group(0).strip()[:50],
                    value=match.group(0).strip()[:80],
                    context=text[max(0, match.start()-20):match.end()+30].strip()
                ))
        
        return SuccessMetricResult(
            metrics=metrics[:10],
            total_count=len(metrics),
            summary=f"Se identificaron {len(metrics)} métricas de éxito",
            is_ai_generated=False
        )

    def extract_with_ai(self, text: str) -> SuccessMetricResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)
        prompt = "Extrae cómo se define el éxito en el contenido (métricas, objetivos, metas). Responde SOLO con JSON: {\"metrics\": [{\"metric\": \"...\", \"value\": \"...\"}]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [SuccessMetricItem(m.get('metric','')[:50], m.get('value','')[:80], '') for m in data.get('metrics',[])]
                return SuccessMetricResult(items, len(items), f"Se identificaron {len(items)} métricas", True)
        except: pass
        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {"total_extractions": self._extraction_count, "model": "SuccessMetricExtractor v1.0"}


def create_success_metric_extractor(ai_client=None) -> SuccessMetricExtractor:
    return SuccessMetricExtractor(ai_client=ai_client)


def get_success_metric_extractor():
    return create_success_metric_extractor()