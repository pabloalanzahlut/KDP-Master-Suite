"""
Módulo 72: Call to Action Detector
==================================
Identifica CTAs (Call to Action) y llamadas a la acción en el contenido.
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
class CallToAction:
    action: str
    cta_type: str
    urgency: str
    context: str


@dataclass
class CTADetectionResult:
    ctas: List[CallToAction]
    total_count: int
    high_urgency: int
    primary_cta: Optional[str]
    summary: str
    is_ai_generated: bool = False


class CallToActionDetector:
    CTA_PATTERNS = {
        'immediate': [
            r'(?:suscríbete|subscrib|like|comenta|comparte|descarga)\s+(?:ahora|ahora\s+mismo|immediately|ya)',
            r'(?:no\s+esperes|don\'t\s+wait|act\s+now)',
            r'(?:última|limited|only\s+today|exclusive)\s+(?:vez|oportunidad|oferta)',
            r'(?:regístrate|register|únete|join)\s+(?:ya|ahora|immediately)'
        ],
        'delayed': [
            r'(?:visita|visit|revisa|check)\s+(?:mi\s+)?(canal|web|blog|web)',
            r'(?:suscríbete|subscrib)\s+(?:al|to)\s+(?:canal|channel)',
            r'(?:más\s+información|more\s+info|learn\s+more)',
            r'(?:descarga|download)\s+(?:el|la)?\s+(?:guía|guide|ebook)'
        ],
        'engagement': [
            r'(?:comenta|comment|deja|leave)\s+(?:tu|tu)?\s+(?:opinión|comment|feedback)',
            r'(?:comparte|share)\s+(?:con|with)?\s+(?:tus|your)?\s+(?:amigos|friends)',
            r'(?:dale\s+like|like|give\s+a\s+like)',
            r'(?:suscríbete|subscrib)\s+(?:y|and)\s+(?:activa|turn\s+on)'
        ]
    }

    CTA_TYPES = {
        'subscribe': ['suscríbete', 'subscrib', 'suscribe', 'subscribe'],
        'download': ['descarga', 'download', 'obtener', 'get'],
        'buy': ['compra', 'buy', 'adquirir', 'purchase', 'comprar'],
        'share': ['comparte', 'share', 'distribute'],
        'comment': ['comenta', 'comment', 'opina'],
        'visit': ['visita', 'visit', 'revisa', 'check']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> CTADetectionResult:
        self._detection_count += 1

        ctas = []
        urgent_count = 0
        primary_cta = None

        for urgency, patterns in self.CTA_PATTERNS.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    cta_text = match.group(0)[:80]
                    cta_type = self._classify_cta(text_lower=match.group(0).lower())

                    ctas.append(CallToAction(
                        action=cta_text,
                        cta_type=cta_type,
                        urgency=urgency,
                        context=text[max(0, match.start()-30):match.end()+30].strip()
                    ))

                    if urgency == 'immediate':
                        urgent_count += 1
                    if not primary_cta:
                        primary_cta = cta_type

        summary = f"Se detectaron {len(ctas)} CTAs. {urgent_count} de alta urgencia."

        return CTADetectionResult(
            ctas=ctas[:15],
            total_count=len(ctas),
            high_urgency=urgent_count,
            primary_cta=primary_cta,
            summary=summary,
            is_ai_generated=False
        )

    def _classify_cta(self, text_lower: str) -> str:
        for cta_type, keywords in self.CTA_TYPES.items():
            if any(kw in text_lower for kw in keywords):
                return cta_type
        return 'other'

    def detect_with_ai(self, text: str) -> CTADetectionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)

        prompt = """Eres un detector de llamadas a la acción (CTAs). Identifica todos los CTAs
en el siguiente contenido y clasifícalos por urgencia.

Responde SOLO con JSON: {"ctas": [{"action": "...", "cta_type": "subscribe/download/buy/share/comment", "urgency": "immediate/delayed/engagement"}], "high_urgency": N}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                cta_items = []
                for c in data.get('ctas', []):
                    cta_items.append(CallToAction(
                        action=c.get('action', '')[:80],
                        cta_type=c.get('cta_type', 'other'),
                        urgency=c.get('urgency', 'delayed'),
                        context=''
                    ))

                return CTADetectionResult(
                    ctas=cta_items[:15],
                    total_count=len(cta_items),
                    high_urgency=data.get('high_urgency', 0),
                    primary_cta=cta_items[0].cta_type if cta_items else None,
                    summary=f"Se detectaron {len(cta_items)} CTAs con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI CTA detection failed: {e}")

        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {
            "total_detections": self._detection_count,
            "model": "CallToActionDetector v1.0"
        }


def create_call_to_action_detector(ai_client=None) -> CallToActionDetector:
    return CallToActionDetector(ai_client=ai_client)


_global_detector: Optional[CallToActionDetector] = None


def get_call_to_action_detector() -> CallToActionDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_call_to_action_detector()
    return _global_detector