"""
Data Persistence - Automatización de Flujo & Persistencia Atómica
==================================================================
Módulos 41-60 SIN IA: Integridad, persistencia, retención, cifrado,
telemetría, benchmarking, análisis de volumen, migración de esquemas.

Integración ADD_ONLY: Extiende save_config, on_close, schedule_tab
reutilizando settings_tab, maint_menu, progress_var, notification_buffer.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 2)
"""

import hashlib
import json
import logging
import os
import time
import threading
import sqlite3
import shutil
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

try:
    import zstandard as zstd
except ImportError:
    zstd = None

try:
    from cryptography.fernet import Fernet
except ImportError:
    Fernet = None

from app.services.base_service import ServiceFactory

# ---------------------------------------------------------------------------
# Módulo 41: Validador de Integridad con Checksums (SHA-256)
# ---------------------------------------------------------------------------

class IntegrityChecksum:
    """Valida integridad de datos via SHA-256."""

    CHECKSUM_FILE = "checksums.json"

    def __init__(self, base_dir: str = "data"):
        self.base_dir = Path(base_dir)

    def compute(self, filepath: str) -> str:
        path = Path(filepath)
        if not path.exists():
            return ""
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    def save_checksum(self, filepath: str):
        h = self.compute(filepath)
        checksums = {}
        cs_path = self.base_dir / self.CHECKSUM_FILE
        if cs_path.exists():
            with open(cs_path, "r") as f:
                checksums = json.load(f)
        checksums[str(filepath)] = {"hash": h, "timestamp": datetime.now().isoformat()}
        with open(cs_path, "w") as f:
            json.dump(checksums, f, indent=2)

    def verify(self, filepath: str) -> bool:
        cs_path = self.base_dir / self.CHECKSUM_FILE
        if not cs_path.exists():
            return True
        with open(cs_path, "r") as f:
            checksums = json.load(f)
        stored = checksums.get(str(filepath))
        if not stored:
            return True
        current = self.compute(filepath)
        return current == stored["hash"]

# ---------------------------------------------------------------------------
# Módulo 42: Capa de Enforzamiento de Esquema de Datos
# ---------------------------------------------------------------------------

class SchemaEnforcer:
    """Valida y enforce esquemas de datos."""

    def __init__(self):
        self._schemas: Dict[str, Dict] = {}

    def register_schema(self, name: str, schema: Dict):
        self._schemas[name] = schema

    def validate(self, name: str, data: Dict) -> List[str]:
        errors = []
        schema = self._schemas.get(name, {})
        required = schema.get("required", [])
        types = schema.get("types", {})
        for field in required:
            if field not in data:
                errors.append(f"Missing required field: {field}")
        for field, expected_type in types.items():
            if field in data and data[field] is not None:
                if not isinstance(data[field], expected_type):
                    errors.append(f"Field {field}: expected {expected_type.__name__}, got {type(data[field]).__name__}")
        return errors

    def coerce(self, name: str, data: Dict) -> Dict:
        coerced = dict(data)
        schema = self._schemas.get(name, {})
        types = schema.get("types", {})
        for field, expected_type in types.items():
            if field in coerced and coerced[field] is not None:
                try:
                    if expected_type == str:
                        coerced[field] = str(coerced[field])
                    elif expected_type == int:
                        coerced[field] = int(coerced[field])
                    elif expected_type == float:
                        coerced[field] = float(coerced[field])
                    elif expected_type == bool:
                        if isinstance(coerced[field], str):
                            coerced[field] = coerced[field].lower() in ("true", "1", "yes")
                except (ValueError, TypeError):
                    pass
        return coerced

# ---------------------------------------------------------------------------
# Módulo 43: Logger de Auditoría Estructurado
# ---------------------------------------------------------------------------

class AuditLogger:
    """Logger de auditoría estructurado por eventos."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or "data/audit_ledger.db"
        self._init_db()

    def _init_db(self):
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute('''CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                user TEXT,
                resource TEXT,
                action TEXT,
                details TEXT,
                severity TEXT DEFAULT 'info'
            )''')
            conn.execute('''CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_log(timestamp)''')
            conn.execute('''CREATE INDEX IF NOT EXISTS idx_audit_event ON audit_log(event_type)''')
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"AuditLogger DB init error: {e}")

    def log(self, event_type: str, action: str, resource: str = "", user: str = "system",
            details: Optional[Dict] = None, severity: str = "info"):
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute('''INSERT INTO audit_log (timestamp, event_type, user, resource, action, details, severity)
                VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (datetime.now().isoformat(), event_type, user, resource, action,
                 json.dumps(details) if details else "", severity))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"AuditLogger write error: {e}")

    def query(self, event_type: Optional[str] = None, limit: int = 100) -> List[Dict]:
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            if event_type:
                rows = conn.execute('''SELECT * FROM audit_log WHERE event_type = ? ORDER BY timestamp DESC LIMIT ?''',
                                    (event_type, limit)).fetchall()
            else:
                rows = conn.execute('''SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT ?''', (limit,)).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error(f"AuditLogger query error: {e}")
            return []

    def get_stats(self) -> Dict[str, Any]:
        try:
            conn = sqlite3.connect(self.db_path)
            stats = {"total": 0, "by_event": {}, "by_severity": {}}
            row = conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()
            if row:
                stats["total"] = row[0]
            for event_type, in conn.execute("SELECT DISTINCT event_type FROM audit_log").fetchall():
                count = conn.execute("SELECT COUNT(*) FROM audit_log WHERE event_type=?", (event_type,)).fetchone()[0]
                stats["by_event"][event_type] = count
            for sev, in conn.execute("SELECT DISTINCT severity FROM audit_log").fetchall():
                count = conn.execute("SELECT COUNT(*) FROM audit_log WHERE severity=?", (sev,)).fetchone()[0]
                stats["by_severity"][sev] = count
            conn.close()
            return stats
        except Exception:
            return {"total": 0}

# ---------------------------------------------------------------------------
# Módulo 44: Control de Acceso Basado en Roles (RBAC)
# ---------------------------------------------------------------------------

class DataRBAC:
    """Control de acceso basado en roles."""

    ROLES = {"admin": {"access": ["read", "write", "delete", "admin"]},
             "editor": {"access": ["read", "write"]},
             "viewer": {"access": ["read"]}}

    def __init__(self):
        self._users: Dict[str, str] = {}

    def set_role(self, user: str, role: str):
        if role in self.ROLES:
            self._users[user] = role

    def get_role(self, user: str) -> str:
        return self._users.get(user, "viewer")

    def can_access(self, user: str, permission: str) -> bool:
        role = self.get_role(user)
        return permission in self.ROLES.get(role, {}).get("access", [])

# ---------------------------------------------------------------------------
# Módulo 45: Política de Retención & Auto-Purga
# ---------------------------------------------------------------------------

class RetentionMgr:
    """Gestiona retención y auto-purga de datos."""

    def __init__(self, db_path: str = "data/kdp_master.db"):
        self.db_path = db_path
        self._retention_days: Dict[str, int] = {"logs": 90, "transcriptions": 365, "temp": 7}

    def set_retention(self, category: str, days: int):
        self._retention_days[category] = days

    def get_expired(self, category: str) -> List[str]:
        days = self._retention_days.get(category, 30)
        cutoff = datetime.now() - timedelta(days=days)
        expired = []
        if category == "logs":
            log_dir = Path("logs")
            if log_dir.exists():
                for f in log_dir.iterdir():
                    if f.is_file() and datetime.fromtimestamp(f.stat().st_mtime) < cutoff:
                        expired.append(str(f))
        return expired

    def purge_category(self, category: str) -> int:
        expired = self.get_expired(category)
        for path in expired:
            try:
                os.remove(path)
            except Exception as e:
                logger.warning(f"RetentionMgr purge error {path}: {e}")
        return len(expired)

# ---------------------------------------------------------------------------
# Módulo 46: Cifrado en Reposo
# ---------------------------------------------------------------------------

class EncryptionAtRest:
    """Cifra/descifra datos en reposo."""

    KEY_FILE = "data/.encryption_key"

    def __init__(self):
        self._key = self._load_or_create_key()

    def _load_or_create_key(self) -> Optional[bytes]:
        if Fernet is None:
            return None
        key_path = Path(self.KEY_FILE)
        if key_path.exists():
            return key_path.read_bytes()
        key = Fernet.generate_key()
        key_path.parent.mkdir(parents=True, exist_ok=True)
        key_path.write_bytes(key)
        return key

    def encrypt_file(self, filepath: str) -> bool:
        if not self._key or not Path(filepath).exists():
            return False
        try:
            f = Fernet(self._key)
            with open(filepath, "rb") as fp:
                data = fp.read()
            encrypted = f.encrypt(data)
            with open(filepath + ".enc", "wb") as fp:
                fp.write(encrypted)
            return True
        except Exception as e:
            logger.error(f"Encryption error: {e}")
            return False

    def decrypt_file(self, enc_path: str, output_path: str) -> bool:
        if not self._key or not Path(enc_path).exists():
            return False
        try:
            f = Fernet(self._key)
            with open(enc_path, "rb") as fp:
                data = fp.read()
            decrypted = f.decrypt(data)
            with open(output_path, "wb") as fp:
                fp.write(decrypted)
            return True
        except Exception as e:
            logger.error(f"Decryption error: {e}")
            return False

    def is_available(self) -> bool:
        return self._key is not None

# ---------------------------------------------------------------------------
# Módulo 47: Generador de Tokens de Exportación Seguros
# ---------------------------------------------------------------------------

class ExportTokenGen:
    """Genera tokens seguros para exportación."""

    @classmethod
    def generate(cls, prefix: str = "exp") -> str:
        import secrets
        token = secrets.token_hex(16)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"{prefix}_{timestamp}_{token}"

    @classmethod
    def validate(cls, token: str) -> bool:
        parts = token.split("_")
        return len(parts) == 3 and len(parts[2]) == 32

# ---------------------------------------------------------------------------
# Módulo 48-49: Telemetría & Benchmarking
# ---------------------------------------------------------------------------

@dataclass
class TelemetryPoint:
    timestamp: float
    metric: str
    value: float
    tags: Dict[str, str] = field(default_factory=dict)

class PerfTelemetry:
    """Telemetría de rendimiento en tiempo real."""

    def __init__(self, max_points: int = 10000):
        self._points: List[TelemetryPoint] = []
        self._max_points = max_points
        self._lock = threading.Lock()

    def record(self, metric: str, value: float, tags: Optional[Dict] = None):
        with self._lock:
            self._points.append(TelemetryPoint(timestamp=time.time(), metric=metric, value=value, tags=tags or {}))
            if len(self._points) > self._max_points:
                self._points = self._points[-self._max_points:]

    def get_metric(self, metric: str, since: float = 0) -> List[TelemetryPoint]:
        with self._lock:
            return [p for p in self._points if p.metric == metric and p.timestamp >= since]

    def avg(self, metric: str, since: float = 0) -> float:
        points = self.get_metric(metric, since)
        if not points:
            return 0.0
        return sum(p.value for p in points) / len(points)

class HistBenchmark:
    """Benchmarking histórico de rendimiento."""

    def __init__(self):
        self._records: Dict[str, List[float]] = defaultdict(list)

    def record(self, benchmark: str, value: float):
        self._records[benchmark].append({"value": value, "timestamp": datetime.now().isoformat()})

    def stats(self, benchmark: str) -> Dict[str, Any]:
        values = [r["value"] for r in self._records.get(benchmark, [])]
        if not values:
            return {"count": 0}
        return {"count": len(values), "min": min(values), "max": max(values),
                "avg": sum(values) / len(values), "last": values[-1]}

# ---------------------------------------------------------------------------
# Módulo 50-52: Análisis de Volumen, Anomalías y Recursos
# ---------------------------------------------------------------------------

class VolumeAnalyzer:
    """Analiza tendencias de volumen de texto."""

    def __init__(self):
        self._daily_counts: Dict[str, int] = defaultdict(int)

    def record(self, size: int):
        day = datetime.now().strftime("%Y-%m-%d")
        self._daily_counts[day] += size

    def get_trend(self, days: int = 7) -> Dict[str, Any]:
        today = datetime.now()
        counts = []
        for i in range(days - 1, -1, -1):
            day = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            counts.append(self._daily_counts.get(day, 0))
        return {"daily_counts": counts, "total": sum(counts),
                "avg": sum(counts) / max(len(counts), 1), "days": days}

class AnomalyRuleDet:
    """Detecta anomalías en tiempos de proceso."""

    def __init__(self, std_dev_threshold: float = 2.0):
        self._times: List[float] = []
        self._threshold = std_dev_threshold

    def record(self, processing_time_ms: float):
        self._times.append(processing_time_ms)
        if len(self._times) > 1000:
            self._times = self._times[-1000:]

    def is_anomaly(self, value: float) -> bool:
        if len(self._times) < 10:
            return False
        avg = sum(self._times) / len(self._times)
        variance = sum((t - avg) ** 2 for t in self._times) / len(self._times)
        std_dev = variance ** 0.5
        if std_dev == 0:
            return False
        return abs(value - avg) / std_dev > self._threshold

class ResourceCalc:
    """Calcula eficiencia operativa (CPU/tiempo)."""

    @classmethod
    def efficiency(cls, items_processed: int, total_time_ms: float, cpu_percent: float = 50.0) -> float:
        if total_time_ms <= 0:
            return 0.0
        return items_processed / (total_time_ms / 1000) * (100 / max(cpu_percent, 1))

# ---------------------------------------------------------------------------
# Módulo 53-54: MemOptimizer & IncBackupSched
# ---------------------------------------------------------------------------

class MemOptimizer:
    """Optimiza uso de memoria RAM."""

    def __init__(self, max_cache_mb: int = 200):
        self._max_cache_bytes = max_cache_mb * 1024 * 1024
        self._cache: Dict[str, bytes] = {}
        self._cache_size = 0

    def get(self, key: str) -> Optional[bytes]:
        return self._cache.get(key)

    def set(self, key: str, data: bytes):
        if self._cache_size + len(data) > self._max_cache_bytes:
            self._evict()
        if key not in self._cache:
            self._cache[key] = data
            self._cache_size += len(data)

    def _evict(self):
        if self._cache:
            key = next(iter(self._cache))
            self._cache_size -= len(self._cache[key])
            del self._cache[key]

    def size_mb(self) -> float:
        return self._cache_size / (1024 * 1024)

class IncBackupSched:
    """Programa backups incrementales automáticos."""

    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def incremental_backup(self, filepath: str) -> Optional[str]:
        path = Path(filepath)
        if not path.exists():
            return None
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{path.stem}_{timestamp}{path.suffix}"
        backup_path = self.backup_dir / backup_name
        shutil.copy2(path, backup_path)
        return str(backup_path)

    def list_backups(self, prefix: str = "") -> List[str]:
        return sorted([str(f) for f in self.backup_dir.iterdir() if f.name.startswith(prefix)], reverse=True)

# ---------------------------------------------------------------------------
# Módulo 55-56: SyncResolver & RateLimitAdapter
# ---------------------------------------------------------------------------

class SyncResolver:
    """Resuelve conflictos de sincronización."""

    @classmethod
    def resolve(cls, local_version: Dict, remote_version: Dict) -> Dict:
        merged = {}
        all_keys = set(local_version.keys()) | set(remote_version.keys())
        for key in all_keys:
            lv = local_version.get(key)
            rv = remote_version.get(key)
            if lv == rv:
                merged[key] = lv
            elif lv is None:
                merged[key] = rv
            elif rv is None:
                merged[key] = lv
            else:
                merged[key] = rv if isinstance(rv, (int, float)) and rv > lv else lv
        return merged

class RateLimitAdapter:
    """Adapta límites de tasa (API/Local)."""

    def __init__(self, max_calls: int = 60, period_seconds: int = 60):
        self._calls: deque = deque()
        self._max_calls = max_calls
        self._period = period_seconds

    def can_call(self) -> bool:
        now = time.time()
        while self._calls and now - self._calls[0] > self._period:
            self._calls.popleft()
        return len(self._calls) < self._max_calls

    def call(self) -> bool:
        if self.can_call():
            self._calls.append(time.time())
            return True
        return False

    def wait_time(self) -> float:
        if not self._calls:
            return 0.0
        elapsed = time.time() - self._calls[0]
        return max(0.0, self._period - elapsed)

# ---------------------------------------------------------------------------
# Módulo 57-60: OfflineFallback, SchemaMigrator, FieldMapper, SandboxExecutor
# ---------------------------------------------------------------------------

class OfflineFallback:
    """Motor de enrutamiento de fallback offline."""

    def __init__(self):
        self._offline_mode = False
        self._fallback_chain: List[Callable] = []

    def set_offline(self, offline: bool):
        self._offline_mode = offline

    def is_offline(self) -> bool:
        return self._offline_mode

    def add_fallback(self, func: Callable):
        self._fallback_chain.append(func)

    def execute(self, primary: Callable) -> Any:
        if self._offline_mode:
            for fallback in self._fallback_chain:
                try:
                    return fallback()
                except Exception:
                    continue
            return None
        try:
            return primary()
        except Exception:
            for fallback in self._fallback_chain:
                try:
                    return fallback()
                except Exception:
                    continue
            return None

class SchemaMigrator:
    """Migra esquemas de datos (legacy a nuevo formato)."""

    MIGRATIONS: Dict[str, Callable] = {}

    @classmethod
    def register(cls, from_version: str, to_version: str, func: Callable):
        cls.MIGRATIONS[f"{from_version}->{to_version}"] = func

    @classmethod
    def migrate(cls, data: Dict, from_version: str, to_version: str) -> Dict:
        key = f"{from_version}->{to_version}"
        if key in cls.MIGRATIONS:
            return cls.MIGRATIONS[key](data)
        return data

class FieldMapper:
    """Mapea y transforma campos entre formatos."""

    def __init__(self):
        self._mappings: Dict[str, str] = {}

    def add_mapping(self, source_field: str, target_field: str):
        self._mappings[source_field] = target_field

    def map(self, data: Dict) -> Dict:
        mapped = {}
        for source_key, source_value in data.items():
            target_key = self._mappings.get(source_key, source_key)
            mapped[target_key] = source_value
        return mapped

class SandboxExecutor:
    """Ejecuta scripts de reglas personalizadas en sandbox."""

    @classmethod
    def execute(cls, code: str, context: Dict[str, Any]) -> Dict[str, Any]:
        safe_context = {"result": None, "data": context}
        restricted = {"__builtins__": {"len": len, "str": str, "int": int, "float": float,
                                       "list": list, "dict": dict, "bool": bool, "range": range,
                                       "min": min, "max": max, "sum": sum, "print": print}}
        try:
            exec(code, restricted, safe_context)
            return {"success": True, "result": safe_context.get("result"), "context": safe_context.get("data")}
        except Exception as e:
            return {"success": False, "error": str(e)}


# ---------------------------------------------------------------------------
# DataPersistence: Orquestador Principal
# ---------------------------------------------------------------------------

class DataPersistence:
    """Orquesta todos los módulos de persistencia y automatización."""

    def __init__(self, db_path: str = "data/kdp_master.db"):
        self.integrity = IntegrityChecksum()
        self.schema = SchemaEnforcer()
        self.audit = AuditLogger()
        self.rbac = DataRBAC()
        self.retention = RetentionMgr(db_path)
        self.encryption = EncryptionAtRest()
        self.token_gen = ExportTokenGen()
        self.telemetry = PerfTelemetry()
        self.benchmark = HistBenchmark()
        self.volume = VolumeAnalyzer()
        self.anomaly = AnomalyRuleDet()
        self.resource_calc = ResourceCalc()
        self.mem = MemOptimizer()
        self.backup = IncBackupSched()
        self.sync = SyncResolver()
        self.rate_limit = RateLimitAdapter()
        self.offline = OfflineFallback()
        self.migrator = SchemaMigrator()
        self.field_mapper = FieldMapper()
        self.sandbox = SandboxExecutor()
        self._stats = {"total_operations": 0, "total_audits": 0}

    def save_with_integrity(self, filepath: str, data: str):
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        self.integrity.save_checksum(filepath)
        self.audit.log("file_write", "save", resource=filepath)
        self._stats["total_operations"] += 1

    def verify_and_log(self, filepath: str) -> bool:
        valid = self.integrity.verify(filepath)
        if not valid:
            self.audit.log("integrity", "verify_failed", resource=filepath, severity="warning")
        return valid

    def get_stats(self) -> Dict[str, Any]:
        return {**self._stats, "encryption_available": self.encryption.is_available(),
                "backup_count": len(self.backup.list_backups())}


def create_data_persistence(db_path: str = "data/kdp_master.db") -> DataPersistence:
    engine = DataPersistence(db_path)
    if ServiceFactory is not None:
        ServiceFactory.register("DataPersistence", DataPersistence)
    return engine
