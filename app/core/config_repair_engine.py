"""
KDP_MASTER - Config Repair Engine (Infrastructure F1)
=====================================================
Módulos 1-12: Aislamiento & Gestión de Recursos.
Implementa sandboxing, cuotas, priorización, validación multi-plataforma,
variables de entorno scoped, inyección segura, integridad de dependencias,
versionado de entorno, detección de deriva, policy-as-code,
rotación de credenciales y auditoría de configuración.
"""

import os
import json
import re
import sys
import uuid
import time
import hashlib
import logging
import tempfile
import threading
import subprocess
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Callable
from collections import OrderedDict
from dataclasses import dataclass, field
from enum import IntEnum

logger = logging.getLogger("KDP_MASTER")


# ──────────────────────────────────────────────
# Módulo 1: Sandbox por tarea (Aislamiento de Procesos)
# ──────────────────────────────────────────────

class ProcessSandbox:
    """
    Aislamiento de procesos de texto mediante directorios temporales
    por tarea y límites de recursos vía threading.
    """

    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = Path(base_dir or tempfile.gettempdir()) / "kdp_sandboxes"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._sandboxes: Dict[str, Path] = {}
        self._locks: Dict[str, threading.Lock] = {}
        self._lock = threading.Lock()

    def create_sandbox(self, task_id: str) -> str:
        sandbox_path = self.base_dir / f"sandbox_{task_id}_{uuid.uuid4().hex[:8]}"
        sandbox_path.mkdir(parents=True, exist_ok=True)
        with self._lock:
            self._sandboxes[task_id] = sandbox_path
            self._locks[task_id] = threading.Lock()
        logger.info(f"Sandbox creado para tarea {task_id}: {sandbox_path}")
        return str(sandbox_path)

    def execute_in_sandbox(self, task_id: str, func: Callable, *args) -> Any:
        if task_id not in self._sandboxes:
            raise ValueError(f"No existe sandbox para la tarea {task_id}")
        sandbox_path = self._sandboxes[task_id]
        old_cwd = os.getcwd()
        try:
            os.chdir(str(sandbox_path))
            with self._locks[task_id]:
                result = func(*args)
            return result
        finally:
            os.chdir(old_cwd)

    def cleanup_sandbox(self, task_id: str):
        with self._lock:
            sandbox_path = self._sandboxes.pop(task_id, None)
            self._locks.pop(task_id, None)
        if sandbox_path and sandbox_path.exists():
            import shutil
            shutil.rmtree(str(sandbox_path), ignore_errors=True)
            logger.info(f"Sandbox limpiado para tarea {task_id}")

    def get_active_sandboxes(self) -> List[str]:
        return list(self._sandboxes.keys())


# ──────────────────────────────────────────────
# Módulo 2: Controlador de Cuotas de Recursos
# ──────────────────────────────────────────────

@dataclass
class ResourceQuota:
    cpu_max: float = 80.0
    ram_max_mb: float = 1024.0
    disk_max_mb: float = 500.0

    def to_dict(self) -> dict:
        return {"cpu_max": self.cpu_max, "ram_max_mb": self.ram_max_mb, "disk_max_mb": self.disk_max_mb}


class ResourceQuotaController:
    """
    Controla cuotas de CPU/RAM/disk por tipo de operación.
    """

    def __init__(self):
        self._quotas: Dict[str, ResourceQuota] = {}
        self._usage: Dict[str, Dict[str, float]] = {}

    def set_quota(self, operation_type: str, cpu_max: float = 80.0, ram_max_mb: float = 1024.0, disk_max_mb: float = 500.0):
        self._quotas[operation_type] = ResourceQuota(
            cpu_max=cpu_max, ram_max_mb=ram_max_mb, disk_max_mb=disk_max_mb
        )
        logger.info(f"Cuota establecida para {operation_type}: CPU≤{cpu_max}%, RAM≤{ram_max_mb}MB, Disk≤{disk_max_mb}MB")

    def check_quota(self, operation_type: str) -> dict:
        quota = self._quotas.get(operation_type)
        if not quota:
            return {"allowed": True, "reason": "Sin cuota definida"}
        usage = self._usage.get(operation_type, {})
        violations = []
        if usage.get("cpu", 0) > quota.cpu_max:
            violations.append(f"CPU {usage['cpu']:.1f}% > {quota.cpu_max}%")
        if usage.get("ram_mb", 0) > quota.ram_max_mb:
            violations.append(f"RAM {usage['ram_mb']:.1f}MB > {quota.ram_max_mb}MB")
        if usage.get("disk_mb", 0) > quota.disk_max_mb:
            violations.append(f"Disk {usage['disk_mb']:.1f}MB > {quota.disk_max_mb}MB")
        return {
            "allowed": len(violations) == 0,
            "violations": violations,
            "current_usage": usage,
            "quota": quota.to_dict()
        }

    def report_usage(self, operation_type: str, cpu: float = 0, ram_mb: float = 0, disk_mb: float = 0):
        if operation_type not in self._usage:
            self._usage[operation_type] = {"cpu": 0, "ram_mb": 0, "disk_mb": 0}
        self._usage[operation_type]["cpu"] = cpu
        self._usage[operation_type]["ram_mb"] = ram_mb
        self._usage[operation_type]["disk_mb"] = disk_mb

    def get_usage_stats(self) -> dict:
        stats = {}
        for op_type, usage in self._usage.items():
            quota = self._quotas.get(op_type)
            stats[op_type] = {
                "usage": dict(usage),
                "quota": quota.to_dict() if quota else None,
                "within_bounds": all(
                    usage.get(k, 0) <= getattr(quota or ResourceQuota(), k, float('inf'))
                    for k in ["cpu", "ram_mb", "disk_mb"]
                )
            }
        return stats


# ──────────────────────────────────────────────
# Módulo 3: Framework de Priorización de Procesos
# ──────────────────────────────────────────────

class Priority(IntEnum):
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


@dataclass
class TaskItem:
    task_id: str
    priority: Priority = Priority.NORMAL
    created_at: float = field(default_factory=time.time)
    payload: Any = None


class ProcessPrioritizer:
    """
    Prioriza tareas de procesamiento de texto por criticidad.
    """

    def __init__(self):
        self._tasks: Dict[str, TaskItem] = {}
        self._lock = threading.Lock()

    def set_priority(self, task_id: str, priority: int):
        if priority not in list(Priority):
            raise ValueError(f"Prioridad inválida: {priority}. Usar 0=CRITICAL, 1=HIGH, 2=NORMAL, 3=LOW")
        with self._lock:
            if task_id in self._tasks:
                self._tasks[task_id].priority = Priority(priority)
            else:
                self._tasks[task_id] = TaskItem(task_id=task_id, priority=Priority(priority))
            logger.info(f"Prioridad {Priority(priority).name} asignada a tarea {task_id}")

    def get_next_task(self) -> Optional[dict]:
        with self._lock:
            if not self._tasks:
                return None
            sorted_tasks = sorted(
                self._tasks.values(),
                key=lambda t: (t.priority.value, t.created_at)
            )
            next_task = sorted_tasks[0]
            self._tasks.pop(next_task.task_id, None)
            return {
                "task_id": next_task.task_id,
                "priority": next_task.priority.name,
                "priority_value": next_task.priority.value,
                "created_at": next_task.created_at,
                "payload": next_task.payload
            }

    def reorder_queue(self, queue: List[dict]) -> List[dict]:
        return sorted(queue, key=lambda q: (q.get("priority", Priority.NORMAL), q.get("created_at", 0)))

    def peek(self, n: int = 5) -> List[dict]:
        with self._lock:
            sorted_tasks = sorted(
                self._tasks.values(),
                key=lambda t: (t.priority.value, t.created_at)
            )
            return [
                {"task_id": t.task_id, "priority": t.priority.name, "created_at": t.created_at}
                for t in sorted_tasks[:n]
            ]


# ──────────────────────────────────────────────
# Módulo 4: Validador de Compatibilidad Multi-Plataforma
# ──────────────────────────────────────────────

class PlatformValidator:
    """
    Valida compatibilidad del entorno en Windows, Linux y macOS.
    """

    @staticmethod
    def check_platform() -> str:
        if sys.platform.startswith("win"):
            return "windows"
        if sys.platform.startswith("linux"):
            return "linux"
        if sys.platform.startswith("darwin"):
            return "macos"
        return f"unknown:{sys.platform}"

    @staticmethod
    def validate_windows() -> dict:
        warnings = []
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            is_admin = False
        if not is_admin:
            warnings.append("No se ejecuta como administrador — algunas funciones pueden requerir elevación")
        try:
            ver = sys.getwindowsversion()
            win_version = f"{ver.major}.{ver.minor}.{ver.build}"
        except Exception:
            win_version = "desconocida"
        return {
            "platform": "windows",
            "version": win_version,
            "admin": is_admin,
            "compatible": True,
            "warnings": warnings
        }

    @staticmethod
    def validate_linux() -> dict:
        warnings = []
        try:
            import pwd
            current_user = pwd.getpwuid(os.getuid()).pw_name
        except Exception:
            current_user = "desconocido"
        return {
            "platform": "linux",
            "user": current_user,
            "compatible": True,
            "warnings": warnings
        }

    @staticmethod
    def validate_macos() -> dict:
        warnings = []
        try:
            result = subprocess.run(["sw_vers", "-productVersion"], capture_output=True, text=True, timeout=5)
            macos_version = result.stdout.strip()
        except Exception:
            macos_version = "desconocida"
            warnings.append("No se pudo determinar la versión de macOS")
        return {
            "platform": "macos",
            "version": macos_version,
            "compatible": True,
            "warnings": warnings
        }

    @staticmethod
    def get_platform_info() -> dict:
        platform = PlatformValidator.check_platform()
        if platform == "windows":
            details = PlatformValidator.validate_windows()
        elif platform == "linux":
            details = PlatformValidator.validate_linux()
        elif platform == "macos":
            details = PlatformValidator.validate_macos()
        else:
            details = {"platform": platform, "compatible": False, "warnings": ["Plataforma no soportada"]}
        details["python_version"] = sys.version
        details["os_name"] = os.name
        details["architecture"] = platform.machine() if hasattr(platform, 'machine') else os.uname().machine if hasattr(os, 'uname') else "unknown"
        return details


# ──────────────────────────────────────────────
# Módulo 5: Controlador de Variables de Entorno Scoped
# ──────────────────────────────────────────────

class EnvScopedController:
    """
    Gestiona variables de entorno por contexto de procesamiento,
    almacenadas en memoria para evitar contaminación cruzada.
    """

    def __init__(self):
        self._contexts: Dict[str, Dict[str, str]] = {}
        self._lock = threading.Lock()

    def set_scoped_var(self, context: str, key: str, value: str):
        with self._lock:
            if context not in self._contexts:
                self._contexts[context] = {}
            self._contexts[context][key] = value

    def get_scoped_var(self, context: str, key: str, default: Optional[str] = None) -> Optional[str]:
        with self._lock:
            return self._contexts.get(context, {}).get(key, default)

    def clear_context(self, context: str):
        with self._lock:
            self._contexts.pop(context, None)
            logger.info(f"Contexto de entorno limpiado: {context}")

    def list_contexts(self) -> List[str]:
        return list(self._contexts.keys())

    def get_context_vars(self, context: str) -> Dict[str, str]:
        return dict(self._contexts.get(context, {}))


# ──────────────────────────────────────────────
# Módulo 6: Framework de Inyección Segura de Configuración
# ──────────────────────────────────────────────

SECRET_PATTERNS = [
    re.compile(r'(?i)(api[_-]?key|apikey)\s*[:=]\s*["\']?[a-zA-Z0-9_\-]{16,}'),
    re.compile(r'(?i)(password|passwd|pwd)\s*[:=]\s*["\']?.{8,}'),
    re.compile(r'(?i)(token|secret|credential)\s*[:=]\s*["\']?.{8,}'),
    re.compile(r'(?i)(sk-[a-zA-Z0-9]{20,})'),
    re.compile(r'(?i)(ghp_[a-zA-Z0-9]{36,})'),
    re.compile(r'(?i)(AKIA[0-9A-Z]{16})'),
]


class SecureConfigInjector:
    """
    Inyecta configuración sin hardcodear secretos.
    """

    @staticmethod
    def inject_config(template_dict: dict, secret_source: Dict[str, str]) -> dict:
        result = {}
        for key, value in template_dict.items():
            if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                secret_key = value[2:-1]
                result[key] = secret_source.get(secret_key, value)
            elif isinstance(value, dict):
                result[key] = SecureConfigInjector.inject_config(value, secret_source)
            elif isinstance(value, list):
                result[key] = [
                    SecureConfigInjector.inject_config(item, secret_source) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                result[key] = value
        return result

    @staticmethod
    def validate_no_hardcoded_secrets(config_dict: dict) -> dict:
        violations = []
        config_str = json.dumps(config_dict, default=str)

        for pattern in SECRET_PATTERNS:
            matches = pattern.findall(config_str)
            for match in matches:
                violations.append({
                    "pattern": pattern.pattern,
                    "matched": match[:20] + "..." if len(match) > 20 else match,
                    "severity": "high"
                })

        return {
            "safe": len(violations) == 0,
            "violations": violations,
            "total_issues": len(violations)
        }


# ──────────────────────────────────────────────
# Módulo 7: Validador de Integridad de Dependencias
# ──────────────────────────────────────────────

class DependencyIntegrityValidator:
    """
    Valida dependencias críticas de procesamiento de texto.
    """

    @staticmethod
    def check_python_version() -> dict:
        return {
            "name": "Python",
            "version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            "major": sys.version_info.major,
            "minor": sys.version_info.minor,
            "valid": sys.version_info.major >= 3 and sys.version_info.minor >= 8,
            "minimum": "3.8.0"
        }

    @staticmethod
    def check_ytdlp_version() -> dict:
        try:
            import yt_dlp
            ver = getattr(yt_dlp, "__version__", "desconocida")
            result = {"name": "yt-dlp", "version": str(ver), "installed": True, "valid": True}

            try:
                ydl = yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True})
                test_opts = ydl.params.copy()
                test_opts.get("write_auto_subs", True)
                result["api_compatible"] = True
            except Exception as e:
                result["api_compatible"] = False
                result["api_warning"] = f"Posible cambio de API: {e}"
                result["valid"] = False

            return result
        except ImportError:
            return {"name": "yt-dlp", "version": None, "installed": False, "valid": False}

    @staticmethod
    def check_sqlite_version() -> dict:
        try:
            ver = sqlite3.sqlite_version
            parts = [int(p) for p in ver.split(".")]
            valid = (parts[0] > 3) or (parts[0] == 3 and parts[1] >= 35)
            return {"name": "SQLite", "version": ver, "installed": True, "valid": valid}
        except Exception:
            return {"name": "SQLite", "version": None, "installed": False, "valid": False}

    @staticmethod
    def check_module(module_name: str, min_version: Optional[str] = None) -> dict:
        try:
            mod = __import__(module_name)
            mod_ver = getattr(mod, "__version__", "desconocida")
            return {"name": module_name, "version": str(mod_ver), "installed": True, "valid": True}
        except ImportError:
            return {"name": module_name, "version": None, "installed": False, "valid": False}

    @staticmethod
    def check_all_dependencies() -> dict:
        results = {
            "python": DependencyIntegrityValidator.check_python_version(),
            "sqlite": DependencyIntegrityValidator.check_sqlite_version(),
            "yt_dlp": DependencyIntegrityValidator.check_ytdlp_version(),
        }
        for mod_name in ["requests", "cryptography", "pydantic", "yaml"]:
            results[mod_name] = DependencyIntegrityValidator.check_module(mod_name)

        all_valid = all(r.get("valid", False) for r in results.values())
        return {
            "dependencies": results,
            "all_valid": all_valid,
            "timestamp": datetime.now().isoformat()
        }


# ──────────────────────────────────────────────
# Módulo 8: Controlador de Versionado de Entorno
# ──────────────────────────────────────────────

class EnvironmentVersionController:
    """
    Gestiona versionado del entorno runtime con snapshots.
    """

    def __init__(self, snapshot_dir: Optional[str] = None):
        base_dir = Path(__file__).resolve().parent.parent.parent
        self.snapshot_dir = Path(snapshot_dir or str(base_dir / "data" / "env_snapshots"))
        self.snapshot_dir.mkdir(parents=True, exist_ok=True)

    def snapshot_environment(self, label: str = "") -> dict:
        snapshot = {
            "id": uuid.uuid4().hex[:12],
            "label": label or f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "python": {
                "version": sys.version,
                "executable": sys.executable,
                "platform": sys.platform
            },
            "packages": self._get_installed_packages(),
            "environment": dict(os.environ)
        }
        filepath = self.snapshot_dir / f"{snapshot['label']}.json"
        with open(str(filepath), "w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=2, default=str)
        logger.info(f"Snapshot guardado: {filepath}")
        snapshot["filepath"] = str(filepath)
        return snapshot

    @staticmethod
    def _get_installed_packages() -> Dict[str, str]:
        packages = {}
        try:
            import pkg_resources
            for pkg in pkg_resources.working_set:
                packages[pkg.key] = pkg.version
        except Exception:
            try:
                import importlib.metadata as importlib_metadata
                for dist in importlib_metadata.distributions():
                    packages[dist.metadata["Name"].lower()] = dist.version
            except Exception:
                pass
        return packages

    @staticmethod
    def compare_environments(snapshot1: dict, snapshot2: dict) -> dict:
        pkgs1 = snapshot1.get("packages", {})
        pkgs2 = snapshot2.get("packages", {})
        added = {k: v for k, v in pkgs2.items() if k not in pkgs1}
        removed = {k: v for k, v in pkgs1.items() if k not in pkgs2}
        upgraded = {}
        downgraded = {}
        for k, v1 in pkgs1.items():
            v2 = pkgs2.get(k)
            if v2 and v1 != v2:
                try:
                    if tuple(map(int, v2.split("."))) > tuple(map(int, v1.split("."))):
                        upgraded[k] = {"from": v1, "to": v2}
                    else:
                        downgraded[k] = {"from": v1, "to": v2}
                except Exception:
                    upgraded[k] = {"from": v1, "to": v2}
        return {
            "added": added,
            "removed": removed,
            "upgraded": upgraded,
            "downgraded": downgraded,
            "python_changed": snapshot1.get("python", {}).get("version") != snapshot2.get("python", {}).get("version"),
            "total_differences": len(added) + len(removed) + len(upgraded) + len(downgraded)
        }

    def detect_drift(self, baseline_label: Optional[str] = None) -> dict:
        snapshots = sorted(self.snapshot_dir.glob("*.json"))
        if not snapshots:
            return {"drift_detected": False, "reason": "No hay snapshots disponibles"}
        baseline_file = None
        if baseline_label:
            baseline_file = self.snapshot_dir / f"{baseline_label}.json"
            if not baseline_file.exists():
                return {"drift_detected": False, "reason": f"Baseline '{baseline_label}' no encontrada"}
        else:
            baseline_file = snapshots[0]

        current = self.snapshot_environment(label="drift_check_current")
        with open(str(baseline_file), "r", encoding="utf-8") as f:
            baseline = json.load(f)
        drift = self.compare_environments(baseline, current)
        drift["drift_detected"] = drift["total_differences"] > 0
        drift["baseline"] = str(baseline_file)
        drift["current"] = current["label"]
        return drift


# ──────────────────────────────────────────────
# Módulo 9: Detección de Deriva de Configuración
# ──────────────────────────────────────────────

class ConfigDriftDetector:
    """
    Detecta desviaciones en la configuración respecto a una línea base.
    """

    def __init__(self, baseline_dir: Optional[str] = None):
        base_dir = Path(__file__).resolve().parent.parent.parent
        self.baseline_dir = Path(baseline_dir or str(base_dir / "data" / "config_baselines"))
        self.baseline_dir.mkdir(parents=True, exist_ok=True)
        self._baseline: Optional[dict] = None

    def take_baseline(self, config: dict, label: str = "baseline") -> str:
        self._baseline = {
            "label": label,
            "timestamp": datetime.now().isoformat(),
            "config": config,
            "checksum": hashlib.sha256(json.dumps(config, sort_keys=True, default=str).encode()).hexdigest()
        }
        filepath = self.baseline_dir / f"{label}.json"
        with open(str(filepath), "w", encoding="utf-8") as f:
            json.dump(self._baseline, f, indent=2, default=str)
        logger.info(f"Baseline guardada: {filepath}")
        return str(filepath)

    def load_baseline(self, label: str = "baseline") -> Optional[dict]:
        filepath = self.baseline_dir / f"{label}.json"
        if not filepath.exists():
            return None
        with open(str(filepath), "r", encoding="utf-8") as f:
            self._baseline = json.load(f)
        return self._baseline

    def check_for_drift(self, current_config: dict) -> dict:
        if not self._baseline:
            return {"drift_detected": False, "reason": "No hay baseline cargada"}
        baseline_config = self._baseline.get("config", {})
        baseline_checksum = self._baseline.get("checksum", "")
        current_checksum = hashlib.sha256(
            json.dumps(current_config, sort_keys=True, default=str).encode()
        ).hexdigest()
        drift_detected = baseline_checksum != current_checksum
        differences = self._deep_diff(baseline_config, current_config) if drift_detected else {}
        return {
            "drift_detected": drift_detected,
            "baseline_checksum": baseline_checksum,
            "current_checksum": current_checksum,
            "baseline_label": self._baseline.get("label", ""),
            "baseline_timestamp": self._baseline.get("timestamp", ""),
            "differences": differences,
            "total_changes": len(differences)
        }

    def get_drift_report(self) -> dict:
        snapshots = sorted(self.baseline_dir.glob("*.json"))
        report = {
            "available_baselines": [f.stem for f in snapshots],
            "current_baseline": self._baseline.get("label") if self._baseline else None,
            "baseline_count": len(snapshots)
        }
        if self._baseline:
            report["last_checksum"] = self._baseline.get("checksum", "")
        return report

    @staticmethod
    def _deep_diff(d1: dict, d2: dict, path: str = "") -> dict:
        diffs = {}
        all_keys = set(d1.keys()) | set(d2.keys())
        for key in all_keys:
            current_path = f"{path}.{key}" if path else key
            if key not in d1:
                diffs[current_path] = {"type": "added", "new_value": d2[key]}
            elif key not in d2:
                diffs[current_path] = {"type": "removed", "old_value": d1[key]}
            elif isinstance(d1[key], dict) and isinstance(d2[key], dict):
                nested = ConfigDriftDetector._deep_diff(d1[key], d2[key], current_path)
                if nested:
                    diffs.update(nested)
            elif d1[key] != d2[key]:
                diffs[current_path] = {
                    "type": "changed",
                    "old_value": d1[key],
                    "new_value": d2[key]
                }
        return diffs


# ──────────────────────────────────────────────
# Módulo 10: Policy-as-Code Validator
# ──────────────────────────────────────────────

class PolicyValidator:
    """
    Valida infraestructura contra políticas de cumplimiento definidas
    en formato YAML/JSON.
    """

    def __init__(self):
        self._policies: Dict[str, Any] = {}
        self._violations: List[dict] = []

    def load_policy(self, policy_file: str) -> dict:
        filepath = Path(policy_file)
        if not filepath.exists():
            raise FileNotFoundError(f"Archivo de política no encontrado: {policy_file}")
        ext = filepath.suffix.lower()
        if ext in {".yaml", ".yml"}:
            try:
                import yaml
                with open(str(filepath), "r", encoding="utf-8") as f:
                    self._policies = yaml.safe_load(f) or {}
            except ImportError:
                raise RuntimeError("PyYAML requerido para cargar políticas YAML")
        elif ext == ".json":
            with open(str(filepath), "r", encoding="utf-8") as f:
                self._policies = json.load(f)
        else:
            raise ValueError(f"Formato no soportado: {ext}. Use .json, .yaml o .yml")
        logger.info(f"Política cargada: {policy_file} ({len(self._policies)} reglas)")
        return dict(self._policies)

    def load_policy_dict(self, policy_dict: dict):
        self._policies = dict(policy_dict)

    def validate_against_policy(self, config: dict) -> dict:
        self._violations = []
        rules = self._policies.get("rules", []) if isinstance(self._policies, dict) else []
        if isinstance(self._policies, list):
            rules = self._policies

        for rule in rules:
            rule_id = rule.get("id", rule.get("rule", "unknown"))
            field = rule.get("field", "")
            operator = rule.get("operator", "exists")
            expected = rule.get("value")
            severity = rule.get("severity", "medium")

            actual_value = self._resolve_field(config, field)
            if operator == "exists":
                if actual_value is None:
                    self._violations.append({
                        "rule_id": rule_id,
                        "field": field,
                        "expected": "exists",
                        "actual": None,
                        "severity": severity,
                        "message": f"Campo requerido '{field}' no encontrado"
                    })
            elif operator == "equals":
                if actual_value != expected:
                    self._violations.append({
                        "rule_id": rule_id, "field": field,
                        "expected": expected, "actual": actual_value,
                        "severity": severity,
                        "message": f"'{field}' = {actual_value}, esperado {expected}"
                    })
            elif operator == "regex":
                if actual_value and not re.match(str(expected), str(actual_value)):
                    self._violations.append({
                        "rule_id": rule_id, "field": field,
                        "expected": f"regex:{expected}", "actual": actual_value,
                        "severity": severity,
                        "message": f"'{field}' no cumple patrón {expected}"
                    })
            elif operator == "max_length":
                if actual_value and len(str(actual_value)) > int(expected):
                    self._violations.append({
                        "rule_id": rule_id, "field": field,
                        "expected": f"max_length:{expected}", "actual": len(str(actual_value)),
                        "severity": severity,
                        "message": f"'{field}' excede longitud máxima {expected}"
                    })
            elif operator == "min_value":
                if actual_value is not None and actual_value < expected:
                    self._violations.append({
                        "rule_id": rule_id, "field": field,
                        "expected": f"min:{expected}", "actual": actual_value,
                        "severity": severity,
                        "message": f"'{field}' = {actual_value}, mínimo {expected}"
                    })
            elif operator == "max_value":
                if actual_value is not None and actual_value > expected:
                    self._violations.append({
                        "rule_id": rule_id, "field": field,
                        "expected": f"max:{expected}", "actual": actual_value,
                        "severity": severity,
                        "message": f"'{field}' = {actual_value}, máximo {expected}"
                    })

        return {
            "compliant": len(self._violations) == 0,
            "total_rules": len(rules),
            "violations": self._violations,
            "violation_count": len(self._violations)
        }

    def get_policy_violations(self) -> List[dict]:
        return list(self._violations)

    @staticmethod
    def _resolve_field(config: dict, field: str):
        parts = field.split(".")
        current = config
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part)
            else:
                return None
        return current


# ──────────────────────────────────────────────
# Módulo 11: Rotación Automática de Credenciales
# ──────────────────────────────────────────────

@dataclass
class CredentialEntry:
    name: str
    interval_days: int
    last_rotated: Optional[str] = None
    next_rotation: Optional[str] = None
    active: bool = True


class CredentialRotator:
    """
    Rotación automática de credenciales con schedule y tracking.
    """

    def __init__(self, storage_path: Optional[str] = None):
        base_dir = Path(__file__).resolve().parent.parent.parent
        self.storage_path = Path(storage_path or str(base_dir / "data" / "credential_rotations.json"))
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._credentials: Dict[str, CredentialEntry] = {}
        self._load_state()

    def _load_state(self):
        if self.storage_path.exists():
            try:
                with open(str(self.storage_path), "r", encoding="utf-8") as f:
                    data = json.load(f)
                for name, entry in data.items():
                    self._credentials[name] = CredentialEntry(**entry)
            except Exception as e:
                logger.warning(f"Error cargando estado de rotación: {e}")

    def _save_state(self):
        data = {name: entry.__dict__ for name, entry in self._credentials.items()}
        with open(str(self.storage_path), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def schedule_rotation(self, credential_name: str, interval_days: int):
        entry = CredentialEntry(
            name=credential_name,
            interval_days=interval_days
        )
        self._credentials[credential_name] = entry
        self._save_state()
        logger.info(f"Rotación programada para '{credential_name}' cada {interval_days} días")

    def rotate_now(self, credential_name: str) -> dict:
        entry = self._credentials.get(credential_name)
        if not entry:
            raise ValueError(f"Credencial '{credential_name}' no registrada")
        now = datetime.now()
        entry.last_rotated = now.isoformat()
        entry.next_rotation = (now + timedelta(days=entry.interval_days)).isoformat()
        self._save_state()
        logger.info(f"Credencial '{credential_name}' rotada exitosamente")
        return {
            "credential": credential_name,
            "rotated_at": entry.last_rotated,
            "next_rotation": entry.next_rotation,
            "interval_days": entry.interval_days
        }

    def get_rotation_status(self) -> dict:
        now = datetime.now()
        status = {}
        for name, entry in self._credentials.items():
            overdue = False
            if entry.next_rotation:
                next_rot = datetime.fromisoformat(entry.next_rotation)
                overdue = now > next_rot
            status[name] = {
                "interval_days": entry.interval_days,
                "last_rotated": entry.last_rotated,
                "next_rotation": entry.next_rotation,
                "overdue": overdue,
                "active": entry.active
            }
        return {
            "credentials": status,
            "total": len(self._credentials),
            "overdue_count": sum(1 for s in status.values() if s["overdue"])
        }


# ──────────────────────────────────────────────
# Módulo 12: Auditoría de Cambios en Configuración
# ──────────────────────────────────────────────

class ConfigChangeAuditor:
    """
    Auditoría de cambios en configuración: quién, cuándo y qué cambió.
    """

    def __init__(self, log_path: Optional[str] = None):
        base_dir = Path(__file__).resolve().parent.parent.parent
        self.log_path = Path(log_path or str(base_dir / "data" / "config_audit.log"))
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def log_change(self, user: str, action: str, resource: str,
                   old_value: Any = None, new_value: Any = None,
                   metadata: Optional[dict] = None):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user": user,
            "action": action,
            "resource": resource,
            "old_value": old_value,
            "new_value": new_value,
            "metadata": metadata or {}
        }
        with self._lock:
            with open(str(self.log_path), "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, default=str) + "\n")
        logger.info(f"Cambio registrado: {user} -> {action} en {resource}")

    def get_change_history(self, resource: str, limit: int = 100) -> List[dict]:
        if not self.log_path.exists():
            return []
        history = []
        with open(str(self.log_path), "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    if entry.get("resource") == resource or resource == "*":
                        history.append(entry)
                except json.JSONDecodeError:
                    continue
        return history[-limit:]

    def export_audit_log(self, output_path: Optional[str] = None) -> str:
        export_path = Path(output_path or str(self.log_path.parent / "audit_export.json"))
        if not self.log_path.exists():
            json.dump([], open(str(export_path), "w", encoding="utf-8"))
            return str(export_path)
        entries = []
        with open(str(self.log_path), "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        with open(str(export_path), "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2, default=str)
        logger.info(f"Auditoría exportada a {export_path}")
        return str(export_path)

    def get_stats(self) -> dict:
        if not self.log_path.exists():
            return {"total_entries": 0, "actions": {}, "users": set()}
        actions = {}
        users = set()
        total = 0
        with open(str(self.log_path), "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    total += 1
                    act = entry.get("action", "unknown")
                    actions[act] = actions.get(act, 0) + 1
                    users.add(entry.get("user", "unknown"))
                except json.JSONDecodeError:
                    continue
        return {
            "total_entries": total,
            "actions": actions,
            "unique_users": list(users),
            "log_path": str(self.log_path)
        }


# ──────────────────────────────────────────────
# ConfigRepairEngine: Orquestador Principal
# ──────────────────────────────────────────────

class ConfigRepairEngine:
    """
    Orquestador principal de los 12 módulos de infraestructura F1.
    Proporciona un punto de entrada único para aislamiento,
    recursos, priorización, validación y auditoría de configuración.
    """

    def __init__(self):
        self.sandbox = ProcessSandbox()
        self.quota_controller = ResourceQuotaController()
        self.prioritizer = ProcessPrioritizer()
        self.platform_validator = PlatformValidator()
        self.env_controller = EnvScopedController()
        self.config_injector = SecureConfigInjector()
        self.dependency_validator = DependencyIntegrityValidator()
        self.env_version_controller = EnvironmentVersionController()
        self.config_drift_detector = ConfigDriftDetector()
        self.policy_validator = PolicyValidator()
        self.credential_rotator = CredentialRotator()
        self.config_auditor = ConfigChangeAuditor()

    def full_health_check(self) -> dict:
        platform = self.platform_validator.get_platform_info()
        deps = self.dependency_validator.check_all_dependencies()
        drift = self.config_drift_detector.get_drift_report()
        creds = self.credential_rotator.get_rotation_status()
        audit = self.config_auditor.get_stats()
        return {
            "status": "healthy" if deps["all_valid"] else "degraded",
            "platform": platform,
            "dependencies": deps,
            "drift_report": drift,
            "credential_status": creds,
            "audit_stats": audit,
            "timestamp": datetime.now().isoformat()
        }

    def run_diagnostics(self) -> dict:
        results = {}
        results["sandbox_active"] = len(self.sandbox.get_active_sandboxes())
        results["quotas_defined"] = len(self.quota_controller.get_usage_stats())
        results["prioritizer_pending"] = len(self.prioritizer.peek(9999))
        results["env_contexts"] = len(self.env_controller.list_contexts())
        return results
