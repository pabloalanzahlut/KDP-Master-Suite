"""
Módulo 100: Authority Marker Detector
======================================
Detecta marcadores de autoridad (credenciales, experiencia).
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
class AuthorityMarkerResult:
    authority_score: float
    markers: List[str]
    credentials_found: List[str]
    summary: str
    is_ai_generated: bool = False


class AuthorityMarkerDetector:
    AUTHORITY_MARKERS = {
        'experience': ['años', 'years', 'experiencia', 'experience', 'décadas', 'decades', 'tradición', 'tradition'],
        'credentials': ['doctor', 'phd', 'master', 'licenciado', 'certificado', 'certified', 'especialista', 'specialist', 'experto', 'expert'],
        'results': ['resultados', 'results', 'éxito', 'success', 'clientes', 'clients', 'usuarios', 'users', 'millones', 'millions'],
        'recognition': ['reconocimiento', 'recognition', 'premio', 'award', 'premiado', 'awarded', 'top', 'best', 'recomendado', 'recommended']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> AuthorityMarkerResult:
        self._detection_count += 1
        text_lower = text.lower()
        
        markers = []
        credentials = []
        
        for category, keywords in self.AUTHORITY_MARKERS.items():
            for kw in keywords:
                if kw in text_lower:
                    markers.append(kw)
                    if category == 'credentials':
                        credentials.append(kw)
        
        authority_score = min(0.2 + len(set(markers)) * 0.15, 1.0)
        
        return AuthorityMarkerResult(
            authority_score=authority_score,
            markers=list(set(markers))[:5],
            credentials_found=credentials[:3],
            summary=f"Authority: {int(authority_score*100)}%. Marcadores: {len(set(markers))}, Credenciales: {len(credentials)}",
            is_ai_generated=False
        )

    def detect_with_ai(self, text: str) -> AuthorityMarkerResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)
        prompt = "Detecta marcadores de autoridad (credenciales, experiencia, resultados, reconocimiento). Responde SOLO con JSON: {\"authority_score\": 0.0-1.0, \"markers\": [...], \"credentials_found\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return AuthorityMarkerResult(data.get('authority_score',0.5), data.get('markers',[]), data.get('credentials_found',[]), f"Authority: {int(data.get('authority_score',0.5)*100)}%", True)
        except: pass
        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {"total_detections": self._detection_count, "model": "AuthorityMarkerDetector v1.0"}


def create_authority_marker_detector(ai_client=None) -> AuthorityMarkerDetector:
    return AuthorityMarkerDetector(ai_client=ai_client)


def get_authority_marker_detector():
    return create_authority_marker_detector()