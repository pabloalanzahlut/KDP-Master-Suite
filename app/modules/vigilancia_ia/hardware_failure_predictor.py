"""
KDP_MASTER - Vigilancia IA: Hardware Failure Predictor
====================================================
Predice fallos de hardware basado en patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import psutil
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class FailureRisk(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class HardwarePrediction:
    component: str
    risk_level: FailureRisk
    probability: float
    indicators: List[str]
    recommendation: str
    estimated_time_to_failure: Optional[str]
    timestamp: datetime


@dataclass
class PredictorConfig:
    lookback_hours: int = 24
    high_temp_threshold: float = 80.0
    high_cpu_threshold: float = 95.0
    high_memory_threshold: float = 90.0
    disk_warning_threshold: float = 90.0


from enum import Enum


class HardwareFailurePredictor:
    """
    Predice fallos de hardware antes de que ocurran.
    """

    def __init__(self, config: Optional[PredictorConfig] = None):
        self.config = config or PredictorConfig()
        self._metrics_history: Dict[str, List[Dict]] = {
            'cpu': [],
            'memory': [],
            'disk': [],
            'network': []
        }

    def record_metrics(self) -> None:
        """Registra métricas actuales."""
        now = datetime.now()
        
        try:
            cpu = psutil.cpu_percent(interval=1, percpu=True)
            cpu_temp = psutil.sensors_temperatures()
            
            self._metrics_history['cpu'].append({
                'timestamp': now,
                'usage': sum(cpu) / len(cpu) if cpu else 0,
                'per_core': cpu,
                'temp': cpu_temp.get('coretemp', [{}])[0].get('current', 0) if cpu_temp else 0
            })
        except Exception as e:
            logger.debug(f"CPU metrics error: {e}")
        
        try:
            memory = psutil.virtual_memory()
            self._metrics_history['memory'].append({
                'timestamp': now,
                'percent': memory.percent,
                'available_mb': memory.available / (1024 * 1024)
            })
        except Exception as e:
            logger.debug(f"Memory metrics error: {e}")
        
        try:
            disk = psutil.disk_usage('/')
            self._metrics_history['disk'].append({
                'timestamp': now,
                'percent': disk.percent,
                'free_gb': disk.free / (1024 * 1024 * 1024)
            })
        except Exception as e:
            logger.debug(f"Disk metrics error: {e}")

    def predict(self) -> List[HardwarePrediction]:
        """Genera predicciones de fallo."""
        predictions = []
        cutoff = datetime.now() - timedelta(hours=self.config.lookback_hours)
        
        cpu_trend = self._analyze_trend('cpu')
        if cpu_trend:
            predictions.extend(cpu_trend)
        
        memory_trend = self._analyze_trend('memory')
        if memory_trend:
            predictions.extend(memory_trend)
        
        disk_trend = self._analyze_trend('disk')
        if disk_trend:
            predictions.extend(disk_trend)
        
        return sorted(predictions, key=lambda p: p.probability, reverse=True)

    def _analyze_trend(self, component: str) -> List[HardwarePrediction]:
        """Analiza tendencia de un componente."""
        history = self._metrics_history.get(component, [])
        if len(history) < 2:
            return []
        
        predictions = []
        
        if component == 'cpu':
            avg_usage = sum(h['usage'] for h in history) / len(history)
            max_usage = max(h['usage'] for h in history)
            temps = [h.get('temp', 0) for h in history if h.get('temp')]
            avg_temp = sum(temps) / len(temps) if temps else 0
            
            indicators = []
            risk = FailureRisk.LOW
            probability = 0.0
            
            if avg_usage > self.config.high_cpu_threshold:
                risk = FailureRisk.HIGH
                probability = 0.8
                indicators.append(f"CPU usage promedio alto: {avg_usage:.1f}%")
            elif avg_usage > 80:
                risk = FailureRisk.MEDIUM
                probability = 0.4
                indicators.append(f"CPU usage elevado: {avg_usage:.1f}%")
            
            if avg_temp > self.config.high_temp_threshold:
                risk = FailureRisk.CRITICAL
                probability = max(probability, 0.9)
                indicators.append(f"Temperatura alta: {avg_temp:.1f}°C")
            
            if indicators:
                predictions.append(HardwarePrediction(
                    component="CPU",
                    risk_level=risk,
                    probability=probability,
                    indicators=indicators,
                    recommendation="Revisar refrigeración y reducir carga",
                    estimated_time_to_failure=self._estimate_time(risk),
                    timestamp=datetime.now()
                ))
        
        elif component == 'memory':
            avg_percent = sum(h['percent'] for h in history) / len(history)
            
            if avg_percent > self.config.high_memory_threshold:
                predictions.append(HardwarePrediction(
                    component="Memory",
                    risk_level=FailureRisk.HIGH,
                    probability=0.7,
                    indicators=[f"Memory usage alto: {avg_percent:.1f}%"],
                    recommendation="Liberar memoria, revisar memory leaks",
                    estimated_time_to_failure="2-4 horas",
                    timestamp=datetime.now()
                ))
        
        elif component == 'disk':
            avg_percent = sum(h['percent'] for h in history) / len(history)
            
            if avg_percent > self.config.disk_warning_threshold:
                predictions.append(HardwarePrediction(
                    component="Disk",
                    risk_level=FailureRisk.MEDIUM,
                    probability=0.5,
                    indicators=[f"Disk usage alto: {avg_percent:.1f}%"],
                    recommendation="Liberar espacio, archivar datos antiguos",
                    estimated_time_to_failure="24-48 horas",
                    timestamp=datetime.now()
                ))
        
        return predictions

    def _estimate_time(self, risk: FailureRisk) -> str:
        """Estima tiempo hasta fallo."""
        times = {
            FailureRisk.LOW: "7+ días",
            FailureRisk.MEDIUM: "2-5 días",
            FailureRisk.HIGH: "12-24 horas",
            FailureRisk.CRITICAL: "Inmediato"
        }
        return times.get(risk, "Desconocido")

    def get_health_summary(self) -> Dict:
        """Obtiene resumen de salud general."""
        predictions = self.predict()
        
        if not predictions:
            return {
                "overall_risk": FailureRisk.LOW.value,
                "predictions": [],
                "healthy": True
            }
        
        max_risk = max(p.risk_level for p in predictions)
        
        return {
            "overall_risk": max_risk.value,
            "prediction_count": len(predictions),
            "healthy": max_risk == FailureRisk.LOW,
            "top_risks": [
                {"component": p.component, "risk": p.risk_level.value, "prob": p.probability}
                for p in predictions[:3]
            ]
        }


def create_failure_predictor(**kwargs) -> HardwareFailurePredictor:
    return HardwareFailurePredictor(PredictorConfig(**kwargs))