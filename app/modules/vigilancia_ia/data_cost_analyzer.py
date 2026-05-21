"""
KDP_MASTER - Vigilancia IA: Data Cost Analyzer
=============================================
Estima consumo de datos móviles.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import psutil
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


@dataclass
class DataUsageMetrics:
    bytes_sent: int
    bytes_recv: int
    mb_sent: float
    mb_recv: float
    timestamp: datetime


@dataclass
class DataCostEstimate:
    current_session_mb: float
    daily_estimate_mb: float
    weekly_estimate_mb: float
    cost_per_gb: float
    estimated_cost: float
    is_expensive_connection: bool


@dataclass
class DataCostConfig:
    cost_per_gb: float = 0.10
    expensive_threshold_mb: float = 1000.0
    mobile_adaptive: bool = True


class DataCostAnalyzer:
    """
    Analizador de consumo de datos móviles.
    """

    def __init__(self, config: Optional[DataCostConfig] = None):
        self.config = config or DataCostConfig()
        self._baseline: Optional[DataUsageMetrics] = None
        self._history: List[DataUsageMetrics] = []

    def set_baseline(self) -> DataUsageMetrics:
        """Establece línea base de uso."""
        net = psutil.net_io_counters()
        baseline = DataUsageMetrics(
            bytes_sent=net.bytes_sent,
            bytes_recv=net.bytes_recv,
            mb_sent=net.bytes_sent / (1024 * 1024),
            mb_recv=net.bytes_recv / (1024 * 1024),
            timestamp=datetime.now()
        )
        self._baseline = baseline
        self._history.append(baseline)
        return baseline

    def measure_current(self) -> DataUsageMetrics:
        """Mide uso actual."""
        if not self._baseline:
            return self.set_baseline()
        
        net = psutil.net_io_counters()
        current = DataUsageMetrics(
            bytes_sent=net.bytes_sent,
            bytes_recv=net.bytes_recv,
            mb_sent=net.bytes_sent / (1024 * 1024),
            mb_recv=net.bytes_recv / (1024 * 1024),
            timestamp=datetime.now()
        )
        self._history.append(current)
        return current

    def get_session_usage(self) -> float:
        """Obtiene uso desde baseline."""
        if not self._baseline:
            return 0.0
        
        current = self.measure_current()
        return (current.mb_sent - self._baseline.mb_sent) + (current.mb_recv - self._baseline.mb_recv)

    def estimate_costs(self, hours_remaining: float = 24.0) -> DataCostEstimate:
        """Estima costos de datos."""
        session_mb = self.get_session_usage()
        
        elapsed_hours = 1.0
        if self._baseline:
            elapsed = datetime.now() - self._baseline.timestamp
            elapsed_hours = max(1.0, elapsed.total_seconds() / 3600)
        
        rate_per_hour = session_mb / elapsed_hours
        daily_estimate = rate_per_hour * 24
        weekly_estimate = daily_estimate * 7
        
        estimated_cost = (weekly_estimate / 1024) * self.config.cost_per_gb
        
        is_expensive = daily_estimate > self.config.expensive_threshold_mb
        
        return DataCostEstimate(
            current_session_mb=round(session_mb, 2),
            daily_estimate_mb=round(daily_estimate, 2),
            weekly_estimate_mb=round(weekly_estimate, 2),
            cost_per_gb=self.config.cost_per_gb,
            estimated_cost=round(estimated_cost, 4),
            is_expensive_connection=is_expensive
        )

    def get_optimization_tips(self, estimate: DataCostEstimate) -> List[str]:
        """Genera tips de optimización."""
        tips = []
        
        if estimate.is_expensive_connection:
            tips.append("⚠️ Conexión costosa detectada. Considerar WiFi.")
        
        if estimate.daily_estimate_mb > 500:
            tips.append("Uso alto de datos. Reducir frecuencia de sincronización.")
        
        if estimate.daily_estimate_mb > 200:
            tips.append("Comprimir datos antes de transmitir.")
        
        if not tips:
            tips.append("✅ Uso de datos dentro de parámetros normales.")
        
        return tips

    def get_summary(self) -> Dict:
        """Obtiene resumen completo."""
        estimate = self.estimate_costs()
        
        return {
            "session_mb": estimate.current_session_mb,
            "daily_estimate_mb": estimate.daily_estimate_mb,
            "weekly_estimate_mb": estimate.weekly_estimate_mb,
            "estimated_weekly_cost": f"${estimate.estimated_cost:.2f}",
            "is_expensive": estimate.is_expensive_connection,
            "tips": self.get_optimization_tips(estimate),
            "samples_collected": len(self._history)
        }


def create_data_cost_analyzer(**kwargs) -> DataCostAnalyzer:
    return DataCostAnalyzer(DataCostConfig(**kwargs))