"""
Módulo 80: Dependency Detector
==============================
Identifica dependencias de terceros (APIs, herramientas, servicios) mencionadas.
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
class DependencyItem:
    name: str
    dependency_type: str
    is_required: bool
    context: str


@dataclass
class DependencyDetectionResult:
    dependencies: List[DependencyItem]
    total_count: int
    required_count: int
    optional_count: int
    summary: str
    is_ai_generated: bool = False


class DependencyDetector:
    DEPENDENCY_KEYWORDS = ['api', 'tool', 'service', 'software', 'app', 'platform', 'plugin', 'extensión', 'extension', 'software', 'herramienta', 'plataforma', 'servicio']
    REQUIRED_PATTERNS = [r'(?:necesario|required|imprescindible)', r'(?:requiere|needs|necesita)', r'(?:sin\s+ello|without\s+it)\s+no']
    OPTIONAL_PATTERNS = [r'(?:opcional|optional|optional)', r'(?:recomendado|recommended)', r'(?:puede|puede\s+usar|can\s+use)']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> DependencyDetectionResult:
        self._detection_count += 1
        dependencies = []
        
        for kw in self.DEPENDENCY_KEYWORDS:
            if kw.lower() in text.lower():
                is_required = bool(re.search('|'.join(self.REQUIRED_PATTERNS), text.lower(), re.IGNORECASE))
                is_optional = bool(re.search('|'.join(self.OPTIONAL_PATTERNS), text.lower(), re.IGNORECASE))
                
                dependencies.append(DependencyItem(
                    name=kw,
                    dependency_type='service',
                    is_required=is_required and not is_optional,
                    context=text[:100]
                ))
        
        required = sum(1 for d in dependencies if d.is_required)
        
        return DependencyDetectionResult(
            dependencies=dependencies[:10],
            total_count=len(dependencies),
            required_count=required,
            optional_count=len(dependencies) - required,
            summary=f"Se identificaron {len(dependencies)} dependencias. {required} requeridas, {len(dependencies)-required} opcionales",
            is_ai_generated=False
        )

    def detect_with_ai(self, text: str) -> DependencyDetectionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)
        prompt = """Identifica dependencias de terceros (APIs, herramientas, servicios).
Responde SOLO con JSON: {"dependencies": [{"name": "...", "is_required": true/false}], "required_count": N}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                deps = [DependencyItem(d.get('name',''), 'service', d.get('is_required',False), '') for d in data.get('dependencies',[])]
                return DependencyDetectionResult(deps, len(deps), data.get('required_count',0), len(deps)-data.get('required_count',0), f"Se detectaron {len(deps)} dependencias", True)
        except: pass
        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {"total_detections": self._detection_count, "model": "DependencyDetector v1.0"}


def create_dependency_detector(ai_client=None) -> DependencyDetector:
    return DependencyDetector(ai_client=ai_client)


def get_dependency_detector():
    return create_dependency_detector()