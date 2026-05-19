"""
Módulo 66: Methodology Detector
================================
Identifica frameworks, metodologías y sistemas de enseñanza mencionados en el contenido.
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
class MethodologyItem:
    name: str
    category: str
    description: str
    steps: List[str]


@dataclass
class MethodologyDetectionResult:
    methodologies: List[MethodologyItem]
    total_count: int
    frameworks: int
    frameworks_list: List[str]
    summary: str
    is_ai_generated: bool = False


class MethodologyDetector:
    FRAMEWORKS = {
        'marketing': ['AIDA', 'AARRR', 'SWOT', '4P', '7P', 'STP', 'POEM', 'Funnel', 'Lean Canvas', 'Business Model Canvas'],
        'seo': ['SEO', 'Keywords', 'Backlinks', 'Content Strategy', 'On-Page', 'Off-Page', 'Technical SEO'],
        'sales': ['Sales Funnel', 'Pipeline', 'CRM', 'BANT', 'MEDDIC', 'SPIN', 'Challenger Sale'],
        'productivity': ['GTD', 'Pomodoro', 'Eisenhower', 'Kanban', 'Scrum', 'Agile', 'OKR', 'MoSCoW'],
        'learning': ['Aprendizaje', 'Bloom', 'Kolb', ' experiencial', 'pedagogía', 'didáctica'],
        'kdp': ['KDP', 'Kindle', 'Publishing', 'Self-Publishing', 'Indie']
    }

    METHODOLOGY_PATTERNS = [
        r'(?:framework|metodología|metodologia|sistema|método|metodo)\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)',
        r'(?:modelo|model)\s+de\s+([A-Z][a-zA-Z]+)',
        r'(?:estructura|structure)\s+([A-Z][a-zA-Z]+)',
        r'(?:enfoque|approach)\s+([A-Z][a-zA-Z]+)',
        r'(?:paso\s+a\s+paso|step\s+by\s+step)\s*[:\-]?\s*([^\.]+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> MethodologyDetectionResult:
        self._detection_count += 1

        methodologies = []
        frameworks_list = []
        text_lower = text.lower()

        for category, frameworks in self.FRAMEWORKS.items():
            for fw in frameworks:
                if fw.lower() in text_lower or fw in text:
                    frameworks_list.append(fw)
                    description = self._get_framework_description(fw)
                    methods = self._extract_steps(text, fw)
                    methodologies.append(MethodologyItem(
                        name=fw,
                        category=category,
                        description=description,
                        steps=methods[:5]
                    ))

        for pattern in self.METHODOLOGY_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                name = match.group(1).strip()
                if name and len(name) > 2 and name not in [m.name for m in methodologies]:
                    methodologies.append(MethodologyItem(
                        name=name,
                        category='general',
                        description=f"Metodología detectada: {name}",
                        steps=[]
                    ))
                    frameworks_list.append(name)

        summary = f"Se detectaron {len(methodologies)} metodologías. {len(set(frameworks_list))} frameworks únicos."

        return MethodologyDetectionResult(
            methodologies=methodologies[:10],
            total_count=len(methodologies),
            frameworks=len(set(frameworks_list)),
            frameworks_list=list(set(frameworks_list))[:10],
            summary=summary,
            is_ai_generated=False
        )

    def _get_framework_description(self, framework: str) -> str:
        descriptions = {
            'AIDA': 'Modelo de Atención, Interés, Deseo, Acción',
            'AARRR': 'Acquisition, Activation, Retention, Referral, Revenue',
            'SWOT': 'Strengths, Weaknesses, Opportunities, Threats',
            'GTD': 'Getting Things Done - productividad personal',
            'Pomodoro': 'Técnica de gestión de tiempo por intervalos',
            'Eisenhower': 'Matriz de priorización urgent/important',
            'KDP': 'Kindle Direct Publishing - plataforma Amazon',
            'SEO': 'Search Engine Optimization - optimización motores búsqueda'
        }
        return descriptions.get(framework, f'Framework: {framework}')

    def _extract_steps(self, text: str, framework: str) -> List[str]:
        steps = []
        pattern = rf'(?:pasos?|steps?|phases?|etapas?)\s*[:\-]?\s*([^\.]+)'
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            steps.append(match.group(0)[:80])
        return steps

    def detect_with_ai(self, text: str) -> MethodologyDetectionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)

        prompt = """Eres un detector de metodologías y frameworks. Identifica sistemas, métodos y estructuras
mencionadas en el contenido.

Responde SOLO con JSON: {"methodologies": [{"name": "...", "category": "...", "description": "..."}], "frameworks": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                
                methods = data.get('methodologies', [])
                method_items = []
                for m in methods[:10]:
                    method_items.append(MethodologyItem(
                        name=m.get('name', ''),
                        category=m.get('category', 'general'),
                        description=m.get('description', ''),
                        steps=m.get('steps', [])
                    ))
                
                return MethodologyDetectionResult(
                    methodologies=method_items,
                    total_count=len(method_items),
                    frameworks=data.get('frameworks', []).__len__() if isinstance(data.get('frameworks'), list) else 0,
                    frameworks_list=data.get('frameworks', [])[:10],
                    summary=f"Se detectaron {len(method_items)} metodologías con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI methodology detection failed: {e}")

        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {
            "total_detections": self._detection_count,
            "model": "MethodologyDetector v1.0"
        }


def create_methodology_detector(ai_client=None) -> MethodologyDetector:
    return MethodologyDetector(ai_client=ai_client)


_global_detector: Optional[MethodologyDetector] = None


def get_methodology_detector() -> MethodologyDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_methodology_detector()
    return _global_detector