"""
KDP MASTER - Queue Conditional (Módulo 7)
=========================================
Selección condicional avanzada.
Soporta condiciones complejas: "todos < 10min + >50k vistas".

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
from typing import List, Dict, Any, Callable, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ConditionOperator(Enum):
    EQUALS = "=="
    NOT_EQUALS = "!="
    GREATER_THAN = ">"
    LESS_THAN = "<"
    GREATER_EQUAL = ">="
    LESS_EQUAL = "<="
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"


class LogicalOperator(Enum):
    AND = "and"
    OR = "or"


@dataclass
class Condition:
    field: str
    operator: ConditionOperator
    value: Any


@dataclass
class ConditionalRule:
    name: str
    conditions: List[Condition]
    logical: LogicalOperator


class QueueConditional:
    """
    Módulo 7: Selección condicional avanzada.
    Permite crear reglas de selección complejas.
    """

    def __init__(self):
        self._saved_rules: Dict[str, ConditionalRule] = {}

    def create_rule(
        self,
        name: str,
        conditions: List[Condition],
        logical: LogicalOperator = LogicalOperator.AND
    ) -> ConditionalRule:
        rule = ConditionalRule(
            name=name,
            conditions=conditions,
            logical=logical
        )
        self._saved_rules[name] = rule
        logger.info(f"Rule created: {name}")
        return rule

    def apply_rule(
        self,
        items: List[Dict[str, Any]],
        rule: ConditionalRule
    ) -> List[Dict[str, Any]]:
        results = []

        for item in items:
            if self._evaluate_item(item, rule):
                results.append(item)

        logger.info(f"Rule '{rule.name}' applied: {len(results)}/{len(items)} items")
        return results

    def _evaluate_item(self, item: Dict[str, Any], rule: ConditionalRule) -> bool:
        results = []

        for condition in rule.conditions:
            result = self._evaluate_condition(item, condition)
            results.append(result)

        if rule.logical == LogicalOperator.AND:
            return all(results)
        else:
            return any(results)

    def _evaluate_condition(
        self,
        item: Dict[str, Any],
        condition: Condition
    ) -> bool:
        field_value = item.get(condition.field)

        if field_value is None:
            return False

        op = condition.operator
        comp_value = condition.value

        if op == ConditionOperator.EQUALS:
            return field_value == comp_value
        elif op == ConditionOperator.NOT_EQUALS:
            return field_value != comp_value
        elif op == ConditionOperator.GREATER_THAN:
            try:
                return float(field_value) > float(comp_value)
            except:
                return False
        elif op == ConditionOperator.LESS_THAN:
            try:
                return float(field_value) < float(comp_value)
            except:
                return False
        elif op == ConditionOperator.GREATER_EQUAL:
            try:
                return float(field_value) >= float(comp_value)
            except:
                return False
        elif op == ConditionOperator.LESS_EQUAL:
            try:
                return float(field_value) <= float(comp_value)
            except:
                return False
        elif op == ConditionOperator.CONTAINS:
            return str(comp_value).lower() in str(field_value).lower()
        elif op == ConditionOperator.NOT_CONTAINS:
            return str(comp_value).lower() not in str(field_value).lower()
        elif op == ConditionOperator.STARTS_WITH:
            return str(field_value).lower().startswith(str(comp_value).lower())
        elif op == ConditionOperator.ENDS_WITH:
            return str(field_value).lower().endswith(str(comp_value).lower())

        return False

    def quick_select(
        self,
        items: List[Dict[str, Any]],
        field: str,
        operator: ConditionOperator,
        value: Any
    ) -> List[Dict[str, Any]]:
        condition = Condition(field=field, operator=operator, value=value)
        rule = ConditionalRule(
            name="quick_select",
            conditions=[condition],
            logical=LogicalOperator.AND
        )
        return self.apply_rule(items, rule)

    def select_short_videos(
        self,
        items: List[Dict[str, Any]],
        max_duration_seconds: int = 600
    ) -> List[Dict[str, Any]]:
        return self.quick_select(
            items, "duration", ConditionOperator.LESS_EQUAL, max_duration_seconds
        )

    def select_by_views(
        self,
        items: List[Dict[str, Any]],
        min_views: int
    ) -> List[Dict[str, Any]]:
        return self.quick_select(
            items, "views", ConditionOperator.GREATER_THAN, min_views
        )

    def select_by_channel(
        self,
        items: List[Dict[str, Any]],
        channel: str
    ) -> List[Dict[str, Any]]:
        return self.quick_select(
            items, "channel", ConditionOperator.CONTAINS, channel
        )

    def select_by_state(
        self,
        items: List[Dict[str, Any]],
        states: List[str]
    ) -> List[Dict[str, Any]]:
        results = []
        for item in items:
            if item.get("state") in states:
                results.append(item)
        return results

    def select_complex(
        self,
        items: List[Dict[str, Any]],
        max_duration: int,
        min_views: int,
        channel: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        conditions = [
            Condition("duration", ConditionOperator.LESS_EQUAL, max_duration),
            Condition("views", ConditionOperator.GREATER_THAN, min_views)
        ]

        if channel:
            conditions.append(
                Condition("channel", ConditionOperator.CONTAINS, channel)
            )

        rule = ConditionalRule(
            name="complex_select",
            conditions=conditions,
            logical=LogicalOperator.AND
        )

        return self.apply_rule(items, rule)

    def get_saved_rules(self) -> Dict[str, ConditionalRule]:
        return self._saved_rules.copy()

    def delete_rule(self, name: str) -> bool:
        if name in self._saved_rules:
            del self._saved_rules[name]
            logger.info(f"Rule deleted: {name}")
            return True
        return False


def create_queue_conditional() -> QueueConditional:
    """Factory function."""
    return QueueConditional()