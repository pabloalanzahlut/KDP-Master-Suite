"""
Error Handler Engine - Clasificación & Recuperación Inteligente de Errores
============================================================================
Módulos 16-30 SIN IA: Clasificación determinista de errores, recuperación
automática, escalamiento, cuarentena, PII redaction, búsqueda forense.

Integración ADD_ONLY: Reutiliza core/errors.py, error_mapper.py,
yt_dlp_errors.py, retry_decorator.py del ecosistema existente.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 1 - CRÍTICO)
"""

import hashlib
import json
import logging
import os
import re
import time
import csv
import io
import traceback
import threading
from typing import Dict, Any, Optional, List, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

# Reutilización de módulos existentes del proyecto
try:
    from app.core.errors import KDPError, ErrorRegistry
except ImportError:
    KDPError = Exception
    ErrorRegistry = None

try:
    from app.services.error_mapper import ErrorMapper
except ImportError:
    ErrorMapper = None

try:
    from app.services.retry_decorator import retry
except ImportError:
    def retry(func): return func


# ---------------------------------------------------------------------------
# Módulo 16: Clasificador de Errores por Tipo Determinista
# ---------------------------------------------------------------------------

class ErrorCategory:
    IO = "IO"
    NETWORK = "Network"
    VALIDATION = "Validation"
    LOGIC = "Logic"
    UNKNOWN = "Unknown"

ERROR_PATTERNS = {
    ErrorCategory.IO: [r'Permission denied', r'FileNotFoundError', r'OSError',
                       r'IOError', r'disk full', r'No space left', r'File exists',
                       r'Errno \d+', r'cannot open file', r'read-only',
                       r'No such file or directory', r'Is a directory'],
    ErrorCategory.NETWORK: [r'ConnectionError', r'TimeoutError',
                            r'Connection refused', r'Network is unreachable',
                            r'Name or service not known', r'SERVICE UNAVAILABLE',
                            r'429', r'Too Many Requests', r'HTTP \d{3}',
                            r'socket error', r'urlopen error', r'DNS lookup',
                            r'connection refused', r'connect timed out'],
    ErrorCategory.VALIDATION: [r'ValidationError', r'Invalid', r'ValueError',
                               r'TypeError', r'KeyError', r'AttributeError',
                               r'IndexError', r'SchemaError', r'malformed',
                               r'invalid syntax', r'JSONDecodeError'],
    ErrorCategory.LOGIC: [r'AssertionError', r'RuntimeError', r'RecursionError',
                          r'StopIteration', r'BufferError', r'ReferenceError',
                          r'NameError', r'UnboundLocalError', r'LogicError'],
}

class DeterministicErrorClassifier:
    """Clasifica errores por tipo determinista (IO/Network/Validation/Logic/Unknown)."""

    @classmethod
    def classify(cls, error: Exception) -> str:
        error_str = f"{type(error).__name__}: {str(error)}"
        for category, patterns in ERROR_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, error_str, re.IGNORECASE):
                    return category
        return ErrorCategory.UNKNOWN

    @classmethod
    def classify_str(cls, error_message: str) -> str:
        for category, patterns in ERROR_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, error_message, re.IGNORECASE):
                    return category
        return ErrorCategory.UNKNOWN


# ---------------------------------------------------------------------------
# Módulo 17: Controlador de Recuperación Automática por Tipo de Error
# ---------------------------------------------------------------------------

class AutoRecoveryController:
    """Recuperación automática por tipo de error (Retry/Skip/Rollback/Alert)."""

    STRATEGIES = {
        ErrorCategory.IO: "retry",
        ErrorCategory.NETWORK: "retry",
        ErrorCategory.VALIDATION: "skip",
        ErrorCategory.LOGIC: "rollback",
        ErrorCategory.UNKNOWN: "alert",
    }

    def __init__(self):
        self._custom_strategies: Dict[str, str] = {}

    def set_strategy(self, category: str, strategy: str):
        self._custom_strategies[category] = strategy

    def get_strategy(self, category: str) -> str:
        return self._custom_strategies.get(category, self.STRATEGIES.get(category, "alert"))

    def recover(self, error: Exception, context: Optional[Dict] = None) -> Dict[str, Any]:
        category = DeterministicErrorClassifier.classify(error)
        strategy = self.get_strategy(category)
        return {
            "category": category, "strategy": strategy,
            "error": str(error), "error_type": type(error).__name__,
            "context": context or {}, "timestamp": datetime.now().isoformat()
        }


# ---------------------------------------------------------------------------
# Módulo 18: Framework de Escalamiento de Errores Críticos
# ---------------------------------------------------------------------------

class CriticalErrorEscalationFramework:
    """Escala errores críticos a notificaciones de usuario."""

    def __init__(self):
        self._handlers: List[Callable] = []
        self._escalation_log: List[Dict] = []

    def add_handler(self, handler: Callable[[Dict], None]):
        self._handlers.append(handler)

    def escalate(self, error: Exception, context: Optional[Dict] = None) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "error": str(error),
            "error_type": type(error).__name__,
            "traceback": traceback.format_exc(),
            "context": context or {},
            "escalated": False
        }
        for handler in self._handlers:
            try:
                handler(entry)
                entry["escalated"] = True
            except Exception as e:
                logger.error(f"Escalation handler failed: {e}")
        self._escalation_log.append(entry)
        return entry

    def get_pending_escalations(self) -> List[Dict]:
        return [e for e in self._escalation_log if not e.get("acknowledged")]


# ---------------------------------------------------------------------------
# Módulo 19: Validador de Reintentos Máximos por Tipo de Operación
# ---------------------------------------------------------------------------

class MaxRetryValidator:
    """Valida reintentos máximos por tipo de operación de sincronización."""

    DEFAULTS = {
        "download": 3, "sync": 5, "validation": 2, "export": 3, "backup": 3
    }

    def __init__(self):
        self._limits: Dict[str, int] = dict(self.DEFAULTS)
        self._counts: Dict[str, int] = defaultdict(int)

    def set_limit(self, operation_type: str, max_retries: int):
        self._limits[operation_type] = max_retries

    def can_retry(self, operation_type: str) -> bool:
        limit = self._limits.get(operation_type, 3)
        current = self._counts.get(operation_type, 0)
        return current < limit

    def increment(self, operation_type: str):
        self._counts[operation_type] += 1

    def reset(self, operation_type: str):
        self._counts[operation_type] = 0

    def get_status(self, operation_type: str) -> Dict:
        current = self._counts.get(operation_type, 0)
        limit = self._limits.get(operation_type, 3)
        return {
            "operation_type": operation_type,
            "attempts": current,
            "max": limit,
            "remaining": max(0, limit - current),
            "exhausted": current >= limit
        }


# ---------------------------------------------------------------------------
# Módulo 20: Controlador de Cuarentena de Archivos con Errores No Recuperables
# ---------------------------------------------------------------------------

class ErrorQuarantineController:
    """Pone en cuarentena archivos con errores no recuperables."""

    def __init__(self, quarantine_dir: str = "data/quarantine"):
        self._quarantine_dir = Path(quarantine_dir)
        self._quarantine_dir.mkdir(parents=True, exist_ok=True)
        self._quarantine_log: List[Dict] = []

    def quarantine(self, filepath: str, error: Exception, category: str) -> Dict[str, Any]:
        src = Path(filepath)
        if not src.exists():
            return {"success": False, "error": "File not found"}
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = self._quarantine_dir / f"{src.stem}_quarantined_{timestamp}{src.suffix}"
        report = self._quarantine_dir / f"{src.stem}_report_{timestamp}.json"
        quarantine_entry = {
            "original_path": str(src), "quarantine_path": str(dest),
            "error": str(error), "category": category,
            "timestamp": datetime.now().isoformat(),
            "traceback": traceback.format_exc()
        }
        try:
            src.rename(dest)
            with open(report, "w") as f:
                json.dump(quarantine_entry, f, indent=2)
            self._quarantine_log.append(quarantine_entry)
            return {"success": True, "quarantine_path": str(dest), "report": str(report)}
        except OSError as e:
            return {"success": False, "error": str(e)}

    def list_quarantined(self) -> List[Dict]:
        return list(self._quarantine_log)

    def release(self, quarantine_path: str, restore_path: str) -> bool:
        src = Path(quarantine_path)
        dest = Path(restore_path)
        if not src.exists():
            return False
        try:
            src.rename(dest)
            return True
        except OSError:
            return False


# ---------------------------------------------------------------------------
# Módulo 21: Framework de Generación de Reportes de Errores por Lote
# ---------------------------------------------------------------------------

class BatchErrorReportFramework:
    """Genera reportes de errores por lote de sincronización."""

    def __init__(self):
        self._batch_errors: Dict[str, List[Dict]] = defaultdict(list)

    def add_error(self, batch_id: str, filepath: str, error: Exception, category: str):
        self._batch_errors[batch_id].append({
            "filepath": filepath, "error": str(error),
            "error_type": type(error).__name__, "category": category,
            "timestamp": datetime.now().isoformat()
        })

    def generate_report(self, batch_id: str) -> Dict[str, Any]:
        errors = self._batch_errors.get(batch_id, [])
        categories = defaultdict(list)
        for err in errors:
            categories[err["category"]].append(err["filepath"])
        return {
            "batch_id": batch_id, "total_errors": len(errors),
            "by_category": {k: len(v) for k, v in categories.items()},
            "errors": errors,
            "generated_at": datetime.now().isoformat()
        }

    def export_csv(self, batch_id: str) -> str:
        errors = self._batch_errors.get(batch_id, [])
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Timestamp", "File", "Error Type", "Category", "Message"])
        for err in errors:
            writer.writerow([
                err["timestamp"], err["filepath"], err["error_type"],
                err["category"], err["error"]
            ])
        return output.getvalue()

    def clear_batch(self, batch_id: str):
        self._batch_errors.pop(batch_id, None)


# ---------------------------------------------------------------------------
# Módulo 22: Validador de Consistencia de Logs de Errores entre Sesiones
# ---------------------------------------------------------------------------

class ErrorLogConsistencyValidator:
    """Valida consistencia de logs de errores entre múltiples sesiones."""

    def __init__(self):
        self._session_logs: Dict[str, List[Dict]] = {}

    def register_session(self, session_id: str, errors: List[Dict]):
        self._session_logs[session_id] = errors

    def compare_sessions(self, session_a: str, session_b: str) -> Dict[str, Any]:
        logs_a = self._session_logs.get(session_a, [])
        logs_b = self._session_logs.get(session_b, [])
        errors_a = {(e.get("filepath", ""), e.get("error_type", "")) for e in logs_a}
        errors_b = {(e.get("filepath", ""), e.get("error_type", "")) for e in logs_b}
        only_in_a = errors_a - errors_b
        only_in_b = errors_b - errors_a
        common = errors_a & errors_b
        return {
            "session_a": session_a, "session_b": session_b,
            "errors_only_in_a": len(only_in_a), "errors_only_in_b": len(only_in_b),
            "common_errors": len(common),
            "consistent": len(only_in_a) == 0 and len(only_in_b) == 0
        }


# ---------------------------------------------------------------------------
# Módulo 23: Controlador de Agregación de Errores Similares
# ---------------------------------------------------------------------------

class SimilarErrorAggregator:
    """Agrega errores similares para reducción de ruido en alertas."""

    def __init__(self, window_minutes: int = 60):
        self._window = timedelta(minutes=window_minutes)
        self._error_window: deque = deque()

    def add(self, error: Dict):
        now = datetime.now()
        self._error_window.append({"timestamp": now, **error})
        while self._error_window and now - self._error_window[0]["timestamp"] > self._window:
            self._error_window.popleft()

    def get_aggregated(self) -> List[Dict]:
        groups = defaultdict(list)
        for err in self._error_window:
            key = (err.get("error_type", ""), err.get("category", ""))
            groups[key].append(err)
        return [
            {
                "error_type": etype, "category": cat,
                "count": len(errs),
                "first_seen": min(e["timestamp"] for e in errs).isoformat(),
                "last_seen": max(e["timestamp"] for e in errs).isoformat(),
                "sample_message": errs[0].get("error", "")
            }
            for (etype, cat), errs in groups.items()
        ]


# ---------------------------------------------------------------------------
# Módulo 24: Framework de Detección de Patrones de Errores Repetitivos
# ---------------------------------------------------------------------------

class RepetitiveErrorPatternDetector:
    """Detecta patrones de errores repetitivos basados en frecuencia."""

    def __init__(self, threshold: int = 5, window_minutes: int = 30):
        self._threshold = threshold
        self._window = timedelta(minutes=window_minutes)
        self._error_times: Dict[str, List[datetime]] = defaultdict(list)

    def record(self, error_key: str):
        now = datetime.now()
        self._error_times[error_key].append(now)
        self._error_times[error_key] = [
            t for t in self._error_times[error_key] if now - t <= self._window
        ]

    def detect_patterns(self) -> List[Dict]:
        patterns = []
        for error_key, times in self._error_times.items():
            if len(times) >= self._threshold:
                patterns.append({
                    "error_key": error_key,
                    "occurrences": len(times),
                    "frequency": f"{len(times) / (self._window.total_seconds() / 60):.1f}/min",
                    "first_seen": min(times).isoformat(),
                    "last_seen": max(times).isoformat()
                })
        return patterns


# ---------------------------------------------------------------------------
# Módulo 25: Validador de Completitud de Información de Error
# ---------------------------------------------------------------------------

class ErrorInfoCompletenessValidator:
    """Valida completitud de información de error para diagnóstico."""

    REQUIRED_FIELDS = ["error_type", "message", "timestamp", "filepath"]
    OPTIONAL_FIELDS = ["traceback", "context", "category", "line_number"]

    @classmethod
    def validate(cls, error_info: Dict) -> Dict[str, Any]:
        missing_required = [f for f in cls.REQUIRED_FIELDS if f not in error_info]
        missing_optional = [f for f in cls.OPTIONAL_FIELDS if f not in error_info]
        score = max(0, 100 - len(missing_required) * 25 - len(missing_optional) * 10)
        return {
            "complete": len(missing_required) == 0,
            "missing_required": missing_required,
            "missing_optional": missing_optional,
            "score": score,
            "has_traceback": "traceback" in error_info and bool(error_info["traceback"]),
            "has_context": "context" in error_info and bool(error_info["context"])
        }


# ---------------------------------------------------------------------------
# Módulo 26: Controlador de Enmascaramiento de Datos Sensibles en Logs
# ---------------------------------------------------------------------------

class PIIRedactionController:
    """Enmascara datos sensibles en logs de error (PII Redaction)."""

    PII_PATTERNS = [
        (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL_REDACTED]'),
        (r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE_REDACTED]'),
        (r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b', '[CC_REDACTED]'),
        (r'(?i)(api[_-]?key|apikey|secret|password|token)\s*[:=]\s*\S+',
         r'\1: [REDACTED]'),
        (r'\b[A-Za-z0-9]{20,}\b', '[TOKEN_REDACTED]'),
        (r'(?i)(bearer\s+)[A-Za-z0-9._-]+', r'\1[REDACTED]'),
    ]

    @classmethod
    def redact(cls, text: str) -> str:
        result = text
        for pattern, replacement in cls.PII_PATTERNS:
            result = re.sub(pattern, replacement, result)
        return result

    @classmethod
    def redact_error(cls, error: Exception) -> str:
        return cls.redact(str(error))

    @classmethod
    def redact_traceback(cls, tb: str) -> str:
        return cls.redact(tb)


# ---------------------------------------------------------------------------
# Módulo 27: Framework de Exportación de Logs de Errores para Auditoría
# ---------------------------------------------------------------------------

class ErrorLogExportFramework:
    """Exporta logs de errores para auditoría externa (CSV/JSON)."""

    def __init__(self):
        self._logs: List[Dict] = []

    def add_log(self, log_entry: Dict):
        self._logs.append(log_entry)

    def export_json(self, filepath: str) -> bool:
        try:
            safe_logs = [PIIRedactionController.redact(json.dumps(entry))
                         for entry in self._logs]
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump([json.loads(log) for log in safe_logs], f, indent=2, ensure_ascii=False)
            return True
        except OSError:
            return False

    def export_csv(self, filepath: str) -> bool:
        try:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                if not self._logs:
                    return False
                writer = csv.DictWriter(f, fieldnames=self._logs[0].keys())
                writer.writeheader()
                for entry in self._logs:
                    safe_entry = {k: PIIRedactionController.redact(str(v))
                                  for k, v in entry.items()}
                    writer.writerow(safe_entry)
            return True
        except OSError:
            return False


# ---------------------------------------------------------------------------
# Módulo 28: Validador de Retención de Logs de Errores
# ---------------------------------------------------------------------------

class ErrorLogRetentionValidator:
    """Valida retención de logs de errores con política temporal configurable."""

    def __init__(self, retention_days: int = 90):
        self._retention_days = retention_days
        self._policies: Dict[str, int] = {}

    def set_policy(self, log_type: str, days: int):
        self._policies[log_type] = days

    def get_retention_days(self, log_type: str = "default") -> int:
        return self._policies.get(log_type, self._retention_days)

    def should_purge(self, log_timestamp: str, log_type: str = "default") -> bool:
        try:
            log_date = datetime.fromisoformat(log_timestamp)
            age = datetime.now() - log_date
            return age.days > self.get_retention_days(log_type)
        except (ValueError, TypeError):
            return False

    def filter_expired(self, logs: List[Dict]) -> List[Dict]:
        return [log for log in logs
                if not self.should_purge(log.get("timestamp", ""), log.get("type", "default"))]


# ---------------------------------------------------------------------------
# Módulo 29: Controlador de Búsqueda Forense en Logs de Errores
# ---------------------------------------------------------------------------

class ForensicErrorLogSearchController:
    """Búsqueda forense en logs de errores (Full-Text por tipo/error/archivo)."""

    def __init__(self):
        self._index: Dict[str, List[int]] = defaultdict(list)
        self._logs: List[Dict] = []

    def index_logs(self, logs: List[Dict]):
        self._logs = logs
        self._index.clear()
        for i, log in enumerate(logs):
            text = json.dumps(log).lower()
            words = set(re.findall(r'\w+', text))
            for word in words:
                self._index[word].append(i)

    def search(self, query: str, field: Optional[str] = None) -> List[Dict]:
        query_lower = query.lower()
        if field:
            results = [log for log in self._logs
                       if query_lower in str(log.get(field, "")).lower()]
        else:
            query_words = set(re.findall(r'\w+', query_lower))
            if query_words:
                matching_indices = set()
                for word in query_words:
                    matching_indices.update(self._index.get(word, []))
                results = [self._logs[i] for i in sorted(matching_indices)]
            else:
                results = [log for log in self._logs
                           if query_lower in json.dumps(log).lower()]
        return [
            {**r, "_relevance": sum(1 for w in query_lower.split()
                                    if w in json.dumps(r).lower())}
            for r in results
        ]

    def search_by_type(self, error_type: str) -> List[Dict]:
        return [log for log in self._logs
                if log.get("error_type", "").lower() == error_type.lower()]

    def search_by_file(self, filepath: str) -> List[Dict]:
        return [log for log in self._logs
                if filepath.lower() in str(log.get("filepath", "")).lower()]


# ---------------------------------------------------------------------------
# Módulo 30: Framework de Comparación de Errores entre Versiones
# ---------------------------------------------------------------------------

class ErrorRegressionComparisonFramework:
    """Compara errores entre versiones para detección de regresión."""

    def __init__(self):
        self._version_logs: Dict[str, List[Dict]] = {}

    def register_version(self, version: str, logs: List[Dict]):
        self._version_logs[version] = logs

    def compare(self, version_a: str, version_b: str) -> Dict[str, Any]:
        logs_a = self._version_logs.get(version_a, [])
        logs_b = self._version_logs.get(version_b, [])
        types_a = defaultdict(int)
        types_b = defaultdict(int)
        for log in logs_a:
            types_a[log.get("error_type", "Unknown")] += 1
        for log in logs_b:
            types_b[log.get("error_type", "Unknown")] += 1
        new_errors = {k: v for k, v in types_b.items() if k not in types_a}
        resolved_errors = {k: v for k, v in types_a.items() if k not in types_b}
        regressions = {}
        for k in types_b:
            if k in types_a and types_b[k] > types_a[k] * 1.5:
                regressions[k] = {"before": types_a[k], "after": types_b[k], "increase_pct": round((types_b[k] - types_a[k]) / max(types_a[k], 1) * 100, 2)}
        return {
            "version_a": version_a, "version_b": version_b,
            "total_errors_a": len(logs_a), "total_errors_b": len(logs_b),
            "new_errors": new_errors, "resolved_errors": resolved_errors,
            "regressions": regressions,
            "has_regression": len(regressions) > 0
        }


# ---------------------------------------------------------------------------
# ErrorHandlerEngine: Orquestador que unifica los 15 módulos (16-30)
# ---------------------------------------------------------------------------

class ErrorHandlerEngine:
    """Orquestador principal de manejo de errores que unifica los 15 módulos."""

    def __init__(self):
        self.classifier = DeterministicErrorClassifier()
        self.recovery = AutoRecoveryController()
        self.escalation = CriticalErrorEscalationFramework()
        self.max_retry_validator = MaxRetryValidator()
        self.quarantine = ErrorQuarantineController()
        self.batch_reporter = BatchErrorReportFramework()
        self.log_consistency = ErrorLogConsistencyValidator()
        self.similar_aggregator = SimilarErrorAggregator()
        self.pattern_detector = RepetitiveErrorPatternDetector()
        self.completeness = ErrorInfoCompletenessValidator()
        self.pii_redactor = PIIRedactionController()
        self.log_exporter = ErrorLogExportFramework()
        self.retention = ErrorLogRetentionValidator()
        self.forensic_search = ForensicErrorLogSearchController()
        self.regression = ErrorRegressionComparisonFramework()

    def handle(self, error: Exception, context: Optional[Dict] = None) -> Dict[str, Any]:
        category = self.classifier.classify(error)
        recovery = self.recovery.recover(error, context)
        completeness = self.completeness.validate({
            "error_type": type(error).__name__,
            "message": str(error),
            "timestamp": datetime.now().isoformat(),
            "filepath": (context or {}).get("filepath", ""),
            "traceback": traceback.format_exc(),
            "context": context or {},
            "category": category
        })
        safe_message = self.pii_redactor.redact_error(error)
        self.similar_aggregator.add({
            "error_type": type(error).__name__,
            "category": category,
            "error": safe_message
        })
        self.pattern_detector.record(f"{category}:{type(error).__name__}")
        patterns = self.pattern_detector.detect_patterns()
        if recovery["strategy"] == "alert":
            self.escalation.escalate(error, context)
        return {
            "category": category,
            "strategy": recovery["strategy"],
            "safe_message": safe_message,
            "completeness": completeness,
            "patterns": patterns,
            "timestamp": datetime.now().isoformat()
        }
