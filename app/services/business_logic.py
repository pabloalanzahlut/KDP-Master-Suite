"""
Business Logic - Motor de Lógica de Negocio Central
====================================================
Proporciona reglas de negocio, validaciones y orquestación
transversal entre todos los servicios del sistema.

Integración ADD_ONLY: Capa puente entre DataEngine, SemanticEngine,
DataPersistence, WorkflowOrchestrator y la UI.

Autor: KDP_MASTER AI Team
Version: 1.0.0
"""

import json
import logging
import time
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from app.services.base_service import ServiceFactory

logger = logging.getLogger(__name__)


@dataclass
class BusinessRule:
    """Define una regla de negocio."""
    name: str
    condition: Callable[[Dict], bool]
    action: Callable[[Dict], Any]
    priority: int = 1
    description: str = ""


class BusinessLogic:
    """
    Motor central de lógica de negocio.
    Coordina los 4 servicios base orquestando flujos completos.
    """

    def __init__(self):
        self._rules: List[BusinessRule] = []
        self._data_engine = None
        self._semantic_engine = None
        self._data_persistence = None
        self._workflow = None
        self._stats = {"rules_evaluated": 0, "rules_fired": 0, "errors": 0}

    def register_services(self, data_engine=None, semantic_engine=None,
                          data_persistence=None, workflow=None):
        self._data_engine = data_engine
        self._semantic_engine = semantic_engine
        self._data_persistence = data_persistence
        self._workflow = workflow

    def add_rule(self, rule: BusinessRule):
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority, reverse=True)

    def evaluate(self, context: Dict[str, Any]) -> List[Any]:
        fired = []
        for rule in self._rules:
            self._stats["rules_evaluated"] += 1
            try:
                if rule.condition(context):
                    result = rule.action(context)
                    fired.append({"rule": rule.name, "result": result})
                    self._stats["rules_fired"] += 1
            except Exception as e:
                self._stats["errors"] += 1
                logger.warning(f"BusinessLogic rule '{rule.name}' error: {e}")
        return fired

    def process_transcript(self, text: str, source_format: str = "auto") -> Dict[str, Any]:
        """Flujo completo: validación determinista + análisis semántico + persistencia."""
        start = time.time()
        results = {"success": True, "steps": [], "errors": []}
        try:
            if self._data_engine:
                step_start = time.time()
                engine_results = self._data_engine.process_text(text, source_format)
                results["steps"].append({"name": "data_engine", "status": "ok",
                                          "elapsed_ms": round((time.time() - step_start) * 1000, 2)})
                results["data"] = engine_results
            if self._semantic_engine and self._semantic_engine.is_available():
                step_start = time.time()
                semantic_results = self._semantic_engine.analyze(text)
                results["steps"].append({"name": "semantic_engine", "status": "ok",
                                          "elapsed_ms": round((time.time() - step_start) * 1000, 2)})
                results["semantic"] = semantic_results
            context = {"text": text, "format": source_format, "results": results}
            rules_fired = self.evaluate(context)
            if rules_fired:
                results["rules_fired"] = rules_fired
            results["total_time_ms"] = round((time.time() - start) * 1000, 2)
        except Exception as e:
            results["success"] = False
            results["errors"].append(str(e))
            logger.error(f"BusinessLogic.process_transcript error: {e}")
        return results

    def process_file(self, filepath: str) -> Dict[str, Any]:
        path = Path(filepath)
        if not path.exists():
            return {"success": False, "error": f"File not found: {filepath}"}
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        suffix = path.suffix.lower().lstrip(".")
        fmt = {"vtt": "vtt", "srt": "srt", "txt": "txt"}.get(suffix, "txt")
        results = self.process_transcript(content, fmt)
        results["source_file"] = filepath
        if self._data_persistence:
            self._data_persistence.save_with_integrity(filepath, content)
        return results

    def add_default_rules(self):
        """Registra reglas de negocio por defecto."""

        def rule_high_density(ctx):
            data = ctx.get("results", {}).get("data", {})
            readability = data.get("steps", {}).get("readability", {})
            density = readability.get("density", 0)
            return density > 50

        def action_flag_high_density(ctx):
            return {"action": "flag_high_quality", "priority": "high"}

        def rule_has_pii(ctx):
            data = ctx.get("results", {}).get("data", {})
            pii = data.get("steps", {}).get("pii_detected", {})
            return bool(pii)

        def action_flag_pii(ctx):
            return {"action": "flag_pii_redact", "priority": "critical"}

        def rule_contains_compliance(ctx):
            data = ctx.get("results", {}).get("data", {})
            compliance = data.get("steps", {}).get("compliance", {})
            return bool(compliance)

        def action_flag_compliance(ctx):
            return {"action": "flag_compliance_review", "priority": "high"}

        self.add_rule(BusinessRule("high_density", rule_high_density, action_flag_high_density, priority=3,
                                    description="Flag contenido de alta densidad informativa"))
        self.add_rule(BusinessRule("pii_detected", rule_has_pii, action_flag_pii, priority=5,
                                    description="Detecta y alerta sobre PII en texto"))
        self.add_rule(BusinessRule("compliance_terms", rule_contains_compliance, action_flag_compliance, priority=4,
                                    description="Detecta términos de compliance"))

    def get_stats(self) -> Dict[str, Any]:
        return {**self._stats, "rules_count": len(self._rules)}


def create_business_logic() -> BusinessLogic:
    bl = BusinessLogic()
    bl.add_default_rules()
    if ServiceFactory is not None:
        ServiceFactory.register("BusinessLogic", BusinessLogic)
    return bl
