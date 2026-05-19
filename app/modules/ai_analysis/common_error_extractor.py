"""
Módulo 58: Common Error Extractor
=================================
Extrae errores comunes, advertencias y mistakes mencionados en el contenido.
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
class ErrorItem:
    error_text: str
    error_type: str
    severity: str
    context: str
    prevention_tip: Optional[str]


@dataclass
class ErrorExtractionResult:
    errors: List[ErrorItem]
    total_errors: int
    warnings: List[str]
    critical_count: int
    summary: str
    is_ai_generated: bool = False


class CommonErrorExtractor:
    ERROR_PATTERNS = {
        'critical': [
            r'\b(no\s+debes|nunca\s+debes|evita\s+siempre)\s+(\w+)',
            r'\b(error\s+(?:común|critico|fatal)|mistake\s+(?:común|critical))',
            r'\b(peor\s+(?:error|mistake|fallo))\b',
            r'\b(garantiza\s+(?:el\s+)?fallo|会导致|will fail)'
        ],
        'high': [
            r'\b(common\s+error|mistake\s+común|error\s+habitual)',
            r'\b(mayor\s+(?:parte|parte)\s+de\s+(?:la\s+)?gente\s+(?:se\s+equivoca|se\s+equivoca))',
            r'\b(la\s+mayoría\s+(?:se\s+equivoca|se\s+equivoca|comete\s+este\s+error))',
            r'\b(evitar|avoid|prevenga)\s+(?:estos?|estas?|este)\s+(?:errores?|mistakes|fallos)'
        ],
        'medium': [
            r'\b(cuidado\s+con|atención\s+a|precautión\s+con)',
            r'\b(problema\s+(?:común|habitual)|issue\s+(?:common|frequent))',
            r'\b(difícil|complicado)\s+de\s+evitar',
            r'\b(trampa|trap|pitfall)'
        ]
    }

    WARNING_KEYWORDS = [
        'advertencia', 'warning', 'alerta', 'precaución', 'cuidado',
        'atención', 'nota', 'importante', 'crucial', 'critical',
        'evitar', 'avoid', 'previene', 'no hacer', 'no debes'
    ]

    PREVENTION_TIPS = [
        'en su lugar', 'instead', 'mejor', 'better', 'alternativa',
        'alternatively', 'solución', 'solution', 'cómo', 'how to'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str, max_errors: int = 15) -> ErrorExtractionResult:
        self._extraction_count += 1

        errors = []
        warnings = []

        for severity, patterns in self.ERROR_PATTERNS.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    error_text = match.group(0)
                    context = text[max(0, match.start()-30):min(len(text), match.end()+30)]

                    prevention = self._extract_prevention_tip(text, match.start())

                    error_type = self._classify_error(error_text)

                    errors.append(ErrorItem(
                        error_text=error_text[:100],
                        error_type=error_type,
                        severity=severity,
                        context=context.strip(),
                        prevention_tip=prevention
                    ))

                    if severity == 'critical':
                        warnings.append(f"⚠️ Error crítico: {error_text[:50]}")

        for keyword in self.WARNING_KEYWORDS:
            if keyword in text.lower():
                pos = text.lower().find(keyword)
                context = text[max(0, pos-30):min(len(text), pos+50)]
                if not any(e.error_text[:30] in context for e in errors):
                    errors.append(ErrorItem(
                        error_text=keyword,
                        error_type='warning',
                        severity='medium',
                        context=context.strip(),
                        prevention_tip=None
                    ))

        critical = sum(1 for e in errors if e.severity == 'critical')

        summary = f"Se identificaron {len(errors)} errores/advertencias. {critical} son críticos."

        return ErrorExtractionResult(
            errors=errors[:max_errors],
            total_errors=len(errors),
            warnings=warnings[:5],
            critical_count=critical,
            summary=summary,
            is_ai_generated=False
        )

    def _extract_prevention_tip(self, text: str, position: int) -> Optional[str]:
        context = text[max(0, position):min(len(text), position+150)]
        for tip in self.PREVENTION_TIPS:
            if tip.lower() in context.lower():
                return context.strip()[:100]
        return None

    def _classify_error(self, error_text: str) -> str:
        text_lower = error_text.lower()
        if any(k in text_lower for k in ['precio', 'price', 'cost', 'dinero', 'money']):
            return 'pricing_error'
        if any(k in text_lower for k in ['keyword', 'seo', 'busqueda']):
            return 'seo_error'
        if any(k in text_lower for k in ['cover', 'portada', 'design']):
            return 'design_error'
        if any(k in text_lower for k in ['marketing', 'promocion']):
            return 'marketing_error'
        return 'general_error'

    def extract_with_ai(self, text: str, max_errors: int = 15) -> ErrorExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text, max_errors)

        prompt = f"""Eres un extractor de errores comunes. Analiza el siguiente texto e identifica
errores, advertencias y mistakes que el lector debería evitar.

Responde SOLO con JSON: {{"errors": [{{"error_text": "...", "error_type": "...", "severity": "critical/high/medium", "prevention_tip": "..."}}], "warnings": [...]}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                errors_data = data.get('errors', [])
                errors = []
                for e in errors_data[:max_errors]:
                    errors.append(ErrorItem(
                        error_text=e.get('error_text', '')[:100],
                        error_type=e.get('error_type', 'general'),
                        severity=e.get('severity', 'medium'),
                        context='',
                        prevention_tip=e.get('prevention_tip')
                    ))

                critical = sum(1 for e in errors if e.severity == 'critical')

                return ErrorExtractionResult(
                    errors=errors,
                    total_errors=len(errors),
                    warnings=data.get('warnings', [])[:5],
                    critical_count=critical,
                    summary=f"Se identificaron {len(errors)} errores con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI error extraction failed, using fallback: {e}")

        return self.extract(text, max_errors)

    def get_statistics(self) -> Dict:
        return {
            "total_extractions": self._extraction_count,
            "model": "CommonErrorExtractor v1.0"
        }


def create_common_error_extractor(ai_client=None) -> CommonErrorExtractor:
    return CommonErrorExtractor(ai_client=ai_client)


_global_extractor: Optional[CommonErrorExtractor] = None


def get_common_error_extractor() -> CommonErrorExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_common_error_extractor()
    return _global_extractor