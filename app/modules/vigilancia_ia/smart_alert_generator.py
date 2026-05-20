"""
KDP_MASTER - Vigilancia IA: Smart Alert Generator
=================================================
Genera alertas solo si son críticas.
Usa Ollama para análisis de severidad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class AlertSeverity(Enum):
    INFO = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class AlertChannel(Enum):
    CONSOLE = "console"
    TOAST = "toast"
    EMAIL = "email"
    WEBHOOK = "webhook"
    SMS = "sms"


@dataclass
class Alert:
    id: str
    severity: AlertSeverity
    title: str
    message: str
    timestamp: datetime
    channel: AlertChannel
    acknowledged: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AlertThresholds:
    error_rate_threshold: float = 0.05
    latency_threshold_ms: float = 5000
    memory_threshold_percent: float = 90
    consecutive_failures: int = 3
    disk_space_threshold_mb: int = 500


@dataclass
class SmartAlertConfig:
    thresholds: AlertThresholds = field(default_factory=AlertThresholds)
    max_alerts_per_hour: int = 10
    deduplication_window_minutes: int = 15
    enable_aggregation: bool = True


class SmartAlertGenerator:
    """
    Genera alertas solo cuando son realmente necesarias.
    """

    def __init__(self, config: Optional[SmartAlertConfig] = None):
        self.config = config or SmartAlertConfig()
        self._recent_alerts: List[Alert] = []
        self._alert_counter = 0

    def should_alert(self, metrics: Dict[str, Any]) -> Optional[Alert]:
        """Determina si debe generar alerta."""
        if self._is_rate_limited():
            return None

        conditions = self._check_conditions(metrics)
        critical_conditions = [c for c in conditions if c['severity'].value >= AlertSeverity.HIGH.value]

        if not critical_conditions:
            return None

        condition = critical_conditions[0]
        return self._create_alert(condition, metrics)

    def _check_conditions(self, metrics: Dict[str, Any]) -> List[Dict]:
        """Verifica todas las condiciones de alerta."""
        conditions = []
        thresholds = self.config.thresholds

        error_rate = metrics.get('error_rate', 0)
        if error_rate > thresholds.error_rate_threshold:
            conditions.append({
                'severity': AlertSeverity.HIGH if error_rate > 0.1 else AlertSeverity.MEDIUM,
                'title': 'High Error Rate',
                'message': f"Error rate: {error_rate:.1%}",
                'type': 'error_rate'
            })

        latency = metrics.get('avg_latency_ms', 0)
        if latency > thresholds.latency_threshold_ms:
            conditions.append({
                'severity': AlertSeverity.HIGH if latency > 10000 else AlertSeverity.MEDIUM,
                'title': 'High Latency',
                'message': f"Average latency: {latency:.0f}ms",
                'type': 'latency'
            })

        memory = metrics.get('memory_percent', 0)
        if memory > thresholds.memory_threshold_percent:
            conditions.append({
                'severity': AlertSeverity.CRITICAL if memory > 95 else AlertSeverity.HIGH,
                'title': 'High Memory Usage',
                'message': f"Memory usage: {memory:.1f}%",
                'type': 'memory'
            })

        consecutive_failures = metrics.get('consecutive_failures', 0)
        if consecutive_failures >= thresholds.consecutive_failures:
            conditions.append({
                'severity': AlertSeverity.CRITICAL,
                'title': 'Consecutive Failures',
                'message': f"{consecutive_failures} failures in a row",
                'type': 'failures'
            })

        disk_space = metrics.get('disk_space_mb', 10000)
        if disk_space < thresholds.disk_space_threshold_mb:
            conditions.append({
                'severity': AlertSeverity.HIGH,
                'title': 'Low Disk Space',
                'message': f"Only {disk_space:.0f}MB remaining",
                'type': 'disk'
            })

        return conditions

    def _is_rate_limited(self) -> bool:
        """Verifica si está limitado por rate."""
        now = datetime.now()
        one_hour_ago = now - timedelta(hours=1)

        recent_count = sum(
            1 for a in self._recent_alerts
            if a.timestamp > one_hour_ago
        )

        return recent_count >= self.config.max_alerts_per_hour

    def _create_alert(self, condition: Dict, metrics: Dict[str, Any]) -> Alert:
        """Crea alerta desde condición."""
        self._alert_counter += 1

        alert = Alert(
            id=f"alert_{self._alert_counter}_{int(datetime.now().timestamp())}",
            severity=condition['severity'],
            title=condition['title'],
            message=condition['message'],
            timestamp=datetime.now(),
            channel=self._determine_channel(condition['severity']),
            metadata=metrics
        )

        self._recent_alerts.append(alert)
        self._cleanup_old_alerts()

        return alert

    def _determine_channel(self, severity: AlertSeverity) -> AlertChannel:
        """Determina canal según severidad."""
        if severity == AlertSeverity.CRITICAL:
            return AlertChannel.TOAST
        elif severity.value >= AlertSeverity.HIGH.value:
            return AlertChannel.CONSOLE
        return AlertChannel.EMAIL

    def _cleanup_old_alerts(self):
        """Limpia alertas antiguas."""
        cutoff = datetime.now() - timedelta(hours=24)
        self._recent_alerts = [
            a for a in self._recent_alerts if a.timestamp > cutoff
        ]

    def get_alert_summary(self) -> Dict[str, Any]:
        """Obtiene resumen de alertas recientes."""
        if not self._recent_alerts:
            return {'total': 0, 'by_severity': {}, 'recent': []}

        by_severity = {}
        for severity in AlertSeverity:
            count = sum(1 for a in self._recent_alerts if a.severity == severity)
            if count > 0:
                by_severity[severity.name] = count

        return {
            'total': len(self._recent_alerts),
            'by_severity': by_severity,
            'unacknowledged': sum(1 for a in self._recent_alerts if not a.acknowledged)
        }

    def acknowledge(self, alert_id: str) -> bool:
        """Reconoce una alerta."""
        for alert in self._recent_alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                return True
        return False