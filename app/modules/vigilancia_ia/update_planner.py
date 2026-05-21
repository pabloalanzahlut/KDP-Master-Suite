"""
KDP_MASTER - Vigilancia IA: Update Planner
=========================================
Programa actualizaciones silenciosas.
Usa Ollama para análisis de compatibilidad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class UpdatePriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Update:
    name: str
    version: str
    priority: UpdatePriority
    description: str
    estimated_downtime_minutes: int
    rollback_possible: bool


@dataclass
class UpdateWindow:
    start: datetime
    end: datetime
    priority: str


@dataclass
class UpdatePlan:
    updates: List[Update]
    scheduled_time: Optional[datetime]
    total_downtime_minutes: int


@dataclass
class UpdatePlannerConfig:
    max_downtime_minutes: int = 15
    prefer_hours: List[int] = None
    require_rollback: bool = True


class UpdatePlanner:
    """
    Programa actualizaciones de forma inteligente.
    """

    def __init__(self, config: Optional[UpdatePlannerConfig] = None):
        self.config = config or UpdatePlannerConfig()
        if self.config.prefer_hours is None:
            self.config.prefer_hours = [2, 3, 4]

    def create_plan(
        self,
        pending_updates: List[Update],
        traffic_level: float = 0.2
    ) -> UpdatePlan:
        """Crea plan de actualizaciones."""
        filtered = [
            u for u in pending_updates
            if u.estimated_downtime_minutes <= self.config.max_downtime_minutes
        ]

        sorted_updates = sorted(
            filtered,
            key=lambda x: (x.priority.value, -x.estimated_downtime_minutes),
            reverse=True
        )

        total_downtime = sum(u.estimated_downtime_minutes for u in sorted_updates)

        scheduled = self._find_best_window(traffic_level)

        return UpdatePlan(
            updates=sorted_updates,
            scheduled_time=scheduled,
            total_downtime_minutes=total_downtime
        )

    def _find_best_window(self, traffic_level: float) -> datetime:
        """Encuentra mejor ventana para actualizar."""
        now = datetime.now()

        for hour in self.config.prefer_hours:
            candidate = now.replace(hour=hour, minute=0, second=0, microsecond=0)
            if candidate > now + timedelta(hours=2):
                return candidate

        return now + timedelta(days=1)

    def is_safe_to_update(self, metrics: Dict[str, Any]) -> bool:
        """Determina si es seguro actualizar."""
        if metrics.get('active_downloads', 0) > 5:
            return False
        if metrics.get('error_rate', 0) > 0.1:
            return False
        if metrics.get('memory_percent', 0) > 85:
            return False
        return True