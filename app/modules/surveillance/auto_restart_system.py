"""
KDP_MASTER - Surveillance Module: Auto Restart System
======================================================
Reinicia componentes automáticamente tras fallos críticos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import logging
import threading
from enum import Enum
from typing import Optional, List, Callable, Dict
from dataclasses import dataclass, field
from datetime import datetime, timedelta


logger = logging.getLogger(__name__)


class RestartPolicy(Enum):
    IMMEDIATE = "immediate"
    DELAYED = "delayed"
    BACKOFF = "backoff"
    MANUAL = "manual"


class ComponentStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    FAILED = "failed"
    RESTARTING = "restarting"


@dataclass
class Component:
    name: str
    status: ComponentStatus = ComponentStatus.HEALTHY
    failures: int = 0
    last_restart: Optional[datetime] = None
    restart_count: int = 0
    health_func: Optional[Callable] = None
    restart_func: Optional[Callable] = None


@dataclass
class RestartEvent:
    component: str
    policy: RestartPolicy
    delay_s: float
    success: bool
    error: Optional[str]
    timestamp: datetime


@dataclass
class AutoRestartConfig:
    max_restarts_per_hour: int = 5
    backoff_base_s: float = 5.0
    backoff_max_s: float = 300.0
    health_check_interval_s: float = 30.0
    monitor_enabled: bool = True


class AutoRestartSystem:
    """Sistema automático de reinicio de componentes."""

    def __init__(self, config: Optional[AutoRestartConfig] = None):
        self.config = config or AutoRestartConfig()
        self._components: Dict[str, Component] = {}
        self._events: List[RestartEvent] = []
        self._lock = threading.Lock()
        self._running = False

    def register(self, name: str, health_func: Callable = None, restart_func: Callable = None) -> None:
        """Registra un componente monitoreable."""
        with self._lock:
            self._components[name] = Component(
                name=name,
                health_func=health_func,
                restart_func=restart_func,
            )

    def report_failure(self, name: str) -> None:
        """Reporta fallo de un componente."""
        with self._lock:
            comp = self._components.get(name)
            if not comp:
                logger.warning(f"Componente no registrado: {name}")
                return

            comp.failures += 1
            comp.status = ComponentStatus.FAILED

            if not self._should_restart(comp):
                logger.info(f"Límite de reinicios excedido para {name}, paso a manual")
                return

            policy = self._determine_policy(comp)
            delay = self._calculate_delay(comp, policy)
            self._schedule_restart(name, policy, delay)

    def _should_restart(self, comp: Component) -> bool:
        """Verifica si aún se puede reiniciar según política."""
        recent = sum(1 for e in self._events[-60:]
                     if e.component == comp.name
                     and e.timestamp > datetime.now() - timedelta(hours=1))
        return recent < self.config.max_restarts_per_hour

    def _determine_policy(self, comp: Component) -> RestartPolicy:
        if comp.failures >= 5:
            return RestartPolicy.MANUAL
        elif comp.failures >= 3:
            return RestartPolicy.BACKOFF
        elif comp.failures >= 1:
            return RestartPolicy.DELAYED
        return RestartPolicy.IMMEDIATE

    def _calculate_delay(self, comp: Component, policy: RestartPolicy) -> float:
        if policy == RestartPolicy.IMMEDIATE:
            return 0.0
        elif policy == RestartPolicy.DELAYED:
            return 5.0
        elif policy == RestartPolicy.BACKOFF:
            delay = self.config.backoff_base_s * (2 ** (comp.restart_count - 1))
            return min(delay, self.config.backoff_max_s)
        return float("inf")

    def _schedule_restart(self, name: str, policy: RestartPolicy, delay: float) -> None:
        """Programa reinicio en hilo separado."""
        comp = self._components[name]
        comp.status = ComponentStatus.RESTARTING

        def _do_restart():
            if delay > 0:
                time.sleep(delay)

            try:
                if comp.restart_func:
                    comp.restart_func()
                success = True
                error = None
                comp.status = ComponentStatus.HEALTHY
            except Exception as e:
                success = False
                error = str(e)
                comp.status = ComponentStatus.FAILED
                logger.error(f"Error reiniciando {name}: {e}")

            comp.restart_count += 1
            comp.last_restart = datetime.now()

            event = RestartEvent(
                component=name,
                policy=policy,
                delay_s=delay,
                success=success,
                error=error,
                timestamp=datetime.now(),
            )
            with self._lock:
                self._events.append(event)

        thread = threading.Thread(target=_do_restart, daemon=True)
        thread.start()

    def get_status(self, name: Optional[str] = None) -> Dict:
        """Retorna estado de componentes."""
        with self._lock:
            if name:
                comp = self._components.get(name)
                if not comp:
                    return {}
                return {
                    "name": comp.name,
                    "status": comp.status.value,
                    "failures": comp.failures,
                    "restart_count": comp.restart_count,
                    "last_restart": comp.last_restart.isoformat() if comp.last_restart else None,
                }

            return {
                "components": {
                    n: {
                        "status": c.status.value,
                        "failures": c.failures,
                        "restart_count": c.restart_count,
                    }
                    for n, c in self._components.items()
                },
                "total_events": len(self._events),
                "last_events": [
                    {"component": e.component, "success": e.success, "timestamp": e.timestamp.isoformat()}
                    for e in self._events[-5:]
                ],
            }


def create_auto_restart_system(**kwargs) -> AutoRestartSystem:
    return AutoRestartSystem(AutoRestartConfig(**kwargs))
