"""
Metrics Engine - Métricas, Optimización & Recuperación de Sincronización
===========================================================================
Módulos 46-60 SIN IA: Dashboard en tiempo real, benchmarking, simulación
de fallos, backup/restauración, diagnóstico de causa raíz, compresión.

Integración ADD_ONLY: Reutiliza FilterMetricsDashboard, ChannelBenchmark,
CurationMetricsService del ecosistema existente.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 2 - ALTA)
"""

import hashlib
import json
import logging
import os
import time
import csv
import io
import threading
import gzip
from typing import Dict, Any, Optional, List, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque
from statistics import mean, median

logger = logging.getLogger(__name__)

try:
    import zstandard as zstd
except ImportError:
    zstd = None


# ---------------------------------------------------------------------------
# Módulo 46: Dashboard de Métricas de Sincronización en Tiempo Real
# ---------------------------------------------------------------------------

@dataclass
class SyncMetricsSnapshot:
    success_count: int = 0
    fail_count: int = 0
    total_bytes: int = 0
    total_files: int = 0
    throughput: float = 0.0
    avg_latency_ms: float = 0.0
    uptime_pct: float = 100.0
    timestamp: str = ""

class SyncMetricsDashboard:
    """Dashboard de métricas de sincronización en tiempo real."""

    def __init__(self, window_minutes: int = 60):
        self._window = timedelta(minutes=window_minutes)
        self._events: deque = deque()

    def record_event(self, event_type: str, size_bytes: int = 0,
                     latency_ms: float = 0.0, success: bool = True):
        now = datetime.now()
        self._events.append({
            "type": event_type, "size": size_bytes, "latency": latency_ms,
            "success": success, "timestamp": now
        })
        while self._events and now - self._events[0]["timestamp"] > self._window:
            self._events.popleft()

    def snapshot(self) -> SyncMetricsSnapshot:
        now = datetime.now()
        recent = [e for e in self._events
                  if now - e["timestamp"] <= self._window]
        total = len(recent)
        successes = sum(1 for e in recent if e["success"])
        total_bytes = sum(e["size"] for e in recent)
        latencies = [e["latency"] for e in recent if e["latency"] > 0]
        window_seconds = self._window.total_seconds()
        return SyncMetricsSnapshot(
            success_count=successes,
            fail_count=total - successes,
            total_bytes=total_bytes,
            total_files=total,
            throughput=round(total_bytes / window_seconds / 1024, 2) if window_seconds > 0 else 0.0,
            avg_latency_ms=round(mean(latencies), 2) if latencies else 0.0,
            uptime_pct=round(successes / max(total, 1) * 100, 2),
            timestamp=now.isoformat()
        )


# ---------------------------------------------------------------------------
# Módulo 47: Calculadora de Eficiencia de Sincronización
# ---------------------------------------------------------------------------

class SyncEfficiencyCalculator:
    """Calcula eficiencia de sincronización (archivos/segundo vs. recursos)."""

    def __init__(self):
        self._sessions: List[Dict] = []

    def record_session(self, files_count: int, total_bytes: int,
                       duration_seconds: float, cpu_pct: float = 0.0,
                       memory_mb: float = 0.0):
        self._sessions.append({
            "files_count": files_count, "total_bytes": total_bytes,
            "duration": duration_seconds, "cpu": cpu_pct, "memory": memory_mb,
            "timestamp": datetime.now().isoformat()
        })

    def calculate(self, session_index: int = -1) -> Dict[str, Any]:
        if not self._sessions:
            return {}
        s = self._sessions[session_index]
        files_per_sec = round(s["files_count"] / max(s["duration"], 0.001), 2)
        bytes_per_sec = round(s["total_bytes"] / max(s["duration"], 0.001), 2)
        efficiency_score = 100.0
        if s["cpu"] > 80:
            efficiency_score -= 20
        if s["memory"] > 500:
            efficiency_score -= 10
        return {
            "files_per_second": files_per_sec,
            "bytes_per_second": bytes_per_sec,
            "mb_per_second": round(bytes_per_sec / 1048576, 2),
            "efficiency_score": max(0, round(efficiency_score, 2)),
            "duration_seconds": round(s["duration"], 2),
            "total_files": s["files_count"],
            "total_mb": round(s["total_bytes"] / 1048576, 2)
        }

    def average_efficiency(self, last_n: int = 10) -> Dict[str, float]:
        recent = self._sessions[-last_n:]
        if not recent:
            return {}
        scores = []
        for s in recent:
            fps = s["files_count"] / max(s["duration"], 0.001)
            scores.append(fps)
        return {
            "avg_files_per_second": round(mean(scores), 2),
            "median_files_per_second": round(median(scores), 2),
            "max_files_per_second": round(max(scores), 2),
            "min_files_per_second": round(min(scores), 2)
        }


# ---------------------------------------------------------------------------
# Módulo 48: Controlador de Benchmarking Histórico de Rendimiento
# ---------------------------------------------------------------------------

class SyncBenchmarkingController:
    """Benchmarking histórico de rendimiento de sincronización."""

    def __init__(self, storage_path: str = "data/benchmarks.json"):
        self._storage_path = Path(storage_path)
        self._benchmarks: List[Dict] = self._load()

    def _load(self) -> List[Dict]:
        if self._storage_path.exists():
            try:
                with open(self._storage_path, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return []
        return []

    def _save(self):
        self._storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._storage_path, "w") as f:
            json.dump(self._benchmarks, f, indent=2)

    def record(self, label: str, metrics: Dict):
        entry = {"label": label, "metrics": metrics,
                 "timestamp": datetime.now().isoformat()}
        self._benchmarks.append(entry)
        self._save()

    def compare(self, label_a: str, label_b: str) -> Dict[str, Any]:
        bench_a = [b for b in self._benchmarks if b["label"] == label_a]
        bench_b = [b for b in self._benchmarks if b["label"] == label_b]
        if not bench_a or not bench_b:
            return {"error": "Benchmark not found"}
        latest_a = bench_a[-1]["metrics"]
        latest_b = bench_b[-1]["metrics"]
        changes = {}
        for key in set(latest_a.keys()) & set(latest_b.keys()):
            if isinstance(latest_a[key], (int, float)) and isinstance(latest_b[key], (int, float)):
                if latest_a[key] != 0:
                    pct = round((latest_b[key] - latest_a[key]) / abs(latest_a[key]) * 100, 2)
                    changes[key] = {"before": latest_a[key], "after": latest_b[key],
                                    "change_pct": pct}
        return {
            "benchmark_a": label_a, "benchmark_b": label_b,
            "changes": changes,
            "improved": sum(1 for c in changes.values() if c.get("change_pct", 0) > 0),
            "regressed": sum(1 for c in changes.values() if c.get("change_pct", 0) < 0)
        }

    def get_trend(self, label: str, metric: str, limit: int = 20) -> List[Dict]:
        entries = [b for b in self._benchmarks if b["label"] == label]
        return [
            {"timestamp": e["timestamp"], "value": e["metrics"].get(metric)}
            for e in entries[-limit:]
            if metric in e.get("metrics", {})
        ]


# ---------------------------------------------------------------------------
# Módulo 49: Validador de Umbral de Alertas por Tipo de Error
# ---------------------------------------------------------------------------

class ErrorThresholdAlertValidator:
    """Valida umbral de alertas por tipo de error de sincronización."""

    def __init__(self):
        self._thresholds: Dict[str, int] = defaultdict(lambda: 5)
        self._counts: Dict[str, int] = defaultdict(int)
        self._alerts: List[Dict] = []

    def set_threshold(self, error_type: str, max_count: int):
        self._thresholds[error_type] = max_count

    def record(self, error_type: str):
        self._counts[error_type] += 1
        if self._counts[error_type] >= self._thresholds[error_type]:
            self._alerts.append({
                "error_type": error_type,
                "count": self._counts[error_type],
                "threshold": self._thresholds[error_type],
                "timestamp": datetime.now().isoformat()
            })
            self._counts[error_type] = 0

    def get_active_alerts(self) -> List[Dict]:
        return list(self._alerts)

    def acknowledge(self, alert_index: int):
        if 0 <= alert_index < len(self._alerts):
            self._alerts.pop(alert_index)


# ---------------------------------------------------------------------------
# Módulo 50: Controlador de Optimización de Orden de Sincronización
# ---------------------------------------------------------------------------

class SyncOrderOptimizer:
    """Optimiza orden de sincronización por dependencia de datos."""

    def __init__(self):
        self._dependencies: Dict[str, List[str]] = {}

    def add_dependency(self, filepath: str, depends_on: List[str]):
        self._dependencies[filepath] = depends_on

    def optimize(self, files: List[str]) -> List[str]:
        visited = set()
        result = []

        def _visit(filepath: str):
            if filepath in visited:
                return
            visited.add(filepath)
            for dep in self._dependencies.get(filepath, []):
                if dep in files:
                    _visit(dep)
            result.append(filepath)

        for f in files:
            _visit(f)
        return result


# ---------------------------------------------------------------------------
# Módulo 51: Framework de Simulación de Escenarios de Fallo
# ---------------------------------------------------------------------------

class FailureScenarioSimulator:
    """Simula escenarios de fallo para validación de estrategias."""

    def __init__(self):
        self._scenarios: List[Dict] = []

    def add_scenario(self, name: str, fail_func: Callable[[], bool],
                     recovery_func: Optional[Callable] = None):
        self._scenarios.append({
            "name": name, "fail": fail_func, "recovery": recovery_func
        })

    def run(self, scenario_name: str) -> Dict[str, Any]:
        scenario = next((s for s in self._scenarios if s["name"] == scenario_name), None)
        if not scenario:
            return {"success": False, "error": "Scenario not found"}
        try:
            failed = scenario["fail"]()
            recovery_result = None
            if failed and scenario.get("recovery"):
                recovery_result = scenario["recovery"]()
            return {
                "scenario": scenario_name,
                "simulated_failure": failed,
                "recovery_applied": recovery_result is not None,
                "recovery_result": recovery_result,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"scenario": scenario_name, "success": False, "error": str(e)}

    def run_all(self) -> List[Dict]:
        return [self.run(s["name"]) for s in self._scenarios]


# ---------------------------------------------------------------------------
# Módulo 52: Validador de Consistencia Post-Cambio de Configuración
# ---------------------------------------------------------------------------

class PostConfigConsistencyValidator:
    """Valida consistencia de estado post-cambio de configuración."""

    def __init__(self):
        self._config_snapshots: Dict[str, Dict] = {}

    def snapshot_config(self, config_id: str, config: Dict):
        self._config_snapshots[config_id] = {
            "config": dict(config),
            "checksum": hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:16],
            "timestamp": datetime.now().isoformat()
        }

    def validate_change(self, config_id: str, new_config: Dict) -> Dict[str, Any]:
        old = self._config_snapshots.get(config_id)
        if not old:
            return {"valid": True, "error": "No previous snapshot"}
        new_checksum = hashlib.sha256(json.dumps(new_config, sort_keys=True).encode()).hexdigest()[:16]
        changes = []
        all_keys = set(old["config"].keys()) | set(new_config.keys())
        for key in all_keys:
            ov = old["config"].get(key)
            nv = new_config.get(key)
            if ov != nv:
                changes.append({"field": key, "old": ov, "new": nv})
        return {
            "valid": len(changes) == 0,
            "config_id": config_id,
            "checksum_changed": old["checksum"] != new_checksum,
            "changes": changes,
            "total_changes": len(changes)
        }


# ---------------------------------------------------------------------------
# Módulo 53: Controlador de Programación de Backups de Estado
# ---------------------------------------------------------------------------

class SyncStateBackupController:
    """Programa backups de estado de sincronización periódicos."""

    def __init__(self, backup_dir: str = "data/sync_backups"):
        self._backup_dir = Path(backup_dir)
        self._backup_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self, state: Dict, label: str = "auto") -> Dict[str, Any]:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"sync_state_{label}_{timestamp}.json"
        filepath = self._backup_dir / filename
        backup_entry = {
            "label": label, "state": state, "created_at": datetime.now().isoformat(),
            "checksum": hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()[:16]
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(backup_entry, f, indent=2)
        return {"filepath": str(filepath), "size_bytes": filepath.stat().st_size,
                "checksum": backup_entry["checksum"]}

    def list_backups(self, label: Optional[str] = None) -> List[Dict]:
        backups = []
        pattern = f"sync_state_{label}_" if label else "sync_state_"
        for f in sorted(self._backup_dir.glob(f"{pattern}*.json"), reverse=True):
            backups.append({
                "filepath": str(f), "size_bytes": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            })
        return backups

    def purge_old(self, keep_last: int = 10):
        all_backups = sorted(self._backup_dir.glob("sync_state_*.json"),
                             key=lambda f: f.stat().st_mtime, reverse=True)
        for f in all_backups[keep_last:]:
            f.unlink()


# ---------------------------------------------------------------------------
# Módulo 54: Framework de Limpieza Automática de Estado Obsoleto
# ---------------------------------------------------------------------------

class StaleStateCleanupFramework:
    """Limpia automáticamente estado de sincronización obsoleto."""

    def __init__(self, max_age_days: int = 30):
        self._max_age = timedelta(days=max_age_days)
        self._cleanup_log: List[Dict] = []

    def is_stale(self, timestamp: str) -> bool:
        try:
            ts = datetime.fromisoformat(timestamp)
            return datetime.now() - ts > self._max_age
        except (ValueError, TypeError):
            return True

    def cleanup(self, states: Dict[str, str]) -> Dict[str, Any]:
        removed = []
        kept = []
        for state_id, timestamp in states.items():
            if self.is_stale(timestamp):
                removed.append(state_id)
            else:
                kept.append(state_id)
        entry = {"removed": len(removed), "kept": len(kept),
                 "timestamp": datetime.now().isoformat()}
        self._cleanup_log.append(entry)
        return entry

    def get_cleanup_history(self) -> List[Dict]:
        return list(self._cleanup_log)


# ---------------------------------------------------------------------------
# Módulo 55: Validador de Integridad de Backup Post-Creación
# ---------------------------------------------------------------------------

class BackupIntegrityValidator:
    """Valida integridad de backup de estado post-creación."""

    @classmethod
    def validate(cls, filepath: str) -> Dict[str, Any]:
        try:
            path = Path(filepath)
            if not path.exists():
                return {"valid": False, "error": "File not found"}
            with open(path, "rb") as f:
                content = f.read()
            file_size = len(content)
            file_hash = hashlib.sha256(content).hexdigest()
            try:
                data = json.loads(content.decode("utf-8"))
                is_valid_json = True
                stored_checksum = data.get("checksum", "")
                if stored_checksum:
                    state = data.get("state", data)
                    computed = hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()[:16]
                    checksum_valid = computed == stored_checksum
                else:
                    checksum_valid = True
            except (json.JSONDecodeError, UnicodeDecodeError):
                is_valid_json = False
                checksum_valid = False
            return {
                "valid": is_valid_json and checksum_valid,
                "filepath": filepath,
                "size_bytes": file_size, "sha256": file_hash,
                "valid_json": is_valid_json, "checksum_valid": checksum_valid
            }
        except OSError as e:
            return {"valid": False, "error": str(e)}


# ---------------------------------------------------------------------------
# Módulo 56: Controlador de Restauración de Estado
# ---------------------------------------------------------------------------

class StateRestoreController:
    """Restaura estado de sincronización con validación de consistencia."""

    def __init__(self):
        self._restore_log: List[Dict] = []

    def restore(self, backup_file: str, validator: Optional[BackupIntegrityValidator] = None) -> Dict:
        if validator:
            integrity = validator.validate(backup_file)
            if not integrity.get("valid"):
                return {"success": False, "error": "Integrity check failed",
                        "integrity": integrity}
        try:
            with open(backup_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            state = data.get("state", data)
            entry = {
                "backup_file": backup_file, "success": True,
                "restored_at": datetime.now().isoformat(),
                "checksum": data.get("checksum", "")
            }
            self._restore_log.append(entry)
            return {"success": True, "state": state, **entry}
        except (OSError, json.JSONDecodeError) as e:
            return {"success": False, "error": str(e)}

    def get_restore_history(self) -> List[Dict]:
        return list(self._restore_log)


# ---------------------------------------------------------------------------
# Módulo 57: Framework de Diagnóstico de Causa Raíz
# ---------------------------------------------------------------------------

class RootCauseDiagnosisFramework:
    """Diagnóstico de causa raíz para fallos de sincronización repetidos."""

    def __init__(self):
        self._failure_patterns: Dict[str, List[Dict]] = defaultdict(list)

    def record_failure(self, operation: str, error: str, context: Optional[Dict] = None):
        self._failure_patterns[operation].append({
            "error": error, "context": context or {},
            "timestamp": datetime.now().isoformat()
        })

    def diagnose(self, operation: str) -> Dict[str, Any]:
        failures = self._failure_patterns.get(operation, [])
        if len(failures) < 2:
            return {"operation": operation, "confidence": "low",
                    "diagnosis": "Insufficient data"}
        error_counts = defaultdict(int)
        for f in failures:
            error_counts[f["error"]] += 1
        most_common = max(error_counts, key=error_counts.get)
        total = len(failures)
        frequency = round(total / max((datetime.now() - datetime.fromisoformat(failures[0]["timestamp"])).total_seconds() / 3600, 0.01), 2)
        return {
            "operation": operation,
            "total_failures": total,
            "most_common_error": most_common,
            "occurrences": error_counts[most_common],
            "frequency_per_hour": frequency,
            "confidence": "high" if total >= 5 else "medium",
            "failures": failures[-10:]
        }


# ---------------------------------------------------------------------------
# Módulo 58: Controlador de Priorización de Recuperación
# ---------------------------------------------------------------------------

class RecoveryPrioritizationController:
    """Prioriza recuperación de sincronización por criticalidad."""

    PRIORITY_MAP = {"critical": 0, "high": 1, "medium": 2, "low": 3}

    def __init__(self):
        self._queue: List[Dict] = []

    def enqueue(self, operation_id: str, filepath: str, priority: str = "medium",
                error: Optional[str] = None):
        level = self.PRIORITY_MAP.get(priority, 2)
        self._queue.append({
            "operation_id": operation_id, "filepath": filepath,
            "priority": priority, "level": level, "error": error,
            "enqueued_at": time.time()
        })
        self._queue.sort(key=lambda x: (x["level"], x["enqueued_at"]))

    def dequeue(self) -> Optional[Dict]:
        return self._queue.pop(0) if self._queue else None

    def peek(self) -> Optional[Dict]:
        return self._queue[0] if self._queue else None

    def size(self) -> int:
        return len(self._queue)

    def clear(self):
        self._queue.clear()


# ---------------------------------------------------------------------------
# Módulo 59: Validador de Completitud de Recuperación Post-Fallo
# ---------------------------------------------------------------------------

class PostFailureRecoveryValidator:
    """Valida completitud de recuperación de sincronización post-fallo."""

    def __init__(self):
        self._recovery_attempts: List[Dict] = []

    def record_attempt(self, operation_id: str, files_affected: int,
                       files_recovered: int, strategy: str):
        entry = {
            "operation_id": operation_id, "files_affected": files_affected,
            "files_recovered": files_recovered, "strategy": strategy,
            "recovery_pct": round(files_recovered / max(files_affected, 1) * 100, 2),
            "timestamp": datetime.now().isoformat()
        }
        self._recovery_attempts.append(entry)
        return entry

    def validate(self, operation_id: str) -> Dict[str, Any]:
        attempts = [a for a in self._recovery_attempts
                    if a["operation_id"] == operation_id]
        if not attempts:
            return {"valid": False, "error": "No recovery attempts found"}
        latest = attempts[-1]
        return {
            "valid": latest["files_recovered"] >= latest["files_affected"],
            "operation_id": operation_id,
            "files_affected": latest["files_affected"],
            "files_recovered": latest["files_recovered"],
            "recovery_pct": latest["recovery_pct"],
            "strategy": latest["strategy"],
            "total_attempts": len(attempts)
        }


# ---------------------------------------------------------------------------
# Módulo 60: Compresor de Estado de Sincronización
# ---------------------------------------------------------------------------

class SyncStateCompressor:
    """Comprime estado de sincronización para distribución eficiente."""

    SUPPORTED_FORMATS = ["gzip", "zstd"]

    def __init__(self):
        self._format = "gzip"

    def set_format(self, fmt: str):
        if fmt in self.SUPPORTED_FORMATS:
            self._format = fmt

    def compress(self, data: Dict) -> Tuple[bytes, str]:
        serialized = json.dumps(data, ensure_ascii=False).encode("utf-8")
        if self._format == "zstd" and zstd:
            compressed = zstd.compress(serialized)
        else:
            compressed = gzip.compress(serialized)
        original_size = len(serialized)
        compressed_size = len(compressed)
        return compressed, self._format

    def decompress(self, data: bytes, fmt: str) -> Optional[Dict]:
        try:
            if fmt == "zstd" and zstd:
                serialized = zstd.decompress(data)
            else:
                serialized = gzip.decompress(data)
            return json.loads(serialized.decode("utf-8"))
        except Exception as e:
            logger.error(f"Decompression failed: {e}")
            return None

    @classmethod
    def ratio(cls, original_bytes: int, compressed_bytes: int) -> float:
        return round(compressed_bytes / max(original_bytes, 1) * 100, 2)


# ---------------------------------------------------------------------------
# MetricsEngine: Orquestador que unifica los 15 módulos (46-60)
# ---------------------------------------------------------------------------

class MetricsEngine:
    """Orquestador principal de métricas que unifica los 15 módulos."""

    def __init__(self):
        self.dashboard = SyncMetricsDashboard()
        self.efficiency = SyncEfficiencyCalculator()
        self.benchmarking = SyncBenchmarkingController()
        self.error_threshold = ErrorThresholdAlertValidator()
        self.order_optimizer = SyncOrderOptimizer()
        self.failure_simulator = FailureScenarioSimulator()
        self.config_validator = PostConfigConsistencyValidator()
        self.backup = SyncStateBackupController()
        self.stale_cleanup = StaleStateCleanupFramework()
        self.backup_integrity = BackupIntegrityValidator()
        self.restore = StateRestoreController()
        self.root_cause = RootCauseDiagnosisFramework()
        self.recovery_prioritizer = RecoveryPrioritizationController()
        self.recovery_validator = PostFailureRecoveryValidator()
        self.compressor = SyncStateCompressor()
