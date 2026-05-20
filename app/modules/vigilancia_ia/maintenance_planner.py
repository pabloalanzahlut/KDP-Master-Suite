"""
KDP_MASTER - Vigilancia IA: Maintenance Planner
===============================================
Programa reinicios preventivos y mantenimiento.
Usa Ollama local para predicción.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import schedule
import time

logger = logging.getLogger(__name__)


class MaintenanceType(Enum):
    RESTART = "restart"
    CLEANUP = "cleanup"
    UPDATE = "update"
    BACKUP = "backup"
    INSPECTION = "inspection"


class MaintenancePriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class MaintenanceTask:
    id: str
    task_type: MaintenanceType
    name: str
    description: str
    estimated_duration_minutes: int
    priority: MaintenancePriority
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)


@dataclass
class MaintenanceSchedule:
    tasks: List[MaintenanceTask]
    next_maintenance: Optional[datetime]
    total_downtime_minutes: int


class MaintenancePlanner:
    """
    Programa mantenimientos preventivos basados en uso y patrones.
    """

    def __init__(self, config: Optional['MaintenancePlannerConfig'] = None):
        self.config = config or MaintenancePlannerConfig()
        self._uptime_hours = 0
        self._last_restart = datetime.now()
        self._maintenance_history: List[Dict] = []

    def calculate_next_maintenance(self, uptime_hours: int, failure_rate: float) -> datetime:
        """Calcula próximo mantenimiento basado en horas de uso."""
        base_interval = self.config.restart_interval_hours

        if failure_rate > 0.1:
            base_interval = max(24, base_interval * 0.5)
        elif failure_rate > 0.05:
            base_interval = base_interval * 0.75

        hours_until_maintenance = max(24, base_interval - uptime_hours)
        return datetime.now() + timedelta(hours=hours_until_maintenance)

    def create_schedule(
        self,
        uptime_hours: int,
        failure_rate: float,
        pending_tasks: List[str]
    ) -> MaintenanceSchedule:
        """Crea schedule de mantenimiento."""
        tasks = []
        next_main = self.calculate_next_maintenance(uptime_hours, failure_rate)

        if uptime_hours > 168:
            tasks.append(MaintenanceTask(
                id="restart_001",
                task_type=MaintenanceType.RESTART,
                name="Weekly Restart",
                description="Reiniciar sistema para limpiar memoria",
                estimated_duration_minutes=5,
                priority=MaintenancePriority.MEDIUM
            ))

        if failure_rate > 0.05:
            tasks.append(MaintenanceTask(
                id="cleanup_001",
                task_type=MaintenanceType.CLEANUP,
                name="Cache Cleanup",
                description="Limpiar cache y archivos temporales",
                estimated_duration_minutes=10,
                priority=MaintenancePriority.HIGH
            ))

        for i, task in enumerate(pending_tasks):
            tasks.append(MaintenanceTask(
                id=f"pending_{i}",
                task_type=MaintenanceType.INSPECTION,
                name=f"Inspect: {task}",
                description=f"Revisión pendiente: {task}",
                estimated_duration_minutes=15,
                priority=MaintenancePriority.LOW
            ))

        total_downtime = sum(t.estimated_duration_minutes for t in tasks)

        return MaintenanceSchedule(
            tasks=tasks,
            next_maintenance=next_main,
            total_downtime_minutes=total_downtime
        )

    def should_perform_maintenance(self, metrics: Dict[str, Any]) -> Tuple[bool, str]:
        """Determina si debe realizar mantenimiento."""
        uptime = metrics.get('uptime_hours', 0)
        failure_rate = metrics.get('failure_rate', 0.0)
        memory_usage = metrics.get('memory_usage_percent', 50)

        if memory_usage > 90:
            return True, "Memory usage critical (>90%)"

        if failure_rate > 0.15:
            return True, f"High failure rate ({failure_rate:.1%})"

        if uptime > self.config.restart_interval_hours:
            return True, f"Scheduled maintenance after {uptime:.0f}h uptime"

        return False, "No maintenance required"

    def get_recommended_window(self) -> Tuple[datetime, datetime]:
        """Sugiere ventana de tiempo para mantenimiento."""
        now = datetime.now()
        day_start = now.replace(hour=3, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(hours=2)

        if now.hour >= 3:
            day_start += timedelta(days=1)

        return day_start, day_end


@dataclass
class MaintenancePlannerConfig:
    restart_interval_hours: int = 168
    max_failure_rate: float = 0.1
    prefer_low_traffic: bool = True