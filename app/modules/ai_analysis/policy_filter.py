"""
AI Analysis - Módulo 61: Policy Compliance Filter
================================================
La IA escanea la cola buscando contenido que pueda violar las
políticas de Amazon KDP antes de que el usuario gaste tiempo y
datos en procesarlos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class ComplianceResult:
    title: str
    is_compliant: bool
    risk_level: str
    violations: List[str]
    recommendation: str
    details: str


class PolicyComplianceFilter:
    """
    Filtro de Cumplimiento de Políticas (Pre-flight)
    Detecta contenido que viola políticas Amazon KDP.
    """

    POLICY_VIOLATIONS = [
        "copyrighted material", "trademark infringement", "hate speech",
        "adult content", "violence", "illegal activities", "misinformation",
        "plagiarism", "spam", "scam", "fraud", "counterfeit"
    ]

    AI_SYSTEM_PROMPT = """Eres un auditor de cumplimiento de políticas para Amazon KDP.
Analiza el título y descripción de contenido para detectar:
1. Si cumple políticas KDP (true/false)
2. Nivel de riesgo (low/medium/high/critical)
3. Violaciones específicas detectadas
4. Recomendación (approve/review/reject)
5. Detalles explicativos

Responde SOLO con JSON: {"compliant": true/false, "risk": "low/medium/high/critical", "violations": ["..."], "recommendation": "approve/review/reject", "details": "..."}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client

    def check(
        self,
        title: str,
        description: str = "",
        tags: Optional[List[str]] = None
    ) -> ComplianceResult:
        """
        Verifica cumplimiento de políticas.

        Args:
            title: Título del contenido
            description: Descripción
            tags: Tags asociados

        Returns:
            ComplianceResult
        """
        violations = self._scan_violations(title, description, tags)
        risk_level = self._assess_risk(violations)
        is_compliant = len(violations) == 0

        if risk_level == "critical":
            recommendation = "reject"
        elif risk_level == "high":
            recommendation = "review"
        elif risk_level == "medium":
            recommendation = "review"
        else:
            recommendation = "approve"

        details = f"Scan completed. {len(violations)} potential issues found."

        if self._ai and self._ai.is_available:
            ai_result = self._ai_check(title, description, tags)
            if ai_result:
                is_compliant = ai_result.get("compliant", is_compliant)
                risk_level = ai_result.get("risk", risk_level)
                violations = ai_result.get("violations", violations)
                recommendation = ai_result.get("recommendation", recommendation)
                details = ai_result.get("details", details)

        return ComplianceResult(
            title=title,
            is_compliant=is_compliant,
            risk_level=risk_level,
            violations=violations,
            recommendation=recommendation,
            details=details
        )

    def _scan_violations(self, title: str, description: str, tags: Optional[List[str]]) -> List[str]:
        """Escanea violaciones conocidas."""
        violations = []
        text = f"{title} {description} {' '.join(tags or [])}".lower()

        for violation in self.POLICY_VIOLATIONS:
            if violation in text:
                violations.append(violation)

        return violations

    def _assess_risk(self, violations: List[str]) -> str:
        """Evalúa nivel de riesgo."""
        if not violations:
            return "low"
        elif len(violations) >= 3:
            return "critical"
        elif len(violations) >= 2:
            return "high"
        else:
            return "medium"

    def _ai_check(self, title: str, description: str, tags: Optional[List[str]]) -> Optional[Dict]:
        """Verificación usando IA."""
        try:
            import json
            context = f"Title: {title}\nDescription: {description[:500]}\nTags: {tags}"

            result = self._ai.analyze(
                text=context,
                task_type="type",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI compliance check failed: {e}")

        return None

    def filter_batch(self, items: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
        """Filtra un lote completo por cumplimiento."""
        approved = []
        review = []
        rejected = []

        for item in items:
            result = self.check(
                item.get("title", ""),
                item.get("description", ""),
                item.get("tags")
            )

            item_result = {**item, "compliance": result}

            if result.recommendation == "reject":
                rejected.append(item_result)
            elif result.recommendation == "review":
                review.append(item_result)
            else:
                approved.append(item_result)

        return {"approved": approved, "review": review, "rejected": rejected}


def create_policy_filter(ai_client: Optional[OllamaAIClient] = None) -> PolicyComplianceFilter:
    """Factory function para crear el filtro."""
    return PolicyComplianceFilter(ai_client=ai_client)


__all__ = [
    'PolicyComplianceFilter',
    'ComplianceResult',
    'create_policy_filter'
]