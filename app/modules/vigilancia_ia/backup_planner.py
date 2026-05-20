"""
KDP_MASTER - Vigilancia IA: Backup Planner
=========================================
Programa backups en baja carga.
Usa Ollama para optimización de scheduling.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class BackupType(Enum):
    FULL = "full"
    INCREMENTAL = "incremental"
    DIFFERENTIAL = "differential"


class BackupStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class BackupTask:
    id: str
    backup_type: BackupType
    target_path: str
    destination: str
    estimated_size_mb: int
    estimated_duration_minutes: int
    status: BackupStatus = BackupStatus.PENDING
    scheduled_time: Optional[datetime] = None


@dataclass
class BackupSchedule:
    tasks: List[BackupTask]
    next_backup: Optional[datetime]
    last_backup: Optional[datetime]
    total_size_mb: int


@dataclass
class BackupPlannerConfig:
    prefer_hours: List[int] = None
    max_duration_minutes: int = 60
    low_traffic_threshold: float = 0.2


class BackupPlanner:
    """
    Programa backups en momentos de baja actividad.
    """

    def __init__(self, config: Optional[BackupPlannerConfig] = None):
        self.config = config or BackupPlannerConfig()
        if self.config.prefer_hours is None:
            self.config.prefer_hours = [2, 3, 4]
        self._last_backup: Optional[datetime] = None

    def create_schedule(
        self,
        files_to_backup: List[str],
        traffic_level: float = 0.2,
        preferred_backup_type: BackupType = BackupType.INCREMENTAL
    ) -> BackupSchedule:
        """Crea schedule de backup."""
        tasks = []
        total_size = 0

        for i, file_path in enumerate(files_to_backup):
            task = BackupTask(
                id=f"backup_{i}",
                backup_type=preferred_backup_type,
                target_path=file_path,
                destination=self._get_destination(file_path),
                estimated_size_mb=self._estimate_size(file_path),
                estimated_duration_minutes=self._estimate_duration(file_path)
            )
            tasks.append(task)
            total_size += task.estimated_size_mb

        scheduled = self._find_best_window(traffic_level)
        for task in tasks:
            task.scheduled_time = scheduled

        return BackupSchedule(
            tasks=tasks,
            next_backup=scheduled,
            last_backup=self._last_backup,
            total_size_mb=total_size
        )

    def _find_best_window(self, traffic_level: float) -> datetime:
        """Encuentra mejor ventana para backup."""
        now = datetime.now()

        if traffic_level < self.config.low_traffic_threshold:
            return now

        for hour in self.config.prefer_hours:
            candidate = now.replace(hour=hour, minute=0, second=0, microsecond=0)
            if candidate > now + timedelta(hours=1):
                return candidate

        return now + timedelta(days=1)

    def _get_destination(self, file_path: str) -> str:
        """Obtiene destino de backup."""
        import os
        backup_dir = os.path.join(os.path.dirname(file_path), 'backups')
        return backup_dir

    def _estimate_size(self, file_path: str) -> int:
        """Estima tamaño de archivo."""
        try:
            import os
            if os.path.exists(file_path):
                return max(1, os.path.getsize(file_path) // (1024 * 1024))
        except:
            pass
        return 10

    def _estimate_duration(self, file_path: str) -> int:
        """Estima duración de backup."""
        size_mb = self._estimate_size(file_path)
        return max(1, size_mb // 10)

    def is_safe_to_backup(self, metrics: Dict[str, Any]) -> bool:
        """Determina si es seguro hacer backup."""
        if metrics.get('disk_space_mb', 10000) < 1000:
            return False
        if metrics.get('active_operations', 0) > 5:
            return False
        if metrics.get('error_rate', 0) > 0.05:
            return False
        return True

    def mark_completed(self, task_id: str):
        """Marca backup como completado."""
        self._last_backup = datetime.now()

    def get_backup_recommendations(self) -> List[str]:
        """Obtiene recomendaciones de backup."""
        recommendations = []

        if not self._last_backup or (datetime.now() - self._last_backup).days > 1:
            recommendations.append("Backup overdue - schedule immediately")

        recommendations.append("Use incremental backups for daily saves")
        recommendations.append("Full backup recommended weekly")

        return recommendations