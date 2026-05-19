"""
Módulo 97: Visual Element Detector
==================================
Detecta elementos visuales mencionados en el contenido.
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
class VisualElementResult:
    elements: List[str]
    total_count: int
    has_images: bool
    has_diagrams: bool
    summary: str
    is_ai_generated: bool = False


class VisualElementDetector:
    VISUAL_KEYWORDS = ['imagen', 'image', 'foto', 'photo', 'gráfico', 'graph', 'diagrama', 'diagram', 'captura', 'screenshot', 'video', 'vídeo', 'infografía', 'infographic', 'tabla', 'table', 'figura', 'figure', 'ilustración', 'illustration', 'icono', 'icon']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> VisualElementResult:
        self._detection_count += 1
        elements = []
        text_lower = text.lower()
        
        for keyword in self.VISUAL_KEYWORDS:
            if keyword in text_lower:
                elements.append(keyword)
        
        return VisualElementResult(
            elements=list(set(elements))[:5],
            total_count=len(set(elements)),
            has_images=any(k in text_lower for k in ['imagen', 'image', 'foto', 'photo']),
            has_diagrams=any(k in text_lower for k in ['gráfico', 'graph', 'diagrama', 'diagram']),
            summary=f"Se detectaron {len(set(elements))} elementos visuales: {', '.join(set(elements)) if elements else 'Ninguno'}",
            is_ai_generated=False
        )

    def detect_with_ai(self, text: str) -> VisualElementResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)
        prompt = "Detecta elementos visuales mencionados (imágenes, gráficos, tablas, videos). Responde SOLO con JSON: {\"elements\": [...], \"has_images\": true/false, \"has_diagrams\": true/false}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return VisualElementResult(data.get('elements',[]), len(data.get('elements',[])), data.get('has_images',False), data.get('has_diagrams',False), f"Detectados: {len(data.get('elements',[]))} elementos", True)
        except: pass
        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {"total_detections": self._detection_count, "model": "VisualElementDetector v1.0"}


def create_visual_element_detector(ai_client=None) -> VisualElementDetector:
    return VisualElementDetector(ai_client=ai_client)


def get_visual_element_detector():
    return create_visual_element_detector()