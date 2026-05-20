"""
KDP_MASTER - Vigilancia IA: Deep Scan Planner
============================================
Programa escaneos nocturnos para análisis profundo.
Usa Ollama para análisis de patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class ScanType(Enum):
    FULL = "full"
    INCREMENTAL = "incremental"
    DEEP_ANALYSIS = "deep_analysis"
    SECURITY = "security"


@dataclass
class ScanTask:
    id: str
    scan_type: ScanType
    targets: List[str]
    duration_minutes: int
    priority: int
    scheduled_time: Optional[datetime] = None


@dataclass
class ScanSchedule:
    tasks: List[ScanTask]
    next_scan: Optional[datetime]
    total_duration_minutes: int


@dataclass
class DeepScanConfig:
    prefer_hours: List[int] = None
    max_duration_minutes: int = 120
    enable_deep_analysis: bool = True
    security_scan_enabled: bool = True


class DeepScanPlanner:
    """
    Programa escaneos profundos durante horas de baja actividad.
    """

    def __init__(self, config: Optional[DeepScanConfig] = None):
        self.config = config or DeepScanConfig()
        if self.config.prefer_hours is None:
            self.config.prefer_hours = [2, 3, 4, 5]
        self._scan_history: List[Dict] = []

    def create_schedule(
        self,
        targets: List[str],
        scan_type: ScanType = ScanType.INCREMENTAL
    ) -> ScanSchedule:
        """Crea schedule de escaneo."""
        tasks = []

        if scan_type == ScanType.FULL or scan_type == ScanType.DEEP_ANALYSIS:
            tasks.append(ScanTask(
                id="deep_scan",
                scan_type=ScanType.DEEP_ANALYSIS,
                targets=targets,
                duration_minutes=self.config.max_duration_minutes,
                priority=1
            ))

        if self.config.security_scan_enabled:
            tasks.append(ScanTask(
                id="security_scan",
                scan_type=ScanType.SECURITY,
                targets=targets[:5],
                duration_minutes=30,
                priority=2
            ))

        tasks.append(ScanTask(
            id="incremental_scan",
            scan_type=ScanType.INCREMENTAL,
            targets=targets,
            duration_minutes=15,
            priority=3
        ))

        total_duration = sum(t.duration_minutes for t in tasks)
        scheduled = self._find_best_window(total_duration)

        for task in tasks:
            task.scheduled_time = scheduled

        return ScanSchedule(
            tasks=tasks,
            next_scan=scheduled,
            total_duration_minutes=total_duration
        )

    def _find_best_window(self, required_minutes: int) -> datetime:
        """Encuentra mejor ventana para escaneo."""
        now = datetime.now()

        for hour in self.config.prefer_hours:
            candidate = now.replace(hour=hour, minute=0, second=0, microsecond=0)
            if candidate > now + timedelta(hours=1):
                return candidate

        return now + timedelta(days=1)

    def should_run(
        self,
        current_metrics: Dict[str, Any],
        last_scan: Optional[datetime] = None
    ) -> Tuple[bool, str]:
        """Determina si debe ejecutar escaneo."""
        if not self.config.enable_deep_analysis:
            return False, "Deep scan disabled in config"

        if current_metrics.get('active_downloads', 0) > 0:
            return False, "Active downloads in progress"

        if current_metrics.get('error_rate', 0) > 0.1:
            return False, "High error rate - skipping scan"

        if last_scan:
            hours_since = (datetime.now() - last_scan).total_seconds() / 3600
            if hours_since < 6:
                return False, f"Last scan was {hours_since:.1f}h ago"

        return True, "Ready for deep scan"

    def get_recommendations(self) -> List[str]:
        """Obtiene recomendaciones de escaneo."""
        recommendations = []

        recommendations.append("Schedule deep scans during off-peak hours")
        recommendations.append("Use incremental scans for daily maintenance")
        recommendations.append("Run full analysis weekly for comprehensive review")

        if self.config.security_scan_enabled:
            recommendations.append("Security scans should run before weekly restart")

        return recommendations

    def mark_completed(self, scan_id: str):
        """Marca escaneo como completado."""
        self._scan_history.append({
            'id': scan_id,
            'timestamp': datetime.now(),
            'status': 'completed'
        })

    def get_scan_statistics(self) -> Dict:
        """Obtiene estadísticas de escaneos."""
        if not self._scan_history:
            return {'total_scans': 0, 'last_scan': None}

        return {
            'total_scans': len(self._scan_history),
            'last_scan': self._scan_history[-1]['timestamp'] if self._scan_history else None
        }