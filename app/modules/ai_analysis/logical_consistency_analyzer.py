"""
Módulo 70: Logical Consistency Analyzer
=======================================
Verifica si los argumentos y la estructura lógica del contenido son coherentes.
Usa Ollama cuando está disponible, con fallback local por análisis de conectores.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ConsistencyIssue:
    issue_type: str
    description: str
    position: int
    severity: str


@dataclass
class LogicalConsistencyResult:
    is_consistent: bool
    consistency_score: float
    issues: List[ConsistencyIssue]
    contradictions: List[str]
    summary: str
    is_ai_generated: bool = False


class LogicalConsistencyAnalyzer:
    CONTRADICTION_PATTERNS = [
        r'(?:pero|however|sin embargo|no\s+obstante)\s+(?:por\s+el\s+contrario|al\s+contrario|opposite)',
        r'(?:antes|previously|antes\s+mencioné)\s+([^\.]+?)(?:pero|sin\s+embargo)\s+([^\.]+)',
        r'(?:segun|according)\s+([^\.]+?)(?:pero|however)\s+([^\.]+)',
        r'(?:esto|this)\s+(?:contradice|contradicts|va\s+en\s+contra)',
        r'(?:por\s+un\s+lado|on\s+one\s+hand)\s+([^\.]+)(?:por\s+otro|on\s+the\s+other)\s+([^\.]+)'
    ]

    LOGIC_CONNECTORS = {
        'cause': ['porque', 'since', 'therefore', 'así que', 'therefore', 'consequently', 'por lo tanto'],
        'contrast': ['pero', 'however', 'although', 'while', 'sin embargo', 'no obstante'],
        'condition': ['si', 'if', 'cuando', 'when', 'siempre\s+que', 'provided\s+that'],
        'conclusion': ['entonces', 'then', 'por\s+lo\s+tanto', 'therefore', 'en\s+conclusión']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> LogicalConsistencyResult:
        self._analysis_count += 1

        issues = []
        contradictions = []
        text_lower = text.lower()

        for pattern in self.CONTRADICTION_PATTERNS:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                contradictions.append(match.group(0)[:80])
                issues.append(ConsistencyIssue(
                    issue_type='contradiction',
                    description=match.group(0)[:80],
                    position=match.start(),
                    severity='high' if 'sin embargo' in match.group(0) else 'medium'
                ))

        connector_count = 0
        for connector_type, keywords in self.LOGIC_CONNECTORS.items():
            connector_count += sum(1 for kw in keywords if kw in text_lower)

        base_score = min(connector_count / 10, 0.8)
        if contradictions:
            base_score -= len(contradictions) * 0.15

        consistency_score = max(min(base_score, 1.0), 0.0)
        is_consistent = consistency_score >= 0.6

        summary = f"Consistencia: {consistency_score:.1%}. {len(issues)} issues, {len(contradictions)} contradicciones."

        return LogicalConsistencyResult(
            is_consistent=is_consistent,
            consistency_score=consistency_score,
            issues=issues[:10],
            contradictions=contradictions[:5],
            summary=summary,
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> LogicalConsistencyResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)

        prompt = """Eres un analizador de consistencia lógica. Evalúa si los argumentos del siguiente
contenido son coherentes y no se contradicen.

Responde SOLO con JSON: {"is_consistent": true/false, "consistency_score": 0.0-1.0, "issues": [{"issue_type": "...", "description": "..."}], "contradictions": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                issue_items = []
                for i in data.get('issues', []):
                    issue_items.append(ConsistencyIssue(
                        issue_type=i.get('issue_type', 'unknown'),
                        description=i.get('description', ''),
                        position=0,
                        severity=i.get('severity', 'medium')
                    ))

                return LogicalConsistencyResult(
                    is_consistent=data.get('is_consistent', True),
                    consistency_score=data.get('consistency_score', 0.7),
                    issues=issue_items[:10],
                    contradictions=data.get('contradictions', [])[:5],
                    summary=f"Análisis de IA: consistencia {data.get('consistency_score', 0.7):.1%}",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI consistency analysis failed: {e}")

        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {
            "total_analyses": self._analysis_count,
            "model": "LogicalConsistencyAnalyzer v1.0"
        }


def create_logical_consistency_analyzer(ai_client=None) -> LogicalConsistencyAnalyzer:
    return LogicalConsistencyAnalyzer(ai_client=ai_client)


_global_analyzer: Optional[LogicalConsistencyAnalyzer] = None


def get_logical_consistency_analyzer() -> LogicalConsistencyAnalyzer:
    global _global_analyzer
    if _global_analyzer is None:
        _global_analyzer = create_logical_consistency_analyzer()
    return _global_analyzer