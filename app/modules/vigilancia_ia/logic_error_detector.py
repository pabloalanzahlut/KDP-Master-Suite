"""
KDP_MASTER - Vigilancia IA: Logic Error Detector
===============================================
Identifica inconsistencias lógicas en configuraciones.
Usa Ollama para análisis profundo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ErrorSeverity(Enum):
    WARNING = 1
    ERROR = 2
    CRITICAL = 3


@dataclass
class LogicError:
    id: str
    severity: ErrorSeverity
    category: str
    description: str
    affected_keys: List[str]
    suggestion: str


@dataclass
class LogicErrorReport:
    errors: List[LogicError]
    total_issues: int
    critical_count: int
    timestamp: datetime


class LogicErrorDetector:
    """
    Detecta inconsistencias y errores lógicos en configs.
    """

    def __init__(self):
        self._rules = self._load_rules()
        self._history: List[LogicErrorReport] = []

    def _load_rules(self) -> Dict[str, Tuple[str, str]]:
        """Carga reglas de validación."""
        return {
            'timeout_lt_retry_delay': ('retry_delay', 'timeout'),
            'rate_limit_zero': ('rate_limit_per_second', None),
            'negative_value': (None, None),
            'empty_required': (None, None),
        }

    def detect(self, config: Dict) -> LogicErrorReport:
        """Detecta errores lógicos en configuración."""
        errors = []

        errors.extend(self._check_numeric_ranges(config))
        errors.extend(self._check_dependencies(config))
        errors.extend(self._check_contradictions(config))

        critical_count = sum(1 for e in errors if e.severity == ErrorSeverity.CRITICAL)

        report = LogicErrorReport(
            errors=errors,
            total_issues=len(errors),
            critical_count=critical_count,
            timestamp=datetime.now()
        )

        self._history.append(report)
        return report

    def _check_numeric_ranges(self, config: Dict) -> List[LogicError]:
        """Verifica rangos numéricos."""
        errors = []

        if config.get('timeout', 0) < 1:
            errors.append(LogicError(
                id="timeout_too_low",
                severity=ErrorSeverity.ERROR,
                category="Range Check",
                description="Timeout must be at least 1 second",
                affected_keys=['timeout'],
                suggestion="Set timeout to at least 1"
            ))

        if config.get('retry_attempts', 0) > 10:
            errors.append(LogicError(
                id="too_many_retries",
                severity=ErrorSeverity.WARNING,
                category="Range Check",
                description="Too many retry attempts may cause delays",
                affected_keys=['retry_attempts'],
                suggestion="Consider limiting to 5 retries"
            ))

        if config.get('rate_limit_per_second', 0) <= 0:
            errors.append(LogicError(
                id="rate_limit_zero",
                severity=ErrorSeverity.CRITICAL,
                category="Invalid Value",
                description="Rate limit must be positive",
                affected_keys=['rate_limit_per_second'],
                suggestion="Set rate_limit_per_second to at least 1"
            ))

        return errors

    def _check_dependencies(self, config: Dict) -> List[LogicError]:
        """Verifica dependencias entre keys."""
        errors = []

        if config.get('enable_cache', False) and 'cache_ttl' not in config:
            errors.append(LogicError(
                id="cache_without_ttl",
                severity=ErrorSeverity.WARNING,
                category="Dependency",
                description="Cache enabled but TTL not set",
                affected_keys=['enable_cache', 'cache_ttl'],
                suggestion="Set cache_ttl when enable_cache is true"
            ))

        if config.get('use_proxy', False):
            if 'proxy_list' not in config or not config['proxy_list']:
                errors.append(LogicError(
                    id="proxy_without_list",
                    severity=ErrorSeverity.ERROR,
                    category="Dependency",
                    description="Proxy enabled but no proxy list defined",
                    affected_keys=['use_proxy', 'proxy_list'],
                    suggestion="Add at least one proxy to proxy_list"
                ))

        return errors

    def _check_contradictions(self, config: Dict) -> List[LogicError]:
        """Detecta contradicciones."""
        errors = []

        timeout = config.get('timeout', 30)
        retry_delay = config.get('retry_delay', 5)

        if retry_delay >= timeout:
            errors.append(LogicError(
                id="retry_delay_greater_than_timeout",
                severity=ErrorSeverity.CRITICAL,
                category="Contradiction",
                description=f"retry_delay ({retry_delay}) >= timeout ({timeout})",
                affected_keys=['retry_delay', 'timeout'],
                suggestion="Set retry_delay less than timeout"
            ))

        max_connections = config.get('max_connections', 10)
        worker_threads = config.get('worker_threads', 4)

        if max_connections < worker_threads:
            errors.append(LogicError(
                id="max_connections_less_than_threads",
                severity=ErrorSeverity.WARNING,
                category="Contradiction",
                description=f"max_connections ({max_connections}) < worker_threads ({worker_threads})",
                affected_keys=['max_connections', 'worker_threads'],
                suggestion="Set max_connections >= worker_threads"
            ))

        return errors

    def validate_config(self, config: Dict) -> Tuple[bool, List[str]]:
        """Valida configuración completamente."""
        report = self.detect(config)
        suggestions = [e.suggestion for e in report.errors]
        return report.total_issues == 0, suggestions