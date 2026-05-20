"""
KDP_MASTER - Vigilancia IA: Session Recovery
===========================================
Guía para recuperar sesiones tras fallos.
Usa Ollama local para análisis de errores.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class FailureType(Enum):
    NETWORK_ERROR = "network_error"
    TIMEOUT = "timeout"
    AUTH_FAILED = "auth_failed"
    SERVER_ERROR = "server_error"
    UNKNOWN = "unknown"


class RecoveryAction(Enum):
    RETRY = "retry"
    RECONNECT = "reconnect"
    RESET = "reset"
    SWITCH_PROXY = "switch_proxy"
    MANUAL_INTERVENTION = "manual_intervention"


@dataclass
class SessionState:
    session_id: Optional[str]
    last_activity: Optional[datetime]
    is_active: bool
    error_count: int
    last_error: Optional[str]


@dataclass
class RecoveryStep:
    step_number: int
    action: RecoveryAction
    description: str
    estimated_time_seconds: int
    prerequisites: List[str] = field(default_factory=list)


@dataclass
class RecoveryPlan:
    failure_type: FailureType
    steps: List[RecoveryStep]
    estimated_total_time_seconds: int
    success_probability: float
    warnings: List[str] = field(default_factory=list)


@dataclass
class SessionRecoveryConfig:
    max_retries: int = 3
    retry_delay_seconds: int = 5
    require_manual_after_retries: bool = True


class SessionRecovery:
    """
    Guía la recuperación de sesiones fallidas.
    """

    def __init__(self, config: Optional[SessionRecoveryConfig] = None):
        self.config = config or SessionRecoveryConfig()
        self._recovery_history: List[Dict] = []

    def analyze_failure(
        self,
        error_message: str,
        error_code: Optional[int] = None,
        context: Optional[Dict] = None
    ) -> FailureType:
        """Analiza el tipo de fallo."""
        error_lower = error_message.lower()

        if 'timeout' in error_lower or 'timed out' in error_lower:
            return FailureType.TIMEOUT
        elif any(x in error_lower for x in ['network', 'connection', 'dns', 'refused']):
            return FailureType.NETWORK_ERROR
        elif any(x in error_lower for x in ['auth', 'unauthorized', 'token', 'credential']):
            return FailureType.AUTH_FAILED
        elif any(x in error_lower for x in ['500', '502', '503', 'server', 'internal']):
            return FailureType.SERVER_ERROR

        return FailureType.UNKNOWN

    def create_recovery_plan(
        self,
        failure_type: FailureType,
        session_state: Optional[SessionState] = None,
        error_count: int = 0
    ) -> RecoveryPlan:
        """Crea plan de recuperación basado en tipo de fallo."""
        warnings = []

        if error_count >= self.config.max_retries:
            warnings.append(f"Already attempted {error_count} retries")
            if self.config.require_manual_after_retries:
                return self._create_manual_plan(failure_type, warnings)

        steps = []
        estimated_time = 0

        if failure_type == FailureType.NETWORK_ERROR:
            steps.extend([
                RecoveryStep(1, RecoveryAction.RETRY, "Retry connection", 5),
                RecoveryStep(2, RecoveryAction.SWITCH_PROXY, "Switch to backup proxy", 10),
                RecoveryStep(3, RecoveryAction.RESET, "Reset network adapter", 30),
            ])
            estimated_time = 45

        elif failure_type == FailureType.TIMEOUT:
            steps.extend([
                RecoveryStep(1, RecoveryAction.RETRY, "Retry with longer timeout", 15),
                RecoveryStep(2, RecoveryAction.RECONNECT, "Force reconnect", 20),
                RecoveryStep(3, RecoveryAction.SWITCH_PROXY, "Try different proxy", 10),
            ])
            estimated_time = 45

        elif failure_type == FailureType.AUTH_FAILED:
            steps.extend([
                RecoveryStep(1, RecoveryAction.RESET, "Reset authentication tokens", 5),
                RecoveryStep(2, RecoveryAction.RECONNECT, "Re-authenticate", 15),
                RecoveryStep(3, RecoveryAction.MANUAL_INTERVENTION, "Update credentials manually", 60),
            ])
            estimated_time = 80

        elif failure_type == FailureType.SERVER_ERROR:
            steps.extend([
                RecoveryStep(1, RecoveryAction.RETRY, "Wait and retry", 30),
                RecoveryStep(2, RecoveryAction.RETRY, "Retry after delay", 60),
                RecoveryStep(3, RecoveryAction.SWITCH_PROXY, "Try different server", 10),
            ])
            estimated_time = 100

        else:
            steps.extend([
                RecoveryStep(1, RecoveryAction.RETRY, "Generic retry", 10),
                RecoveryStep(2, RecoveryAction.RECONNECT, "Full reconnect", 30),
                RecoveryStep(3, RecoveryAction.MANUAL_INTERVENTION, "Manual inspection required", 120),
            ])
            estimated_time = 160

        success_prob = self._calculate_success_probability(failure_type, error_count)

        return RecoveryPlan(
            failure_type=failure_type,
            steps=steps,
            estimated_total_time_seconds=estimated_time,
            success_probability=success_prob,
            warnings=warnings
        )

    def _create_manual_plan(self, failure_type: FailureType, warnings: List[str]) -> RecoveryPlan:
        """Crea plan que requiere intervención manual."""
        return RecoveryPlan(
            failure_type=failure_type,
            steps=[
                RecoveryStep(1, RecoveryAction.MANUAL_INTERVENTION, "Manual intervention required", 0),
            ],
            estimated_total_time_seconds=0,
            success_probability=0.0,
            warnings=warnings + ["Max retries exceeded - manual check needed"]
        )

    def _calculate_success_probability(self, failure_type: FailureType, error_count: int) -> float:
        """Calcula probabilidad de éxito del recovery."""
        base_probs = {
            FailureType.NETWORK_ERROR: 0.85,
            FailureType.TIMEOUT: 0.80,
            FailureType.AUTH_FAILED: 0.70,
            FailureType.SERVER_ERROR: 0.75,
            FailureType.UNKNOWN: 0.60
        }

        base = base_probs.get(failure_type, 0.5)
        error_penalty = error_count * 0.1

        return max(0.1, base - error_penalty)

    def get_next_action(self, plan: RecoveryPlan, current_step: int) -> Optional[RecoveryStep]:
        """Obtiene siguiente acción del plan."""
        next_step_num = current_step + 1

        for step in plan.steps:
            if step.step_number == next_step_num:
                return step

        return None

    def log_recovery_attempt(self, plan: RecoveryPlan, success: bool):
        """Registra intento de recuperación."""
        self._recovery_history.append({
            'timestamp': datetime.now(),
            'failure_type': plan.failure_type.value,
            'success': success,
            'steps_count': len(plan.steps)
        })

    def get_success_rate(self) -> float:
        """Obtiene tasa de éxito de recuperaciones."""
        if not self._recovery_history:
            return 0.0

        successes = sum(1 for r in self._recovery_history if r.get('success', False))
        return successes / len(self._recovery_history)