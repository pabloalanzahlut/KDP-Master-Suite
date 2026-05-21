"""
KDP_MASTER - Vigilancia IA: Task Planner
=======================================
Programa mantenimientos y tareas de vigilancia.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class TaskPriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


class TaskStatus(Enum):
    PENDING = "pending"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Task:
    id: str
    name: str
    description: str
    priority: TaskPriority
    status: TaskStatus
    scheduled_time: Optional[datetime]
    duration_minutes: int
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)


@dataclass
class SchedulePlan:
    tasks: List[Task]
    estimated_duration_hours: float
    conflicts: List[str]
    generated_at: datetime


@dataclass
class TaskPlannerConfig:
    maintenance_window_start: str = "02:00"
    maintenance_window_end: str = "06:00"
    max_concurrent_tasks: int = 3
    prioritize_critical: bool = True


class TaskPlanner:
    """
    Planificador de tareas de mantenimiento y vigilancia.
    """

    def __init__(self, config: Optional[TaskPlannerConfig] = None):
        self.config = config or TaskPlannerConfig()
        self._tasks: Dict[str, Task] = {}
        self._execution_log: List[Dict] = []

    def create_task(
        self,
        name: str,
        description: str,
        priority: TaskPriority = TaskPriority.NORMAL,
        duration_minutes: int = 30,
        dependencies: Optional[List[str]] = None
    ) -> Task:
        """Crea una nueva tarea."""
        task_id = f"task_{datetime.now().timestamp()}"
        
        task = Task(
            id=task_id,
            name=name,
            description=description,
            priority=priority,
            status=TaskStatus.PENDING,
            scheduled_time=None,
            duration_minutes=duration_minutes,
            dependencies=dependencies or []
        )
        
        self._tasks[task_id] = task
        logger.info(f"Created task: {name} ({task_id})")
        return task

    def schedule_tasks(self, tasks: List[Task]) -> SchedulePlan:
        """Programa lista de tareas."""
        if self.config.prioritize_critical:
            sorted_tasks = sorted(
                tasks,
                key=lambda t: t.priority.value,
                reverse=True
            )
        else:
            sorted_tasks = tasks
        
        scheduled = []
        conflicts = []
        current_time = datetime.now()
        
        for task in sorted_tasks:
            scheduled_time = self._find_available_slot(
                task, scheduled, current_time
            )
            
            if scheduled_time:
                task.scheduled_time = scheduled_time
                task.status = TaskStatus.SCHEDULED
                scheduled.append(task)
            else:
                conflicts.append(f"No se pudo programar: {task.name}")
        
        total_duration = sum(t.duration_minutes for t in scheduled) / 60
        
        return SchedulePlan(
            tasks=scheduled,
            estimated_duration_hours=total_duration,
            conflicts=conflicts,
            generated_at=datetime.now()
        )

    def _find_available_slot(
        self,
        task: Task,
        scheduled: List[Task],
        start_time: datetime
    ) -> Optional[datetime]:
        """Encuentra slot disponible para tarea."""
        deps_scheduled = all(
            any(t.id == dep and t.status in [TaskStatus.SCHEDULED, TaskStatus.COMPLETED] 
                for t in self._tasks.values())
            for dep in task.dependencies
        )
        
        if task.dependencies and not deps_scheduled:
            return None
        
        end_of_day = start_time.replace(
            hour=23, minute=59, second=59
        )
        
        candidate = start_time
        for existing in scheduled:
            if existing.scheduled_time:
                task_end = candidate + timedelta(minutes=task.duration_minutes)
                task_start = candidate
                
                existing_end = existing.scheduled_time + timedelta(
                    minutes=existing.duration_minutes
                )
                
                if task_start < existing_end and task_end > existing.scheduled_time:
                    candidate = existing_end
        
        return candidate

    def execute_task(self, task_id: str) -> bool:
        """Ejecuta una tarea."""
        if task_id not in self._tasks:
            return False
        
        task = self._tasks[task_id]
        task.status = TaskStatus.RUNNING
        
        logger.info(f"Executing task: {task.name}")
        
        try:
            task.status = TaskStatus.COMPLETED
            self._execution_log.append({
                "task_id": task_id,
                "status": "success",
                "executed_at": datetime.now().isoformat()
            })
            return True
        except Exception as e:
            task.status = TaskStatus.FAILED
            self._execution_log.append({
                "task_id": task_id,
                "status": "failed",
                "error": str(e),
                "executed_at": datetime.now().isoformat()
            })
            return False

    def get_pending_tasks(self) -> List[Task]:
        """Obtiene tareas pendientes."""
        return [t for t in self._tasks.values() if t.status == TaskStatus.PENDING]

    def get_stats(self) -> Dict:
        """Retorna estadísticas."""
        by_status = {}
        for task in self._tasks.values():
            status = task.status.value
            by_status[status] = by_status.get(status, 0) + 1
        
        return {
            "total_tasks": len(self._tasks),
            "by_status": by_status,
            "execution_log_size": len(self._execution_log)
        }


def create_task_planner(**kwargs) -> TaskPlanner:
    return TaskPlanner(TaskPlannerConfig(**kwargs))