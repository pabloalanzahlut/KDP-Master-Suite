"""
Módulo 55: Metrics Extractor
===========================
Extrae métricas, KPIs, porcentajes y benchmarks del contenido.
Usa Ollama cuando está disponible, con fallback local por regex.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class MetricItem:
    value: str
    metric_type: str
    context: str
    is_percentage: bool


@dataclass
class MetricsExtractionResult:
    metrics: List[MetricItem]
    total_metrics: int
    percentages: List[str]
    benchmarks: List[str]
    summary: str
    is_ai_generated: bool = False


class MetricsExtractor:
    PERCENTAGE_PATTERNS = [
        r'\b(\d+(?:\.\d+)?)\s*%',
        r'\b(\d+(?:\.\d+)?)\s*por\s*ciento\b',
        r'\b(\d+(?:\.\d+)?)\s*percent\b'
    ]

    NUMBER_PATTERNS = [
        r'\b(\d+(?:\.\d+)?(?:\s*[KkMmBb])?)\s*(?:usd|us\$|dólares|dolares|pesos|eur|€)\b',
        r'\b\$\s*(\d+(?:\.\d+)?(?:\s*[KkMmBb])?)\b',
        r'(\d+(?:\.\d+)?)\s*(?:veces|x|times)\b',
        r'(\d+(?:\.\d+)?)\s*(?:días|dias|days|semanas|semanas|meses|months|años|years)\b'
    ]

    METRIC_TYPES = {
        'conversion': ['conversión', 'conversion', 'tasa', 'rate', 'ctr', 'click'],
        'revenue': ['ingresos', 'revenue', 'ventas', 'sales', 'ganancia', 'profit', 'roi'],
        'engagement': ['engagement', 'engagement', 'vistas', 'views', 'visitas', 'visits'],
        'retention': ['retención', 'retention', 'churn', 'cancelación', 'cancel'],
        'performance': ['rendimiento', 'performance', 'eficiência', 'efficiency']
    }

    BENCHMARK_KEYWORDS = [
        'benchmark', 'estándar', 'estandar', 'promedio', 'average', 'típico', 'tipico',
        'normal', 'común', 'comun', 'usual', 'típicamente', 'tipicamente'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str, max_metrics: int = 20) -> MetricsExtractionResult:
        self._extraction_count += 1

        metrics = []
        percentages = []
        benchmarks = []

        for pattern in self.PERCENTAGE_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                value = match.group(0)
                context = text[max(0, match.start()-30):min(len(text), match.end()+30)]
                metrics.append(MetricItem(
                    value=value,
                    metric_type='percentage',
                    context=context.strip(),
                    is_percentage=True
                ))
                percentages.append(value)

        for pattern in self.NUMBER_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if not any(p in match.group(0).lower() for p in ['%', 'por', 'percent']):
                    value = match.group(0)
                    context = text[max(0, match.start()-30):min(len(text), match.end()+30)]
                    metric_type = self._classify_metric(context)
                    metrics.append(MetricItem(
                        value=value,
                        metric_type=metric_type,
                        context=context.strip(),
                        is_percentage=False
                    ))

        for kw in self.BENCHMARK_KEYWORDS:
            if kw in text.lower():
                benchmark_context = self._extract_benchmark_context(text, kw)
                if benchmark_context:
                    benchmarks.append(benchmark_context)

        total = len(metrics)
        summary = f"Se identificaron {total} métricas"
        if percentages:
            summary += f", {len(percentages)} son porcentajes"
        if benchmarks:
            summary += f" y {len(benchmarks)} son benchmarks"

        return MetricsExtractionResult(
            metrics=metrics[:max_metrics],
            total_metrics=total,
            percentages=percentages[:10],
            benchmarks=benchmarks[:5],
            summary=summary,
            is_ai_generated=False
        )

    def _classify_metric(self, context: str) -> str:
        context_lower = context.lower()
        for metric_type, keywords in self.METRIC_TYPES.items():
            if any(kw in context_lower for kw in keywords):
                return metric_type
        return 'general'

    def _extract_benchmark_context(self, text: str, keyword: str) -> Optional[str]:
        pos = text.lower().find(keyword)
        if pos != -1:
            start = max(0, pos - 40)
            end = min(len(text), pos + 60)
            return text[start:end].strip()
        return None

    def extract_with_ai(self, text: str, max_metrics: int = 20) -> MetricsExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text, max_metrics)

        prompt = f"""Eres un extractor de métricas y KPIs. Analiza el siguiente texto e identifica
todas las métricas mencionadas (porcentajes, números, benchmarks, KPIs).

Responde SOLO con JSON: {{"metrics": [{{"value": "...", "metric_type": "...", "context": "..."}}], "percentages": [...], "benchmarks": [...]}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                metrics_data = data.get('metrics', [])
                metrics = []
                for m in metrics_data[:max_metrics]:
                    is_pct = '%' in m.get('value', '')
                    metrics.append(MetricItem(
                        value=m.get('value', ''),
                        metric_type=m.get('metric_type', 'general'),
                        context=m.get('context', ''),
                        is_percentage=is_pct
                    ))

                return MetricsExtractionResult(
                    metrics=metrics,
                    total_metrics=len(metrics),
                    percentages=data.get('percentages', [])[:10],
                    benchmarks=data.get('benchmarks', [])[:5],
                    summary=f"Se identificaron {len(metrics)} métricas con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI metrics extraction failed, using fallback: {e}")

        return self.extract(text, max_metrics)

    def get_statistics(self) -> Dict:
        return {
            "total_extractions": self._extraction_count,
            "model": "MetricsExtractor v1.0"
        }


def create_metrics_extractor(ai_client=None) -> MetricsExtractor:
    return MetricsExtractor(ai_client=ai_client)


_global_extractor: Optional[MetricsExtractor] = None


def get_metrics_extractor() -> MetricsExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_metrics_extractor()
    return _global_extractor