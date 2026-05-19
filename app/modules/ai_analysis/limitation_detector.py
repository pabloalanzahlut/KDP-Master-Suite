"""
Módulo 92: Limitation Detector
==============================
Detecta limitaciones, supuestos y condiciones del contenido.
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
class LimitationItem:
    limitation: str
    type: str
    context: str


@dataclass
class LimitationDetectionResult:
    limitations: List[LimitationItem]
    total_count: int
    assumptions_count: int
    conditions_count: int
    summary: str
    is_ai_generated: bool = False


class LimitationDetector:
    LIMITATION_PATTERNS = [
        r'(?:limitación|limitation)\s+[:\-]?\s*([^\.]+)',
        r'(?:no\s+(?:es|aplica|funciona))\s+([^\.]+?)\s+cuando',
        r'(?:excepto|except)\s+([^\.]+)',
        r'(?:supuesto|assumption)\s+[:\-]?\s*([^\.]+)',
        r'(?:condición|condition)\s+[:\-]?\s*([^\.]+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> LimitationDetectionResult:
        self._detection_count += 1
        limitations = []
        assumptions = 0
        conditions = 0
        
        text_lower = text.lower()
        
        if any(k in text_lower for k in ['limitación', 'limitation', 'excepto', 'except']):
            limitations.append(LimitationItem("Limitación detectada", "limitation", text[:60]))
        
        if any(k in text_lower for k in ['supuesto', 'assumption', 'asumiendo', 'assuming']):
            assumptions += 1
        
        if any(k in text_lower for k in ['condición', 'condition', 'si y solo si', 'if and only if']):
            conditions += 1
        
        return LimitationDetectionResult(
            limitations=limitations[:10],
            total_count=len(limitations) + assumptions + conditions,
            assumptions_count=assumptions,
            conditions_count=conditions,
            summary=f"Se identificaron {len(limitations)} limitaciones explícitas, {assumptions} supuestos, {conditions} condiciones",
            is_ai_generated=False
        )

    def detect_with_ai(self, text: str) -> LimitationDetectionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)
        prompt = "Detecta limitaciones, supuestos y condiciones del contenido. Responde SOLO con JSON: {\"limitations\": [{\"limitation\": \"...\", \"type\": \"limitation/assumption/condition\"}], \"assumptions_count\": N, \"conditions_count\": N}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [LimitationItem(l.get('limitation',''), l.get('type','unknown'), '') for l in data.get('limitations',[])]
                return LimitationDetectionResult(items, len(items), data.get('assumptions_count',0), data.get('conditions_count',0), f"Se detectaron {len(items)} limitaciones", True)
        except: pass
        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {"total_detections": self._detection_count, "model": "LimitationDetector v1.0"}


def create_limitation_detector(ai_client=None) -> LimitationDetector:
    return LimitationDetector(ai_client=ai_client)


def get_limitation_detector():
    return create_limitation_detector()