"""
Módulo 91: Workflow Impact Analyzer
==================================
Evalúa el impacto del contenido en procesos/workflows existentes.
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
class WorkflowImpactResult:
    impact_score: float
    impact_level: str
    affected_processes: List[str]
    integration_required: bool
    summary: str
    is_ai_generated: bool = False


class WorkflowImpactAnalyzer:
    WORKFLOW_KEYWORDS = ['proceso', 'process', 'workflow', 'flujo', 'system', 'sistema', 'procedimiento', 'pipeline', 'automatización', 'automation', 'integración', 'integration']
    IMPACT_KEYWORDS = ['cambiar', 'change', 'modificar', 'modify', 'actualizar', 'update', 'implementar', 'implement', 'añadir', 'add']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> WorkflowImpactResult:
        self._analysis_count += 1
        text_lower = text.lower()
        
        workflow_count = sum(1 for kw in self.WORKFLOW_KEYWORDS if kw in text_lower)
        impact_count = sum(1 for kw in self.IMPACT_KEYWORDS if kw in text_lower)
        
        impact_score = min((workflow_count * 0.3 + impact_count * 0.4), 1.0)
        
        if impact_score >= 0.7:
            level = 'alto'
        elif impact_score >= 0.4:
            level = 'medio'
        else:
            level = 'bajo'
        
        processes = [kw for kw in self.WORKFLOW_KEYWORDS if kw in text_lower][:3]
        
        return WorkflowImpactResult(
            impact_score=impact_score,
            impact_level=level,
            affected_processes=processes,
            integration_required=impact_score >= 0.5,
            summary=f"Impacto: {level} ({int(impact_score*100)}%). Procesos afectados: {', '.join(processes) if processes else 'Ninguno'}",
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> WorkflowImpactResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)
        prompt = "Evalúa el impacto del contenido en procesos/workflows existentes. Responde SOLO con JSON: {\"impact_score\": 0.0-1.0, \"impact_level\": \"alto/medio/bajo\", \"affected_processes\": [...], \"integration_required\": true/false}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return WorkflowImpactResult(data.get('impact_score',0.5), data.get('impact_level','medio'), data.get('affected_processes',[]), data.get('integration_required',False), f"Impacto: {data.get('impact_level','medio')}", True)
        except: pass
        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {"total_analyses": self._analysis_count, "model": "WorkflowImpactAnalyzer v1.0"}


def create_workflow_impact_analyzer(ai_client=None) -> WorkflowImpactAnalyzer:
    return WorkflowImpactAnalyzer(ai_client=ai_client)


def get_workflow_impact_analyzer():
    return create_workflow_impact_analyzer()