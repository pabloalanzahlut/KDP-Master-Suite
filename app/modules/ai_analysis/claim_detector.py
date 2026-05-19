"""
Módulo 57: Claim Detector
========================
Detecta afirmaciones de resultados, promesas y claims en el contenido.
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
class ClaimItem:
    claim_text: str
    claim_type: str
    verifiability: str
    context: str


@dataclass
class ClaimDetectionResult:
    claims: List[ClaimItem]
    total_claims: int
    verified_claims: int
    unverified_claims: int
    warnings: List[str]
    summary: str
    is_ai_generated: bool = False


class ClaimDetector:
    GUARANTEE_PATTERNS = [
        r'\b(garantizado|100%|sin riesgo|zero risk|sin duda)\b',
        r'\b(te aseguro|te garantizo|te prometo)\b',
        r'\b(siempre|nunca falla|funciona siempre)\b',
        r'\b(money back|reembolso|devolución)\b'
    ]

    SPECIFIC_RESULT_PATTERNS = [
        r'(\$|dólares|dolares|pesos)\s*\d+(?:,\d{3})*(?:\s*(?:al mes|por mes|al año|por año))?',
        r'(\d+(?:\.\d+)?)\s*(?:mil|millones|%)\s*(?:de\s+)?(?:dólares|dolares|usd|ventas|ingresos)\b',
        r'\b(gana|ganar|genera|generar)\s+(?:más|mas)?\s*(\d+(?:,\d{3})*)\b',
        r'\b(rentabilidad|del|del|del)\s*(\d+)\s*%\b'
    ]

    VAGUE_RESULT_PATTERNS = [
        r'\b(mucho|grandes?|muchas?)\s*(?:ganancias|ingresos|resultados|éxitos)\b',
        r'\b(éxito|exito|ganancia|resultados)\s*(?:garantizado|seguro|asegurado)\b',
        r'\b(miles|millones)\s*(?:de\s+)?(?:dólares|dolares)\b',
        r'\b(pasivo|pasivos|ingresos pasivos)\b'
    ]

    VERIFICATION_PATTERNS = [
        r'(?:estudio|investigación|informe|reporte|data|estadística)\s+(?:demuestra|indica|muestra|evidencia)',
        r'(?:Según|segun)\s+(?:datos|investigación|estudio)',
        r'(?:fuente|referencia)\s+(?:oficial|verificable)',
        r'https?://'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str, max_claims: int = 15) -> ClaimDetectionResult:
        self._detection_count += 1

        claims = []
        warnings = []

        for pattern in self.SPECIFIC_RESULT_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                claim_text = match.group(0)
                context = text[max(0, match.start()-30):min(len(text), match.end()+30)]

                verifiability = self._check_verifiability(text, match.start())

                claims.append(ClaimItem(
                    claim_text=claim_text[:100],
                    claim_type='specific_result',
                    verifiability=verifiability,
                    context=context.strip()
                ))

        for pattern in self.GUARANTEE_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                claim_text = match.group(0)
                context = text[max(0, match.start()-30):min(len(text), match.end()+30)]

                claims.append(ClaimItem(
                    claim_text=claim_text[:100],
                    claim_type='guarantee',
                    verifiability='low',
                    context=context.strip()
                ))
                warnings.append(f"Affirmation detected: {claim_text[:50]}")

        for pattern in self.VAGUE_RESULT_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                claim_text = match.group(0)
                context = text[max(0, match.start()-30):min(len(text), match.end()+30)]

                claims.append(ClaimItem(
                    claim_text=claim_text[:100],
                    claim_type='vague_claim',
                    verifiability='very_low',
                    context=context.strip()
                ))

        verified = sum(1 for c in claims if c.verifiability in ['high', 'verified'])
        unverified = len(claims) - verified

        if len(claims) > 5:
            warnings.append("Multiple claims detected - verify authenticity")

        summary = f"Se detectaron {len(claims)} afirmaciones. {unverified} sin verificar."

        return ClaimDetectionResult(
            claims=claims[:max_claims],
            total_claims=len(claims),
            verified_claims=verified,
            unverified_claims=unverified,
            warnings=warnings[:5],
            summary=summary,
            is_ai_generated=False
        )

    def _check_verifiability(self, text: str, position: int) -> str:
        context = text[max(0, position-100):position+100].lower()

        for pattern in self.VERIFICATION_PATTERNS:
            if re.search(pattern, context, re.IGNORECASE):
                return 'high'

        if 'https://' in context or 'http://' in context:
            return 'medium'

        return 'low'

    def detect_with_ai(self, text: str, max_claims: int = 15) -> ClaimDetectionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text, max_claims)

        prompt = f"""Eres un detector de claims y promesas. Analiza el siguiente texto e identifica
afirmaciones de resultados, promesas de dinero, garantías, etc.

Responde SOLO con JSON: {{"claims": [{{"claim_text": "...", "claim_type": "specific_result/guarantee/vague_claim", "verifiability": "high/medium/low"}}], "warnings": ["..."]}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                claims_data = data.get('claims', [])
                claims = []
                for c in claims_data[:max_claims]:
                    claims.append(ClaimItem(
                        claim_text=c.get('claim_text', '')[:100],
                        claim_type=c.get('claim_type', 'unknown'),
                        verifiability=c.get('verifiability', 'low'),
                        context=''
                    ))

                return ClaimDetectionResult(
                    claims=claims,
                    total_claims=len(claims),
                    verified_claims=0,
                    unverified_claims=len(claims),
                    warnings=data.get('warnings', [])[:5],
                    summary=f"Se detectaron {len(claims)} afirmaciones con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI claim detection failed, using fallback: {e}")

        return self.detect(text, max_claims)

    def get_statistics(self) -> Dict:
        return {
            "total_detections": self._detection_count,
            "model": "ClaimDetector v1.0"
        }


def create_claim_detector(ai_client=None) -> ClaimDetector:
    return ClaimDetector(ai_client=ai_client)


_global_detector: Optional[ClaimDetector] = None


def get_claim_detector() -> ClaimDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_claim_detector()
    return _global_detector