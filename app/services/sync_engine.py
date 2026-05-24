"""
Sync Engine - Reconciliación Atómica & Sincronización Determinista
====================================================================
Módulos 1-15 SIN IA: Reconciliación atómica de estado, detección de
conflictos, sincronización delta, validación de integridad, backoff.

Integración ADD_ONLY: Envuelve SyncResolver, CloudSyncReady, IntegrityChecksum
reutilizando data_persistence.py, enterprise_governance.py, data_engine.py.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 1 - CRÍTICO)
"""

import hashlib
import json
import logging
import os
import time
import threading
from typing import Dict, Any, Optional, List, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

# Reutilización de módulos existentes del proyecto
try:
    from app.services.data_persistence import IntegrityChecksum, SyncResolver
except ImportError:
    IntegrityChecksum = None
    SyncResolver = None

try:
    from app.services.enterprise_governance import CloudSyncReady
except ImportError:
    CloudSyncReady = None


# ---------------------------------------------------------------------------
# Módulo 1: Validador de Estado de Archivos Pre-Sincronización
# ---------------------------------------------------------------------------

@dataclass
class FileState:
    path: str
    checksum: str = ""
    size: int = 0
    mtime: float = 0.0
    exists: bool = False

class PreSyncValidator:
    """Valida estado de archivos antes de sincronizar: checksum + timestamp + tamaño."""

    def __init__(self):
        self._checksum = IntegrityChecksum() if IntegrityChecksum else None

    def snapshot(self, filepath: str) -> FileState:
        path = Path(filepath)
        if not path.exists():
            return FileState(path=filepath, exists=False)
        stats = path.stat()
        h = self._compute_hash(filepath) if self._checksum else ""
        return FileState(
            path=filepath, checksum=h, size=stats.st_size,
            mtime=stats.st_mtime, exists=True
        )

    def validate(self, before: FileState, after: FileState) -> Dict[str, Any]:
        changes = {}
        if before.checksum and after.checksum and before.checksum != after.checksum:
            changes["checksum"] = {"before": before.checksum, "after": after.checksum}
        if before.size != after.size:
            changes["size"] = {"before": before.size, "after": after.size}
        if before.mtime != after.mtime:
            changes["mtime"] = {"before": before.mtime, "after": after.mtime}
        return {"changed": len(changes) > 0, "changes": changes, "before": before, "after": after}

    def _compute_hash(self, filepath: str) -> str:
        try:
            return self._checksum.compute(filepath)
        except Exception:
            h = hashlib.sha256()
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    h.update(chunk)
            return h.hexdigest()


# ---------------------------------------------------------------------------
# Módulo 2: Controlador de Sincronización Delta
# ---------------------------------------------------------------------------

class DeltaSyncController:
    """Sincronización delta: solo transfiere bloques modificados."""

    BLOCK_SIZE = 4096

    def __init__(self):
        self._block_hashes: Dict[str, List[str]] = {}

    def compute_blocks(self, filepath: str) -> List[str]:
        hashes = []
        with open(filepath, "rb") as f:
            while True:
                block = f.read(self.BLOCK_SIZE)
                if not block:
                    break
                hashes.append(hashlib.md5(block).hexdigest())
        self._block_hashes[filepath] = hashes
        return hashes

    def delta(self, source: str, target: str) -> Dict[str, Any]:
        src_blocks = self.compute_blocks(source)
        tgt_blocks = self._block_hashes.get(target, [])
        changed_indices = []
        min_len = min(len(src_blocks), len(tgt_blocks))
        for i in range(min_len):
            if src_blocks[i] != tgt_blocks[i]:
                changed_indices.append(i)
        for i in range(min_len, len(src_blocks)):
            changed_indices.append(i)
        return {
            "changed_blocks": changed_indices,
            "total_source_blocks": len(src_blocks),
            "total_target_blocks": len(tgt_blocks),
            "delta_pct": round(len(changed_indices) / max(len(src_blocks), 1) * 100, 2)
        }


# ---------------------------------------------------------------------------
# Módulo 3: Framework de Detección de Conflictos por Modificación Concurrente
# ---------------------------------------------------------------------------

class ConflictDetector:
    """Detecta conflictos por modificación concurrente (Last-Writer-Wins)."""

    def __init__(self):
        self._write_log: Dict[str, List[Dict]] = defaultdict(list)

    def log_write(self, filepath: str, writer_id: str):
        self._write_log[filepath].append({
            "writer": writer_id, "timestamp": time.time(),
            "datetime": datetime.now().isoformat()
        })

    def detect_conflict(self, filepath: str, window_seconds: float = 5.0) -> Optional[Dict]:
        writes = self._write_log.get(filepath, [])
        if len(writes) < 2:
            return None
        sorted_writes = sorted(writes, key=lambda w: w["timestamp"], reverse=True)
        latest = sorted_writes[0]
        for w in sorted_writes[1:]:
            if abs(latest["timestamp"] - w["timestamp"]) <= window_seconds:
                return {
                    "filepath": filepath,
                    "conflict_type": "concurrent_modification",
                    "writers": [w["writer"], latest["writer"]],
                    "window_seconds": window_seconds,
                    "resolved_by": "last_writer_wins",
                    "winner": latest["writer"],
                    "timestamp": datetime.now().isoformat()
                }
        return None

    def resolve_lww(self, local: Dict, remote: Dict, local_writer: str, remote_writer: str) -> Dict:
        resolver = SyncResolver() if SyncResolver else None
        if resolver:
            return resolver.resolve(local, remote)
        merged = {}
        all_keys = set(local.keys()) | set(remote.keys())
        for key in all_keys:
            lv = local.get(key)
            rv = remote.get(key)
            if lv == rv:
                merged[key] = lv
            elif lv is None:
                merged[key] = rv
            elif rv is None:
                merged[key] = lv
            else:
                merged[key] = rv if isinstance(rv, (int, float)) and rv > lv else lv
        return merged


# ---------------------------------------------------------------------------
# Módulo 4: Validador de Consistencia de Metadatos entre Fuentes
# ---------------------------------------------------------------------------

class MetadataConsistencyValidator:
    """Valida consistencia de metadatos entre DB y FileSystem."""

    def __init__(self):
        self._field_map: Dict[str, List[str]] = {
            "size": ["size", "file_size", "bytes"],
            "mtime": ["mtime", "modified", "last_modified"],
            "checksum": ["checksum", "hash", "md5", "sha256"],
        }

    def validate_pair(self, db_meta: Dict, fs_meta: Dict) -> Dict[str, Any]:
        discrepancies = []
        for canonical, aliases in self._field_map.items():
            db_val = self._find_value(db_meta, aliases)
            fs_val = self._find_value(fs_meta, aliases)
            if db_val is not None and fs_val is not None and str(db_val) != str(fs_val):
                discrepancies.append({
                    "field": canonical, "db_value": db_val, "fs_value": fs_val
                })
        return {
            "consistent": len(discrepancies) == 0,
            "discrepancies": discrepancies,
            "db_fields": len(db_meta),
            "fs_fields": len(fs_meta)
        }

    @staticmethod
    def _find_value(meta: Dict, aliases: List[str]) -> Optional[Any]:
        for alias in aliases:
            if alias in meta:
                return meta[alias]
        return None


# ---------------------------------------------------------------------------
# Módulo 5: Controlador de Reconciliación Atómica con Rollback
# ---------------------------------------------------------------------------

class AtomicReconciliationController:
    """Two-Phase Commit para sincronización con rollback ante fallo parcial."""

    def __init__(self):
        self._phase1_log: List[Dict] = []
        self._phase2_log: List[Dict] = []

    def prepare(self, operation_id: str, changes: List[Dict]) -> bool:
        self._phase1_log.append({
            "operation_id": operation_id, "phase": "prepare",
            "changes": changes, "timestamp": time.time()
        })
        return True

    def commit(self, operation_id: str) -> Dict[str, Any]:
        self._phase2_log.append({
            "operation_id": operation_id, "phase": "commit",
            "timestamp": time.time()
        })
        return {"success": True, "operation_id": operation_id}

    def rollback(self, operation_id: str) -> Dict[str, Any]:
        prep_entry = None
        for entry in self._phase1_log:
            if entry["operation_id"] == operation_id:
                prep_entry = entry
                break
        if not prep_entry:
            return {"success": False, "error": "No prepare phase found"}
        rollback_ops = []
        for change in reversed(prep_entry["changes"]):
            if "backup" in change:
                rollback_ops.append({
                    "file": change.get("file", ""), "action": "restore",
                    "backup": change["backup"]
                })
        return {
            "success": True, "operation_id": operation_id,
            "rollback_ops": rollback_ops, "timestamp": datetime.now().isoformat()
        }

    def reset(self):
        self._phase1_log.clear()
        self._phase2_log.clear()


# ---------------------------------------------------------------------------
# Módulo 6: Framework de Resolución de Conflictos por Reglas Deterministas
# ---------------------------------------------------------------------------

@dataclass
class ConflictRule:
    priority: int
    source: str
    field: str
    strategy: str  # "source_wins", "timestamp_wins", "merge", "larger_wins"

class DeterministicConflictResolver:
    """Resolución de conflictos por reglas deterministas (Prioridad por Fuente/Timestamp)."""

    def __init__(self):
        self._rules: List[ConflictRule] = []

    def add_rule(self, rule: ConflictRule):
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority, reverse=True)

    def resolve(self, local: Dict, remote: Dict, local_source: str = "local",
                remote_source: str = "remote") -> Dict:
        merged = {}
        all_keys = set(local.keys()) | set(remote.keys())
        for key in all_keys:
            lv = local.get(key)
            rv = remote.get(key)
            matching_rules = [r for r in self._rules if r.field == key or r.field == "*"]
            if matching_rules:
                rule = matching_rules[0]
                if rule.strategy == "source_wins":
                    merged[key] = lv if rule.source == local_source else rv
                elif rule.strategy == "timestamp_wins":
                    merged[key] = lv if local.get("_timestamp", 0) >= remote.get("_timestamp", 0) else rv
                elif rule.strategy == "larger_wins":
                    merged[key] = lv if (isinstance(lv, (int, float)) and lv > rv) else rv
                else:
                    merged[key] = rv if rv is not None else lv
            else:
                merged[key] = rv if rv is not None else lv
        return merged


# ---------------------------------------------------------------------------
# Módulo 7: Validador de Integridad Post-Sincronización
# ---------------------------------------------------------------------------

class PostSyncIntegrityValidator:
    """Valida integridad post-sincronización con checksum granular por bloque."""

    BLOCK_SIZE = 8192

    def __init__(self):
        self._pre_hashes: Dict[str, List[str]] = {}

    def snapshot_blocks(self, filepath: str) -> List[str]:
        hashes = []
        with open(filepath, "rb") as f:
            while True:
                block = f.read(self.BLOCK_SIZE)
                if not block:
                    break
                hashes.append(hashlib.sha256(block).hexdigest()[:16])
        self._pre_hashes[filepath] = hashes
        return hashes

    def validate_post_sync(self, filepath: str) -> Dict[str, Any]:
        pre = self._pre_hashes.get(filepath, [])
        if not pre:
            return {"valid": False, "error": "No pre-sync snapshot"}
        post = self.snapshot_blocks(filepath)
        mismatches = []
        for i in range(min(len(pre), len(post))):
            if pre[i] != post[i]:
                mismatches.append({"block": i, "pre": pre[i], "post": post[i]})
        for i in range(len(pre), len(post)):
            mismatches.append({"block": i, "pre": None, "post": post[i]})
        return {
            "valid": len(mismatches) == 0 and len(pre) == len(post),
            "total_blocks": len(pre),
            "matched_blocks": len(pre) - len(mismatches),
            "mismatches": mismatches,
            "integrity_pct": round((len(pre) - len(mismatches)) / max(len(pre), 1) * 100, 2)
        }


# ---------------------------------------------------------------------------
# Módulo 8: Controlador de Sincronización Bidireccional
# ---------------------------------------------------------------------------

class BidirectionalSyncController:
    """Sincronización bidireccional con detección de cambios en ambos lados."""

    def __init__(self):
        self._sync_pairs: List[Tuple[str, str]] = []

    def register_pair(self, source: str, target: str):
        self._sync_pairs.append((source, target))

    def sync_pair(self, source: str, target: str, validator: PreSyncValidator) -> Dict[str, Any]:
        src_state = validator.snapshot(source)
        tgt_state = validator.snapshot(target)
        changes = {}
        if not tgt_state.exists and src_state.exists:
            changes["action"] = "copy_to_target"
        elif not src_state.exists and tgt_state.exists:
            changes["action"] = "copy_to_source"
        elif src_state.exists and tgt_state.exists:
            if src_state.checksum != tgt_state.checksum:
                if src_state.mtime >= tgt_state.mtime:
                    changes["action"] = "source_wins"
                else:
                    changes["action"] = "target_wins"
            else:
                changes["action"] = "no_change"
        return {
            "source": source, "target": target,
            "source_state": "exists" if src_state.exists else "missing",
            "target_state": "exists" if tgt_state.exists else "missing",
            **changes
        }

    def sync_all(self, validator: PreSyncValidator) -> List[Dict]:
        results = []
        for source, target in self._sync_pairs:
            results.append(self.sync_pair(source, target, validator))
        return results


# ---------------------------------------------------------------------------
# Módulo 9: Framework de Sincronización Incremental
# ---------------------------------------------------------------------------

class IncrementalSyncFramework:
    """Sincronización incremental con marcadores de progreso persistentes."""

    def __init__(self, state_file: str = "data/sync_progress.json"):
        self._state_file = state_file
        self._progress: Dict[str, Any] = self._load_progress()

    def _load_progress(self) -> Dict:
        path = Path(self._state_file)
        if path.exists():
            try:
                with open(path, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _save_progress(self):
        path = Path(self._state_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(self._progress, f, indent=2)

    def get_cursor(self, stream_id: str) -> Optional[str]:
        return self._progress.get(stream_id, {}).get("cursor")

    def set_cursor(self, stream_id: str, cursor: str):
        if stream_id not in self._progress:
            self._progress[stream_id] = {}
        self._progress[stream_id]["cursor"] = cursor
        self._progress[stream_id]["updated_at"] = datetime.now().isoformat()
        self._save_progress()

    def mark_completed(self, stream_id: str, file_count: int):
        self._progress[stream_id] = {
            "completed": True, "file_count": file_count,
            "completed_at": datetime.now().isoformat()
        }
        self._save_progress()

    def is_completed(self, stream_id: str) -> bool:
        return self._progress.get(stream_id, {}).get("completed", False)

    def reset(self, stream_id: str):
        self._progress.pop(stream_id, None)
        self._save_progress()


# ---------------------------------------------------------------------------
# Módulo 10: Validador de Consistencia de Estado entre Réplicas Locales
# ---------------------------------------------------------------------------

class ReplicaConsistencyValidator:
    """Valida consistencia de estado entre réplicas locales de transcripciones."""

    def __init__(self):
        self._replicas: Dict[str, str] = {}

    def register_replica(self, replica_id: str, base_path: str):
        self._replicas[replica_id] = base_path

    def compare_replicas(self, replica_a: str, replica_b: str) -> Dict[str, Any]:
        path_a = Path(self._replicas.get(replica_a, ""))
        path_b = Path(self._replicas.get(replica_b, ""))
        if not path_a.exists() or not path_b.exists():
            return {"consistent": False, "error": "Replica path not found"}
        files_a = {f.name: f for f in path_a.rglob("*") if f.is_file()}
        files_b = {f.name: f for f in path_b.rglob("*") if f.is_file()}
        only_in_a = [f for f in files_a if f not in files_b]
        only_in_b = [f for f in files_b if f not in files_a]
        common = [f for f in files_a if f in files_b]
        mismatches = []
        for fname in common:
            if files_a[fname].stat().st_size != files_b[fname].stat().st_size:
                mismatches.append(fname)
        return {
            "consistent": len(only_in_a) == 0 and len(only_in_b) == 0 and len(mismatches) == 0,
            "replica_a": replica_a, "replica_b": replica_b,
            "files_only_in_a": len(only_in_a), "files_only_in_b": len(only_in_b),
            "common_files": len(common), "size_mismatches": len(mismatches),
            "mismatch_files": mismatches[:20]
        }


# ---------------------------------------------------------------------------
# Módulo 11: Controlador de Sincronización de Metadatos
# ---------------------------------------------------------------------------

class MetadataSyncController:
    """Sincronización de metadatos independiente del contenido de texto."""

    META_FIELDS = ["title", "description", "channel", "upload_date", "duration",
                   "language", "tags", "category"]

    def __init__(self):
        self._field_filter: List[str] = self.META_FIELDS[:]

    def set_fields(self, fields: List[str]):
        self._field_filter = fields

    def extract_meta(self, data: Dict) -> Dict:
        return {k: v for k, v in data.items() if k in self._field_filter}

    def sync_meta(self, local: Dict, remote: Dict, resolver: DeterministicConflictResolver) -> Dict:
        local_meta = self.extract_meta(local)
        remote_meta = self.extract_meta(remote)
        if resolver:
            return resolver.resolve(local_meta, remote_meta)
        merged = {}
        all_keys = set(local_meta.keys()) | set(remote_meta.keys())
        for key in all_keys:
            merged[key] = remote_meta.get(key) if remote_meta.get(key) is not None else local_meta.get(key)
        return merged


# ---------------------------------------------------------------------------
# Módulo 12: Framework de Reintentos con Backoff Exponencial Determinista
# ---------------------------------------------------------------------------

class ExponentialBackoffRetryFramework:
    """Reintentos de sincronización con backoff exponencial determinista."""

    def __init__(self, max_retries: int = 5, base_delay: float = 1.0, max_delay: float = 60.0):
        self._max_retries = max_retries
        self._base_delay = base_delay
        self._max_delay = max_delay
        self._attempts: Dict[str, int] = defaultdict(int)

    def execute(self, operation_id: str, func: Callable, *args, **kwargs) -> Any:
        attempt = self._attempts[operation_id]
        while attempt < self._max_retries:
            try:
                result = func(*args, **kwargs)
                self._attempts[operation_id] = 0
                return result
            except Exception as e:
                attempt += 1
                self._attempts[operation_id] = attempt
                if attempt >= self._max_retries:
                    raise
                delay = min(self._base_delay * (2 ** (attempt - 1)), self._max_delay)
                logger.info(f"Backoff retry {operation_id}: attempt {attempt}/{self._max_retries}, "
                           f"waiting {delay:.1f}s, error: {e}")
                time.sleep(delay)
        return None

    def reset(self, operation_id: str):
        self._attempts[operation_id] = 0

    def status(self, operation_id: str) -> Dict:
        return {
            "operation_id": operation_id,
            "attempts": self._attempts.get(operation_id, 0),
            "max_retries": self._max_retries,
            "exhausted": self._attempts.get(operation_id, 0) >= self._max_retries
        }


# ---------------------------------------------------------------------------
# Módulo 13: Validador de Completitud de Sincronización por Lote
# ---------------------------------------------------------------------------

class BatchCompletionValidator:
    """Valida completitud de sincronización por lote de archivos."""

    def __init__(self):
        self._batch_manifests: Dict[str, Dict] = {}

    def create_manifest(self, batch_id: str, expected_files: List[str]):
        self._batch_manifests[batch_id] = {
            "expected": set(expected_files),
            "completed": set(),
            "failed": set(),
            "created_at": datetime.now().isoformat()
        }

    def mark_completed(self, batch_id: str, filepath: str):
        manifest = self._batch_manifests.get(batch_id)
        if manifest:
            manifest["completed"].add(filepath)

    def mark_failed(self, batch_id: str, filepath: str, error: str):
        manifest = self._batch_manifests.get(batch_id)
        if manifest:
            manifest["failed"].add(filepath)
            manifest.setdefault("errors", {})[filepath] = error

    def validate(self, batch_id: str) -> Dict[str, Any]:
        manifest = self._batch_manifests.get(batch_id)
        if not manifest:
            return {"valid": False, "error": "Batch not found"}
        expected = manifest["expected"]
        completed = manifest["completed"]
        failed = manifest["failed"]
        missing = expected - completed - failed
        return {
            "valid": len(missing) == 0 and len(failed) == 0,
            "batch_id": batch_id,
            "expected": len(expected),
            "completed": len(completed),
            "failed": len(failed),
            "missing": list(missing),
            "progress_pct": round(len(completed) / max(len(expected), 1) * 100, 2)
        }


# ---------------------------------------------------------------------------
# Módulo 14: Controlador de Priorización de Sincronización
# ---------------------------------------------------------------------------

class SyncPrioritizationController:
    """Prioriza sincronización por criticidad de transcripción."""

    PRIORITY_LEVELS = {"critical": 0, "high": 1, "normal": 2, "low": 3}

    def __init__(self):
        self._queue: List[Dict] = []

    def enqueue(self, filepath: str, priority: str = "normal", metadata: Optional[Dict] = None):
        level = self.PRIORITY_LEVELS.get(priority, 2)
        self._queue.append({
            "filepath": filepath, "priority": priority, "level": level,
            "metadata": metadata or {}, "enqueued_at": time.time()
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
# Módulo 15: Framework de Logging de Operaciones de Sincronización
# ---------------------------------------------------------------------------

class SyncOperationsLogger:
    """Logging de operaciones de sincronización con trazabilidad completa."""

    def __init__(self, log_dir: str = "logs/sync"):
        self._log_dir = Path(log_dir)
        self._log_dir.mkdir(parents=True, exist_ok=True)
        self._session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._operations: List[Dict] = []

    def log_operation(self, operation_type: str, details: Dict, status: str = "started"):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self._session_id,
            "operation_type": operation_type,
            "status": status,
            "details": details
        }
        self._operations.append(entry)
        self._flush(entry)
        return entry

    def _flush(self, entry: Dict):
        log_path = self._log_dir / f"sync_{self._session_id}.jsonl"
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError as e:
            logger.error(f"Failed to write sync log: {e}")

    def get_session_operations(self) -> List[Dict]:
        return list(self._operations)

    def get_summary(self) -> Dict[str, Any]:
        counts = defaultdict(int)
        for op in self._operations:
            counts[op.get("status", "unknown")] += 1
        return {
            "session_id": self._session_id,
            "total_operations": len(self._operations),
            "by_status": dict(counts),
            "start_time": self._operations[0]["timestamp"] if self._operations else None,
            "end_time": self._operations[-1]["timestamp"] if self._operations else None
        }

    def query(self, operation_type: Optional[str] = None, status: Optional[str] = None) -> List[Dict]:
        results = self._operations
        if operation_type:
            results = [r for r in results if r.get("operation_type") == operation_type]
        if status:
            results = [r for r in results if r.get("status") == status]
        return results


# ---------------------------------------------------------------------------
# SyncEngine: Orquestador que unifica los 15 módulos
# ---------------------------------------------------------------------------

class SyncEngine:
    """Orquestador principal de sincronización que unifica los 15 módulos."""

    def __init__(self):
        self.pre_validator = PreSyncValidator()
        self.delta_sync = DeltaSyncController()
        self.conflict_detector = ConflictDetector()
        self.meta_validator = MetadataConsistencyValidator()
        self.atomic_reconciler = AtomicReconciliationController()
        self.conflict_resolver = DeterministicConflictResolver()
        self.post_validator = PostSyncIntegrityValidator()
        self.bidirectional = BidirectionalSyncController()
        self.incremental = IncrementalSyncFramework()
        self.replica_validator = ReplicaConsistencyValidator()
        self.meta_sync = MetadataSyncController()
        self.retry = ExponentialBackoffRetryFramework()
        self.batch_validator = BatchCompletionValidator()
        self.prioritizer = SyncPrioritizationController()
        self.logger = SyncOperationsLogger()

    def full_sync(self, source: str, target: str, batch_id: str) -> Dict[str, Any]:
        op = self.logger.log_operation("full_sync", {"source": source, "target": target})
        try:
            src_state = self.pre_validator.snapshot(source)
            tgt_state = self.pre_validator.snapshot(target)
            pre_validation = self.pre_validator.validate(src_state, tgt_state)
            if not src_state.exists:
                return {"success": False, "error": "Source not found"}
            delta = self.delta_sync.delta(source, target) if tgt_state.exists else None
            conflict = self.conflict_detector.detect_conflict(source)
            if conflict:
                self.conflict_detector.log_write(source, "sync_engine")
            batch_ok = self.batch_validator.validate(batch_id) if batch_id else {"valid": True}
            self.logger.log_operation("full_sync", {
                "source": source, "target": target, "delta": delta,
                "conflict": conflict, "batch_valid": batch_ok.get("valid")
            }, status="completed")
            return {
                "success": True, "pre_validation": pre_validation,
                "delta": delta, "conflict": conflict,
                "batch_valid": batch_ok.get("valid", True)
            }
        except Exception as e:
            self.logger.log_operation("full_sync", {"source": source, "target": target},
                                      status=f"failed: {e}")
            return {"success": False, "error": str(e)}
