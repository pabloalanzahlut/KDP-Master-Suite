"""
KDP_MASTER - Vigilancia IA: Energy Optimizer
============================================
Optimiza consumo de energía para vigilancia continua.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import psutil
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class PowerMode(Enum):
    HIGH_PERFORMANCE = "high_performance"
    BALANCED = "balanced"
    POWER_SAVER = "power_saver"


class BatteryStatus(Enum):
    AC_POWER = "ac_power"
    BATTERY_CHARGING = "battery_charging"
    BATTERY_DISCHARGING = "battery_discharging"
    UNKNOWN = "unknown"


@dataclass
class EnergyMetrics:
    cpu_usage_percent: float
    memory_usage_mb: float
    power_mode: PowerMode
    battery_percent: Optional[float]
    is_charging: bool
    estimated_watts: float
    timestamp: datetime


@dataclass
class EnergyRecommendation:
    action: str
    reason: str
    estimated_savings_watts: float
    priority: int


@dataclass
class EnergyOptimizerConfig:
    target_watts: float = 50.0
    battery_threshold_percent: float = 20.0
    auto_adjust: bool = True
    check_interval_seconds: int = 60


from enum import Enum


class EnergyOptimizer:
    """
    Optimizador de consumo de energía para vigilancia 24h.
    """

    def __init__(self, config: Optional[EnergyOptimizerConfig] = None):
        self.config = config or EnergyOptimizerConfig()
        self._history: List[EnergyMetrics] = []
        self._current_mode = PowerMode.BALANCED

    def get_current_metrics(self) -> EnergyMetrics:
        """Obtiene métricas actuales de energía."""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            memory_mb = memory.used / (1024 * 1024)
            
            battery = None
            is_charging = False
            try:
                battery = psutil.sensors_battery()
                if battery:
                    battery_percent = battery.percent
                    is_charging = battery.power_plugged
                    battery_status = BatteryStatus.BATTERY_CHARGING if is_charging else BatteryStatus.BATTERY_DISCHARGING
                else:
                    battery_status = BatteryStatus.AC_POWER
            except Exception:
                battery_status = BatteryStatus.UNKNOWN
            
            base_watts = 5.0
            cpu_watts = cpu_percent * 0.1
            memory_watts = memory_mb * 0.001
            estimated_watts = base_watts + cpu_watts + memory_watts
            
            return EnergyMetrics(
                cpu_usage_percent=cpu_percent,
                memory_usage_mb=memory_mb,
                power_mode=self._current_mode,
                battery_percent=battery.percent if battery else None,
                is_charging=is_charging,
                estimated_watts=estimated_watts,
                timestamp=datetime.now()
            )
        except Exception as e:
            logger.error(f"Failed to get energy metrics: {e}")
            return EnergyMetrics(
                cpu_usage_percent=0,
                memory_usage_mb=0,
                power_mode=self._current_mode,
                battery_percent=None,
                is_charging=False,
                estimated_watts=0,
                timestamp=datetime.now()
            )

    def get_recommendations(self, metrics: EnergyMetrics) -> List[EnergyRecommendation]:
        """Genera recomendaciones de optimización."""
        recommendations = []
        
        if metrics.cpu_usage_percent > 80:
            recommendations.append(EnergyRecommendation(
                action="Reducir tareas de fondo",
                reason="CPU usage alto (>80%)",
                estimated_savings_watts=5.0,
                priority=1
            ))
        
        if metrics.memory_usage_mb > 1000:
            recommendations.append(EnergyRecommendation(
                action="Liberar memoria caché",
                reason="Memory usage alto (>1GB)",
                estimated_savings_watts=2.0,
                priority=2
            ))
        
        if metrics.estimated_watts > self.config.target_watts:
            recommendations.append(EnergyRecommendation(
                action="Cambiar a modo ahorro",
                reason=f"Consumo ({metrics.estimated_watts:.1f}W) excede objetivo ({self.config.target_watts}W)",
                estimated_savings_watts=10.0,
                priority=3
            ))
        
        if metrics.battery_percent and metrics.battery_percent < self.config.battery_threshold_percent:
            if not metrics.is_charging:
                recommendations.append(EnergyRecommendation(
                    action="Reducir actividad",
                    reason=f"Batería baja ({metrics.battery_percent}%)",
                    estimated_savings_watts=15.0,
                    priority=1
                ))
        
        return sorted(recommendations, key=lambda r: r.priority)

    def adjust_power_mode(self, metrics: EnergyMetrics) -> PowerMode:
        """Ajusta modo de energía automáticamente."""
        if not self.config.auto_adjust:
            return self._current_mode
        
        if metrics.battery_percent and metrics.battery_percent < 20 and not metrics.is_charging:
            new_mode = PowerMode.POWER_SAVER
        elif metrics.cpu_usage_percent > 90:
            new_mode = PowerMode.BALANCED
        else:
            new_mode = PowerMode.HIGH_PERFORMANCE
        
        if new_mode != self._current_mode:
            logger.info(f"Changing power mode: {self._current_mode.value} -> {new_mode.value}")
            self._current_mode = new_mode
        
        return new_mode

    def get_stats(self) -> Dict:
        """Retorna estadísticas."""
        if not self._history:
            metrics = self.get_current_metrics()
            self._history.append(metrics)
        
        avg_watts = sum(m.estimated_watts for m in self._history) / len(self._history) if self._history else 0
        avg_cpu = sum(m.cpu_usage_percent for m in self._history) / len(self._history) if self._history else 0
        
        return {
            "current_mode": self._current_mode.value,
            "average_watts": round(avg_watts, 2),
            "average_cpu_percent": round(avg_cpu, 2),
            "samples_collected": len(self._history),
            "target_watts": self.config.target_watts
        }


def create_energy_optimizer(**kwargs) -> EnergyOptimizer:
    return EnergyOptimizer(EnergyOptimizerConfig(**kwargs))