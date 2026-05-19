"""
Módulo 76: Risk Detector
=========================
Identifica advertencias de riesgos, peligros y warnings en el contenido.
Usa Ollama cuando está disponible, con fallback local por patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class RiskItem:
    risk_text: str
    risk_type: str
    severity: str
    context: str


@dataclass
class RiskDetectionResult:
    risks: List[RiskItem]
    total_count: int
    high_severity: int
    categories: List[str]
    summary: str
    is_ai_generated: bool = False


class RiskDetector:
    RISK_PATTERNS = {
        'critical': [
            r'(?:peligro|danger|never|jamás|never)\s+([^\.]+)',
            r'(?:riesgo|critical|CRÍTICO)\s+([^\.]+)',
            r'(?:nunca|never)\s+debes\s+([^\.]+)'
        ],
        'high': [
            r'(?:advertencia|warning|alerta|precaución)\s+([^\.]+)',
            r'(?:cuidado|atención|importante)\s+([^\.]+)',
            r'(?:evitar|avoid|prevenga)\s+([^\.]+)'
        ],
        'medium': [
            r'(?:riesgo|risk)\s+([^\.]+)',
            r'(?:problema|issue|issue)\s+([^\.]+)',
            r'(?:complicación|complication)\s+([^\.]+)'
        ]
    }

    RISK_TYPES = {
        'legal': ['legal', 'ley', 'leyes', 'jurídico', 'demanda', 'lawsuit'],
        'financial': ['dinero', 'money', 'inversión', 'inversion', 'perdida', 'pérdida'],
        'technical': ['error', 'bug', 'fallo', 'problema técnico'],
        'security': ['hack', 'virus', 'seguridad', 'security', 'robo'],
        'reputation': ['reputación', 'reputation', 'imagen', 'marca']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> RiskDetectionResult:
        self._detection_count += 1

        risks = []
        high_severity = 0
        categories = []

        for severity, patterns in self.RISK_PATTERNS.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    risk_text = match.group(0)[:100]
                    risk_type = self._classify_risk(risk_text)

                    risks.append(RiskItem(
                        risk_text=risk_text,
                        risk_type=risk_type,
                        severity=severity,
                        context=text[max(0, match.start()-20):match.end()+30].strip()
                    ))

                    if severity == 'critical':
                        high_severity += 1
                    if risk_type not in categories:
                        categories.append(risk_type)

        summary = f"Se identificaron {len(risks)} riesgos. {high_severity} críticos."

        return RiskDetectionResult(
            risks=risks[:10],
            total_count=len(risks),
            high_severity=high_severity,
            categories=categories[:5],
            summary=summary,
            is_ai_generated=False
        )

    def _classify_risk(self, text: str) -> str:
        text_lower = text.lower()
        for rtype, keywords in self.RISK_TYPES.items():
            if any(kw in text_lower for kw in keywords):
                return rtype
        return 'general'

    def detect_with_ai(self, text: str) -> RiskDetectionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)

        prompt = """Eres un detector de riesgos. Identifica advertencias, peligros y risks
en el siguiente contenido.

Responde SOLO con JSON: {"risks": [{"risk_text": "...", "risk_type": "legal/financial/technical/security/reputation", "severity": "critical/high/medium"}], "high_severity": N}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                risk_items = []
                for r in data.get('risks', []):
                    risk_items.append(RiskItem(
                        risk_text=r.get('risk_text', '')[:100],
                        risk_type=r.get('risk_type', 'general'),
                        severity=r.get('severity', 'medium'),
                        context=''
                    ))

                return RiskDetectionResult(
                    risks=risk_items[:10],
                    total_count=len(risk_items),
                    high_severity=data.get('high_severity', 0),
                    categories=list(set([r.risk_type for r in risk_items]))[:5],
                    summary=f"Se identificaron {len(risk_items)} riesgos con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI risk detection failed: {e}")

        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {"total_detections": self._detection_count, "model": "RiskDetector v1.0"}


def create_risk_detector(ai_client=None) -> RiskDetector:
    return RiskDetector(ai_client=ai_client)


_global_detector: Optional[RiskDetector] = None


def get_risk_detector() -> RiskDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_risk_detector()
    return _global_detector