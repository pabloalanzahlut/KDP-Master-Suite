"""
Workflow Orchestrator - Orquestación de Flujo de Trabajo
=========================================================
Módulos 61-80 SIN IA: Versionado, tests automatizados, simulación,
trazabilidad, reportes, monitorización de SLA, optimización.

Integración ADD_ONLY: Bind en view_menu, status_bar, maint_menu
reutilizando open_audit_log, telemetry_frame, treeviews.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 2)
"""

import json
import logging
import os
import re
import time
import threading
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

from app.services.base_service import ServiceFactory

# ---------------------------------------------------------------------------
# Módulo 61: Control de Versiones de Lógica de Negocio
# ---------------------------------------------------------------------------

class BizLogicVersioner:
    """Versiona lógica de negocio."""

    def __init__(self, storage_path: str = "data/biz_logic_versions.json"):
        self.storage_path = storage_path
        self._versions: List[Dict] = []
        self._load()

    def _load(self):
        path = Path(self.storage_path)
        if path.exists():
            try:
                with open(path, "r") as f:
                    self._versions = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._versions = []

    def _save(self):
        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w") as f:
            json.dump(self._versions, f, indent=2)

    def snapshot(self, logic_name: str, logic_data: Dict) -> int:
        version = len([v for v in self._versions if v["logic_name"] == logic_name]) + 1
        entry = {"logic_name": logic_name, "version": version, "data": logic_data,
                 "timestamp": datetime.now().isoformat()}
        self._versions.append(entry)
        self._save()
        return version

    def get_latest(self, logic_name: str) -> Optional[Dict]:
        versions = [v for v in self._versions if v["logic_name"] == logic_name]
        return versions[-1] if versions else None

    def get_history(self, logic_name: str) -> List[Dict]:
        return [v for v in self._versions if v["logic_name"] == logic_name]

    def rollback(self, logic_name: str, target_version: int) -> Optional[Dict]:
        versions = [v for v in self._versions if v["logic_name"] == logic_name and v["version"] == target_version]
        return versions[0] if versions else None

# ---------------------------------------------------------------------------
# Módulo 62: Suite de Tests Automatizados
# ---------------------------------------------------------------------------

class AutoTestSuite:
    """Ejecuta suite de tests automatizados."""

    def __init__(self):
        self._tests: List[Dict] = []
        self._results: List[Dict] = []

    def register(self, name: str, func: Callable, category: str = "general"):
        self._tests.append({"name": name, "func": func, "category": category})

    def run_all(self) -> Dict[str, Any]:
        self._results = []
        passed = 0
        failed = 0
        for test in self._tests:
            try:
                start = time.time()
                test["func"]()
                elapsed = (time.time() - start) * 1000
                self._results.append({"name": test["name"], "status": "passed", "elapsed_ms": round(elapsed, 2),
                                       "category": test["category"]})
                passed += 1
            except Exception as e:
                self._results.append({"name": test["name"], "status": "failed", "error": str(e),
                                       "category": test["category"]})
                failed += 1
        return {"total": len(self._tests), "passed": passed, "failed": failed,
                "results": self._results, "timestamp": datetime.now().isoformat()}

    def run_category(self, category: str) -> Dict[str, Any]:
        category_tests = [t for t in self._tests if t["category"] == category]
        sub_suite = AutoTestSuite()
        for t in category_tests:
            sub_suite.register(t["name"], t["func"], t["category"])
        return sub_suite.run_all()

# ---------------------------------------------------------------------------
# Módulo 63: Simulador de Carga & Estrés
# ---------------------------------------------------------------------------

class StressSim:
    """Simula carga y estrés de procesamiento."""

    @classmethod
    def simulate(cls, num_items: int, process_func: Callable, delay_ms: float = 10) -> Dict[str, Any]:
        times = []
        errors = 0
        start = time.time()
        for i in range(num_items):
            try:
                s = time.time()
                process_func(i)
                times.append((time.time() - s) * 1000)
            except Exception:
                errors += 1
            if delay_ms > 0:
                time.sleep(delay_ms / 1000)
        total = (time.time() - start) * 1000
        return {"total_items": num_items, "total_time_ms": round(total, 2),
                "avg_time_ms": round(sum(times) / max(len(times), 1), 2) if times else 0,
                "errors": errors, "throughput": round(num_items / (total / 1000), 2) if total > 0 else 0}

# ---------------------------------------------------------------------------
# Módulo 64-65: Rastreador de Linaje & Proveniencia
# ---------------------------------------------------------------------------

class LineageTracker:
    """Rastrea linaje de datos: origen -> transformación -> destino."""

    def __init__(self):
        self._records: List[Dict] = []

    def record(self, source: str, transformation: str, target: str, metadata: Optional[Dict] = None):
        self._records.append({"source": source, "transformation": transformation, "target": target,
                               "timestamp": datetime.now().isoformat(), "metadata": metadata or {}})

    def get_lineage(self, target: str) -> List[Dict]:
        return [r for r in self._records if r["target"] == target]

    def get_downstream(self, source: str) -> List[str]:
        return list(set(r["target"] for r in self._records if r["source"] == source))

class ProvenanceEnricher:
    """Enriquece metadatos de proveniencia."""

    @classmethod
    def enrich(cls, data: Dict, source: str, confidence: float = 1.0) -> Dict:
        data["_provenance"] = {"source": source, "confidence": confidence,
                                "timestamp": datetime.now().isoformat()}
        return data

# ---------------------------------------------------------------------------
# Módulo 66-67: Compliance Reports & Policy Exceptions
# ---------------------------------------------------------------------------

class ComplianceReport:
    """Genera reportes de compliance automatizados."""

    def __init__(self, output_dir: str = "reports/compliance"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, data: Dict, report_type: str = "summary") -> str:
        filename = f"compliance_{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_dir / filename
        report = {"type": report_type, "generated_at": datetime.now().isoformat(),
                  "data": data, "version": "1.0"}
        with open(filepath, "w") as f:
            json.dump(report, f, indent=2)
        return str(filepath)

class PolicyException:
    """Manejador de excepciones a políticas."""

    def __init__(self):
        self._exceptions: List[Dict] = []

    def add_exception(self, policy: str, reason: str, expires: Optional[str] = None):
        self._exceptions.append({"policy": policy, "reason": reason,
                                  "created": datetime.now().isoformat(),
                                  "expires": expires or (datetime.now() + timedelta(days=30)).isoformat()})

    def is_exempt(self, policy: str) -> bool:
        now = datetime.now().isoformat()
        for exc in self._exceptions:
            if exc["policy"] == policy and exc["expires"] >= now:
                return True
        return False

# ---------------------------------------------------------------------------
# Módulo 68-70: DynamicRouter, PriorityQueue, SLAMonitor
# ---------------------------------------------------------------------------

class DynamicRouter:
    """Enruta contenido dinámicamente por tipo."""

    ROUTES: Dict[str, str] = {"text": "process_tab", "video": "download_tab",
                                "analytics": "analyze_tab", "report": "export_tab"}

    @classmethod
    def route(cls, content_type: str) -> str:
        return cls.ROUTES.get(content_type, "process_tab")

    @classmethod
    def register_route(cls, content_type: str, target_tab: str):
        cls.ROUTES[content_type] = target_tab

class PriorityQueue:
    """Cola priorizada (VIP > Empresarial > Estándar)."""

    PRIORITY_MAP = {"vip": 0, "enterprise": 1, "standard": 2}

    def __init__(self):
        self._queues: Dict[int, deque] = {0: deque(), 1: deque(), 2: deque()}
        self._lock = threading.Lock()

    def enqueue(self, item: Any, priority: str = "standard"):
        level = self.PRIORITY_MAP.get(priority, 2)
        with self._lock:
            self._queues[level].append(item)

    def dequeue(self) -> Optional[Any]:
        with self._lock:
            for level in sorted(self._queues.keys()):
                if self._queues[level]:
                    return self._queues[level].popleft()
            return None

    def size(self) -> int:
        with self._lock:
            return sum(len(q) for q in self._queues.values())

class SLAMonitor:
    """Monitorea SLA y dispara alertas."""

    def __init__(self):
        self._slas: Dict[str, float] = {}
        self._violations: List[Dict] = []

    def define_sla(self, name: str, max_seconds: float):
        self._slas[name] = max_seconds

    def check(self, name: str, elapsed_seconds: float) -> bool:
        threshold = self._slas.get(name)
        if threshold and elapsed_seconds > threshold:
            self._violations.append({"sla": name, "threshold": threshold, "elapsed": elapsed_seconds,
                                      "timestamp": datetime.now().isoformat()})
            return False
        return True

    def get_violations(self) -> List[Dict]:
        return self._violations

# ---------------------------------------------------------------------------
# Módulo 71-73: PostCleaner, FTS5Optimizer, CacheWarmup
# ---------------------------------------------------------------------------

class PostCleaner:
    """Limpieza automática post-procesamiento."""

    def __init__(self, temp_dir: str = "data/temp"):
        self.temp_dir = Path(temp_dir)

    def clean_temp(self, max_age_hours: int = 24) -> int:
        removed = 0
        if not self.temp_dir.exists():
            return 0
        cutoff = time.time() - (max_age_hours * 3600)
        for f in self.temp_dir.iterdir():
            if f.is_file() and f.stat().st_mtime < cutoff:
                try:
                    f.unlink()
                    removed += 1
                except Exception:
                    pass
        return removed

    def clean_pattern(self, pattern: str, base_dir: str = ".") -> int:
        import glob
        removed = 0
        for f in glob.glob(os.path.join(base_dir, pattern)):
            try:
                os.remove(f)
                removed += 1
            except Exception:
                pass
        return removed

class FTS5Optimizer:
    """Optimiza índices FTS5."""

    @classmethod
    def optimize_query(cls, query: str) -> str:
        query = query.strip().lower()
        query = re.sub(r'[^\w\s]', '', query)
        terms = query.split()
        if len(terms) == 1:
            return f'"{terms[0]}"*'
        return ' AND '.join(f'"{t}"*' if len(t) > 2 else t for t in terms)

class CacheWarmup:
    """Pre-fetching de caché."""

    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._lock = threading.Lock()

    def warm(self, key: str, loader: Callable) -> Any:
        with self._lock:
            if key not in self._cache:
                self._cache[key] = loader()
            return self._cache[key]

    def invalidate(self, key: str):
        with self._lock:
            self._cache.pop(key, None)

    def get(self, key: str) -> Optional[Any]:
        return self._cache.get(key)

# ---------------------------------------------------------------------------
# Módulo 74-76: MemPoolMgr, GarbageCollector, LogAggregator
# ---------------------------------------------------------------------------

class MemPoolMgr:
    """Gestiona pools de memoria para archivos grandes."""

    def __init__(self, max_pool_mb: int = 500):
        self._max_bytes = max_pool_mb * 1024 * 1024
        self._pools: Dict[str, bytes] = {}
        self._pool_size = 0

    def allocate(self, name: str, data: bytes) -> bool:
        if self._pool_size + len(data) > self._max_bytes:
            return False
        self._pools[name] = data
        self._pool_size += len(data)
        return True

    def release(self, name: str):
        if name in self._pools:
            self._pool_size -= len(self._pools[name])
            del self._pools[name]

    def get_usage_pct(self) -> float:
        return (self._pool_size / self._max_bytes) * 100 if self._max_bytes > 0 else 0

class GarbageCollector:
    """Limpia archivos temporales y residuos."""

    @classmethod
    def collect_temp_files(cls, directory: str = ".", extensions: tuple = (".tmp", ".log", ".bak"),
                           max_age_hours: int = 48) -> int:
        removed = 0
        cutoff = time.time() - (max_age_hours * 3600)
        for root, _, files in os.walk(directory):
            for f in files:
                if f.endswith(extensions):
                    path = os.path.join(root, f)
                    try:
                        if os.path.getmtime(path) < cutoff:
                            os.remove(path)
                            removed += 1
                    except Exception:
                        pass
        return removed

    @classmethod
    def collect_empty_dirs(cls, directory: str = ".") -> int:
        removed = 0
        for root, dirs, _ in os.walk(directory, topdown=False):
            for d in dirs:
                path = os.path.join(root, d)
                try:
                    if not os.listdir(path):
                        os.rmdir(path)
                        removed += 1
                except Exception:
                    pass
        return removed

class LogAggregator:
    """Agrega y correlaciona logs."""

    def __init__(self, max_entries: int = 10000):
        self._entries: deque = deque(maxlen=max_entries)

    def add(self, entry: Dict):
        self._entries.append({**entry, "timestamp": datetime.now().isoformat()})

    def query(self, level: Optional[str] = None, source: Optional[str] = None, limit: int = 100) -> List[Dict]:
        results = list(self._entries)
        if level:
            results = [e for e in results if e.get("level") == level]
        if source:
            results = [e for e in results if e.get("source") == source]
        return results[-limit:]

    def get_stats(self) -> Dict[str, int]:
        stats: Dict[str, int] = defaultdict(int)
        for e in self._entries:
            stats[e.get("level", "info")] += 1
            stats[e.get("source", "unknown")] += 1
        return dict(stats)

# ---------------------------------------------------------------------------
# Módulo 77-78: HealthExec, EncodingValidator
# ---------------------------------------------------------------------------

class HealthExec:
    """Ejecuta autodiagnóstico de salud del sistema."""

    @classmethod
    def check(cls) -> Dict[str, Any]:
        checks = {}
        checks["disk"] = cls._check_disk()
        checks["memory"] = cls._check_memory()
        checks["python"] = cls._check_python()
        error_count = sum(1 for c in checks.values() if c.get("status") == "ERROR")
        warning_count = sum(1 for c in checks.values() if c.get("status") == "WARNING")
        overall = "OK" if error_count == 0 else "ERROR" if error_count > 0 else "WARNING"
        return {"status": overall, "checks": checks, "timestamp": datetime.now().isoformat()}

    @classmethod
    def _check_disk(cls) -> Dict:
        try:
            import psutil
            disk = psutil.disk_usage(".")
            free_gb = disk.free / (1024**3)
            if free_gb < 1:
                return {"status": "ERROR", "detail": f"Disk critically low: {free_gb:.1f} GB free"}
            if free_gb < 5:
                return {"status": "WARNING", "detail": f"Disk low: {free_gb:.1f} GB free"}
            return {"status": "OK", "detail": f"{free_gb:.1f} GB free"}
        except ImportError:
            return {"status": "UNKNOWN", "detail": "psutil not available"}

    @classmethod
    def _check_memory(cls) -> Dict:
        try:
            import psutil
            mem = psutil.virtual_memory()
            if mem.percent > 95:
                return {"status": "ERROR", "detail": f"Memory at {mem.percent}%"}
            if mem.percent > 85:
                return {"status": "WARNING", "detail": f"Memory at {mem.percent}%"}
            return {"status": "OK", "detail": f"Memory at {mem.percent}%"}
        except ImportError:
            return {"status": "UNKNOWN", "detail": "psutil not available"}

    @classmethod
    def _check_python(cls) -> Dict:
        import sys
        return {"status": "OK", "detail": f"Python {sys.version[:5]}"}

class EncodingValidator:
    """Valida compatibilidad de codificación."""

    @classmethod
    def detect_encoding(cls, filepath: str) -> str:
        try:
            with open(filepath, "rb") as f:
                raw = f.read(1024)
            import chardet
            result = chardet.detect(raw)
            return result.get("encoding", "utf-8")
        except ImportError:
            return "utf-8"

    @classmethod
    def validate_utf8(cls, content: bytes) -> bool:
        try:
            content.decode("utf-8")
            return True
        except UnicodeDecodeError:
            return False

# ---------------------------------------------------------------------------
# Módulo 79-80: TextCompressor & PromptTemplateMgr
# ---------------------------------------------------------------------------

class TextCompressor:
    """Comprime datos textuales (GZIP/ZSTD)."""

    @classmethod
    def compress(cls, data: str, method: str = "gzip") -> bytes:
        if method == "gzip":
            import gzip
            return gzip.compress(data.encode("utf-8"))
        elif method == "zstd" and zstd:
            return zstd.compress(data.encode("utf-8"))
        return data.encode("utf-8")

    @classmethod
    def decompress(cls, data: bytes, method: str = "gzip") -> str:
        if method == "gzip":
            import gzip
            return gzip.decompress(data).decode("utf-8")
        elif method == "zstd" and zstd:
            return zstd.decompress(data).decode("utf-8")
        return data.decode("utf-8")

class PromptTemplateMgr:
    """Gestiona plantillas de prompts versionadas."""

    def __init__(self, storage_path: str = "data/prompt_templates.json"):
        self.storage_path = storage_path
        self._templates: Dict[str, List[Dict]] = defaultdict(list)
        self._load()

    def _load(self):
        path = Path(self.storage_path)
        if path.exists():
            try:
                with open(path, "r") as f:
                    self._templates = defaultdict(list, json.load(f))
            except (json.JSONDecodeError, IOError):
                pass

    def _save(self):
        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w") as f:
            json.dump(dict(self._templates), f, indent=2)

    def add_template(self, name: str, template: str, version: str = "1.0"):
        self._templates[name].append({"template": template, "version": version,
                                       "created": datetime.now().isoformat()})
        self._save()

    def get_latest(self, name: str) -> Optional[str]:
        versions = self._templates.get(name, [])
        if versions:
            return versions[-1]["template"]
        return None

    def list_templates(self) -> List[str]:
        return list(self._templates.keys())


# ---------------------------------------------------------------------------
# WorkflowOrchestrator: Orquestador Principal
# ---------------------------------------------------------------------------

class WorkflowOrchestrator:
    """Orquesta todos los módulos de workflow y automatización."""

    def __init__(self):
        self.versioner = BizLogicVersioner()
        self.test_suite = AutoTestSuite()
        self.stress = StressSim()
        self.lineage = LineageTracker()
        self.provenance = ProvenanceEnricher()
        self.compliance = ComplianceReport()
        self.policy_exceptions = PolicyException()
        self.router = DynamicRouter()
        self.priority_queue = PriorityQueue()
        self.sla = SLAMonitor()
        self.post_cleaner = PostCleaner()
        self.fts5 = FTS5Optimizer()
        self.cache = CacheWarmup()
        self.mem_pool = MemPoolMgr()
        self.garbage = GarbageCollector()
        self.log_aggregator = LogAggregator()
        self.health = HealthExec()
        self.encoding = EncodingValidator()
        self.text_compressor = TextCompressor()
        self.prompts = PromptTemplateMgr()
        self._stats = {"workflows_executed": 0, "tests_passed": 0}

    def execute_workflow(self, steps: List[Dict], context: Dict[str, Any]) -> Dict[str, Any]:
        results = {"success": True, "steps": [], "errors": []}
        for step in steps:
            try:
                name = step.get("name", "unknown")
                func = step.get("func")
                if func:
                    start = time.time()
                    result = func(context)
                    elapsed = (time.time() - start) * 1000
                    results["steps"].append({"name": name, "status": "ok", "elapsed_ms": round(elapsed, 2)})
                    context.update({"last_result": result})
            except Exception as e:
                results["steps"].append({"name": step.get("name", "unknown"), "status": "error", "error": str(e)})
                results["errors"].append(str(e))
                results["success"] = False
                break
        self._stats["workflows_executed"] += 1
        return results

    def run_health_check(self) -> Dict[str, Any]:
        return self.health.check()

    def get_stats(self) -> Dict[str, Any]:
        return {**self._stats, "template_count": len(self.prompts.list_templates()),
                "priority_queue_size": self.priority_queue.size()}


def create_workflow_orchestrator() -> WorkflowOrchestrator:
    engine = WorkflowOrchestrator()
    if ServiceFactory is not None:
        ServiceFactory.register("WorkflowOrchestrator", WorkflowOrchestrator)
    return engine
