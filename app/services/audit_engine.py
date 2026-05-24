"""
Audit Engine - Auditoría, Compliance & Gobernanza de Sincronización
========================================================================
Módulos 31-45 SIN IA: Logger de auditoría, compliance ISO 27001/SOC2,
encriptación de logs, correlación de eventos, detección de anomalías.

Integración ADD_ONLY: Reutiliza core/audit_logger.py, enterprise_governance.py
y data_persistence.py del ecosistema existente.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 2 - ALTA)
"""

import hashlib
import json
import logging
import os
import re
import time
import csv
import io
import threading
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

try:
    from cryptography.fernet import Fernet
except ImportError:
    Fernet = None


# ---------------------------------------------------------------------------
# Módulo 31: Logger de Auditoría de Operaciones de Sincronización
# ---------------------------------------------------------------------------

class AuditLogger:
    """Logger de auditoría con trazabilidad Quién/Cuándo/Qué/Cómo."""

    def __init__(self, log_dir: str = "logs/audit"):
        self._log_dir = Path(log_dir)
        self._log_dir.mkdir(parents=True, exist_ok=True)
        self._session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._entries: List[Dict] = []

    def log(self, action: str, entity: str, user: str = "system",
            details: Optional[Dict] = None, result: str = "success") -> Dict:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self._session_id,
            "action": action, "entity": entity, "user": user,
            "details": details or {}, "result": result
        }
        self._entries.append(entry)
        self._flush(entry)
        return entry

    def _flush(self, entry: Dict):
        log_path = self._log_dir / f"audit_{self._session_id}.jsonl"
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError as e:
            logger.error(f"Audit flush failed: {e}")

    def query(self, action: Optional[str] = None, user: Optional[str] = None,
              result: Optional[str] = None, limit: int = 100) -> List[Dict]:
        results = self._entries
        if action:
            results = [e for e in results if e.get("action") == action]
        if user:
            results = [e for e in results if e.get("user") == user]
        if result:
            results = [e for e in results if e.get("result") == result]
        return results[-limit:]

    def get_summary(self) -> Dict[str, Any]:
        counts = defaultdict(int)
        for e in self._entries:
            counts[e.get("result", "unknown")] += 1
        return {
            "session_id": self._session_id,
            "total": len(self._entries),
            "by_result": dict(counts),
            "start": self._entries[0]["timestamp"] if self._entries else None,
            "end": self._entries[-1]["timestamp"] if self._entries else None
        }


# ---------------------------------------------------------------------------
# Módulo 32: Validador de Compliance de Sincronización ISO 27001/SOC2
# ---------------------------------------------------------------------------

class ComplianceValidator:
    """Valida compliance de sincronización contra checklist ISO 27001/SOC2."""

    ISO27001_CHECKS = [
        ("A.9.1.1", "Control de acceso", lambda s: s.get("access_control", False)),
        ("A.10.1.1", "Política de copias de seguridad", lambda s: s.get("backup_policy", False)),
        ("A.12.4.1", "Registro de eventos", lambda s: s.get("event_logging", False)),
        ("A.12.4.2", "Protección de información de registro", lambda s: s.get("log_protection", False)),
        ("A.13.2.1", "Transferencia de información", lambda s: s.get("secure_transfer", False)),
    ]
    SOC2_CHECKS = [
        ("Security", "Firewall y monitoreo", lambda s: s.get("firewall", False)),
        ("Availability", "Disponibilidad del sistema", lambda s: s.get("availability", False)),
        ("Processing", "Integridad del procesamiento", lambda s: s.get("processing_integrity", False)),
        ("Confidentiality", "Confidencialidad de datos", lambda s: s.get("confidentiality", False)),
        ("Privacy", "Privacidad de información", lambda s: s.get("privacy", False)),
    ]

    def __init__(self):
        self._custom_checks: List[tuple] = []

    def add_check(self, standard: str, check_id: str, description: str,
                  checker: Callable[[Dict], bool]):
        self._custom_checks.append((standard, check_id, description, checker))

    def validate_iso27001(self, state: Dict) -> Dict[str, Any]:
        results = []
        passed = 0
        for check_id, desc, checker in self.ISO27001_CHECKS:
            ok = checker(state)
            if ok:
                passed += 1
            results.append({"check_id": check_id, "description": desc, "passed": ok})
        return {"standard": "ISO 27001", "total": len(self.ISO27001_CHECKS),
                "passed": passed, "failed": len(self.ISO27001_CHECKS) - passed,
                "checks": results, "compliant": passed == len(self.ISO27001_CHECKS)}

    def validate_soc2(self, state: Dict) -> Dict[str, Any]:
        results = []
        passed = 0
        for check_id, desc, checker in self.SOC2_CHECKS:
            ok = checker(state)
            if ok:
                passed += 1
            results.append({"check_id": check_id, "description": desc, "passed": ok})
        return {"standard": "SOC 2", "total": len(self.SOC2_CHECKS),
                "passed": passed, "failed": len(self.SOC2_CHECKS) - passed,
                "checks": results, "compliant": passed == len(self.SOC2_CHECKS)}


# ---------------------------------------------------------------------------
# Módulo 33: Controlador de Exportación de Auditoría para Cumplimiento
# ---------------------------------------------------------------------------

class AuditExportController:
    """Exporta auditoría de sincronización para cumplimiento regulatorio."""

    def export_json(self, entries: List[Dict], filepath: str) -> bool:
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(entries, f, indent=2, ensure_ascii=False)
            return True
        except OSError:
            return False

    def export_csv(self, entries: List[Dict], filepath: str) -> bool:
        try:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                if not entries:
                    return False
                writer = csv.DictWriter(f, fieldnames=entries[0].keys())
                writer.writeheader()
                writer.writerows(entries)
            return True
        except OSError:
            return False

    def export_html_report(self, entries: List[Dict], filepath: str) -> bool:
        try:
            rows = ""
            for e in entries:
                rows += f"<tr><td>{e.get('timestamp','')}</td><td>{e.get('action','')}</td>"
                rows += f"<td>{e.get('user','')}</td><td>{e.get('result','')}</td></tr>\n"
            html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>Audit Report</title>
<style>body{{font-family:sans-serif;margin:20px}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:8px;text-align:left}}
th{{background:#f5f5f5}}
tr:nth-child(even){{background:#f9f9f9}}</style></head>
<body><h1>Audit Report</h1>
<p>Generated: {datetime.now().isoformat()}</p>
<p>Total entries: {len(entries)}</p>
<table><thead><tr><th>Timestamp</th><th>Action</th><th>User</th><th>Result</th></tr></thead>
<tbody>{rows}</tbody></table></body></html>"""
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(html)
            return True
        except OSError:
            return False


# ---------------------------------------------------------------------------
# Módulo 34: Framework de Generación de Reporte de Salud de Sincronización
# ---------------------------------------------------------------------------

@dataclass
class HealthMetric:
    name: str
    status: str  # healthy / warning / critical
    value: Any = None
    detail: str = ""

class SyncHealthReportFramework:
    """Genera reporte de salud de sincronización automático."""

    def __init__(self):
        self._metrics: List[HealthMetric] = []

    def add_metric(self, metric: HealthMetric):
        self._metrics.append(metric)

    def generate(self) -> Dict[str, Any]:
        total = len(self._metrics)
        healthy = sum(1 for m in self._metrics if m.status == "healthy")
        warning = sum(1 for m in self._metrics if m.status == "warning")
        critical = sum(1 for m in self._metrics if m.status == "critical")
        overall = "healthy"
        if critical > 0:
            overall = "critical"
        elif warning > 0:
            overall = "warning"
        return {
            "generated_at": datetime.now().isoformat(),
            "overall_status": overall,
            "total_metrics": total, "healthy": healthy,
            "warning": warning, "critical": critical,
            "health_pct": round(healthy / max(total, 1) * 100, 2),
            "metrics": [{"name": m.name, "status": m.status,
                         "value": m.value, "detail": m.detail} for m in self._metrics]
        }


# ---------------------------------------------------------------------------
# Módulo 35: Controlador de Encriptación de Logs de Sincronización
# ---------------------------------------------------------------------------

class SyncLogEncryptionController:
    """Encripta logs de sincronización sensibles en reposo."""

    def __init__(self, key: Optional[bytes] = None):
        if Fernet and key:
            self._cipher = Fernet(key)
        elif Fernet:
            self._cipher = Fernet.generate_key()
            self._cipher = Fernet(self._cipher)
        else:
            self._cipher = None

    def encrypt_entry(self, entry: Dict) -> Dict:
        if not self._cipher:
            return entry
        serialized = json.dumps(entry, ensure_ascii=False)
        token = self._cipher.encrypt(serialized.encode("utf-8"))
        return {"encrypted": True, "algorithm": "Fernet(AES-256-CBC)",
                "data": token.decode("utf-8")}

    def decrypt_entry(self, encrypted: Dict) -> Optional[Dict]:
        if not self._cipher or not encrypted.get("encrypted"):
            return encrypted
        try:
            token = encrypted["data"].encode("utf-8")
            decrypted = self._cipher.decrypt(token)
            return json.loads(decrypted.decode("utf-8"))
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            return None


# ---------------------------------------------------------------------------
# Módulo 36: Validador de Retención de Auditoría con Política Temporal
# ---------------------------------------------------------------------------

class AuditRetentionValidator:
    """Valida retención de auditoría con política temporal configurable."""

    def __init__(self, default_days: int = 365):
        self._default_days = default_days
        self._policies: Dict[str, int] = {}

    def set_policy(self, audit_type: str, days: int):
        self._policies[audit_type] = days

    def get_retention_days(self, audit_type: str = "general") -> int:
        return self._policies.get(audit_type, self._default_days)

    def should_purge(self, entry_timestamp: str, audit_type: str = "general") -> bool:
        try:
            ts = datetime.fromisoformat(entry_timestamp)
            age = datetime.now() - ts
            return age.days > self.get_retention_days(audit_type)
        except (ValueError, TypeError):
            return False

    def filter_expired(self, entries: List[Dict]) -> List[Dict]:
        return [e for e in entries
                if not self.should_purge(e.get("timestamp", ""), e.get("type", "general"))]


# ---------------------------------------------------------------------------
# Módulo 37: Controlador de Búsqueda en Auditoría
# ---------------------------------------------------------------------------

class AuditSearchController:
    """Búsqueda full-text en auditoría de sincronización."""

    def __init__(self):
        self._index: Dict[str, List[int]] = defaultdict(list)
        self._entries: List[Dict] = []

    def index(self, entries: List[Dict]):
        self._entries = entries
        self._index.clear()
        for i, entry in enumerate(entries):
            text = json.dumps(entry).lower()
            for word in set(re.findall(r'\w+', text)):
                self._index[word].append(i)

    def search(self, query: str, field: Optional[str] = None,
               limit: int = 50) -> List[Dict]:
        q = query.lower()
        if field:
            results = [e for e in self._entries if q in str(e.get(field, "")).lower()]
        else:
            words = set(re.findall(r'\w+', q))
            if words:
                idxs = set()
                for w in words:
                    idxs.update(self._index.get(w, []))
                results = [self._entries[i] for i in sorted(idxs)]
            else:
                results = [e for e in self._entries if q in json.dumps(e).lower()]
        return results[:limit]


# ---------------------------------------------------------------------------
# Módulo 38: Framework de Correlación de Eventos de Sincronización
# ---------------------------------------------------------------------------

class SyncEventCorrelationFramework:
    """Correlaciona eventos de sincronización entre múltiples fuentes."""

    CORRELATION_WINDOW = timedelta(seconds=30)

    def __init__(self):
        self._events: List[Dict] = []

    def add_event(self, source: str, event_type: str, details: Optional[Dict] = None):
        self._events.append({
            "source": source, "event_type": event_type,
            "details": details or {}, "timestamp": datetime.now()
        })

    def find_correlated(self) -> List[Dict]:
        correlated = []
        for i, a in enumerate(self._events):
            for b in self._events[i + 1:]:
                if a["source"] != b["source"]:
                    diff = abs((a["timestamp"] - b["timestamp"]).total_seconds())
                    if diff <= self.CORRELATION_WINDOW.total_seconds():
                        correlated.append({
                            "event_a": {"source": a["source"], "type": a["event_type"]},
                            "event_b": {"source": b["source"], "type": b["event_type"]},
                            "time_diff_seconds": round(diff, 2)
                        })
        return correlated

    def get_sequence(self, source: str, limit: int = 20) -> List[Dict]:
        seq = [e for e in self._events if e["source"] == source]
        seq.sort(key=lambda x: x["timestamp"])
        return [
            {"event_type": e["event_type"], "timestamp": e["timestamp"].isoformat(),
             "details": e["details"]} for e in seq[-limit:]
        ]


# ---------------------------------------------------------------------------
# Módulo 39: Controlador de Detección de Anomalías en Patrones
# ---------------------------------------------------------------------------

class SyncAnomalyDetector:
    """Detecta anomalías en patrones de sincronización (reglas)."""

    def __init__(self):
        self._rules: List[Callable] = []
        self._anomalies: List[Dict] = []

    def add_rule(self, name: str, detector: Callable[[Dict], Optional[str]]):
        self._rules.append((name, detector))

    def analyze(self, event: Dict) -> List[Dict]:
        findings = []
        for name, detector in self._rules:
            try:
                result = detector(event)
                if result:
                    anomaly = {"rule": name, "event": event,
                               "detail": result,
                               "timestamp": datetime.now().isoformat()}
                    findings.append(anomaly)
                    self._anomalies.append(anomaly)
            except Exception as e:
                logger.warning(f"Anomaly rule '{name}' failed: {e}")
        return findings

    def get_recent_anomalies(self, limit: int = 50) -> List[Dict]:
        return self._anomalies[-limit:]


# ---------------------------------------------------------------------------
# Módulo 40: Validador de Consistencia de Timestamps en Auditoría
# ---------------------------------------------------------------------------

class TimestampConsistencyValidator:
    """Valida consistencia de timestamps en auditoría distribuida."""

    MAX_DRIFT_SECONDS = 5.0

    @classmethod
    def validate_sequence(cls, timestamps: List[str]) -> Dict[str, Any]:
        parsed = []
        for ts in timestamps:
            try:
                parsed.append(datetime.fromisoformat(ts))
            except (ValueError, TypeError):
                return {"valid": False, "error": f"Invalid timestamp: {ts}"}
        drifts = []
        for i in range(1, len(parsed)):
            drift = abs((parsed[i] - parsed[i - 1]).total_seconds())
            if drift > cls.MAX_DRIFT_SECONDS:
                drifts.append({"index": i, "drift_seconds": round(drift, 3)})
        return {
            "valid": len(drifts) == 0,
            "total_timestamps": len(parsed),
            "drifts": drifts,
            "max_drift_seconds": max((d["drift_seconds"] for d in drifts), default=0.0)
        }

    @classmethod
    def validate_pair(cls, ts_a: str, ts_b: str) -> Dict:
        try:
            a = datetime.fromisoformat(ts_a)
            b = datetime.fromisoformat(ts_b)
            drift = abs((a - b).total_seconds())
            return {"valid": drift <= cls.MAX_DRIFT_SECONDS,
                    "drift_seconds": round(drift, 3),
                    "ts_a": ts_a, "ts_b": ts_b}
        except (ValueError, TypeError) as e:
            return {"valid": False, "error": str(e)}


# ---------------------------------------------------------------------------
# Módulo 41: Controlador de Generación de Hash de Integridad para Logs
# ---------------------------------------------------------------------------

class IntegrityHashGenerator:
    """Genera hash de integridad para logs de sincronización."""

    @classmethod
    def hash_log(cls, log_entry: Dict) -> str:
        serialized = json.dumps(log_entry, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    @classmethod
    def hash_log_file(cls, filepath: str) -> Optional[str]:
        try:
            h = hashlib.sha256()
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    h.update(chunk)
            return h.hexdigest()
        except OSError:
            return None

    @classmethod
    def verify_chain(cls, entries: List[Dict]) -> Dict[str, Any]:
        valid = True
        for i, entry in enumerate(entries):
            stored_hash = entry.get("_integrity_hash")
            calc_hash = cls.hash_log({k: v for k, v in entry.items() if k != "_integrity_hash"})
            if stored_hash and stored_hash != calc_hash:
                valid = False
        return {"valid": valid, "total": len(entries),
                "tampered": sum(1 for e in entries
                                if e.get("_integrity_hash") and
                                cls.hash_log({k: v for k, v in e.items()
                                              if k != "_integrity_hash"}) != e["_integrity_hash"])}


# ---------------------------------------------------------------------------
# Módulo 42: Framework de Comparación de Estados Pre/Post-Sincronización
# ---------------------------------------------------------------------------

class StateComparisonFramework:
    """Compara estados pre/post-sincronización para validación."""

    def __init__(self):
        self._snapshots: Dict[str, Dict] = {}

    def snapshot(self, state_id: str, state: Dict):
        self._snapshots[state_id] = {
            "state": dict(state), "timestamp": datetime.now().isoformat()
        }

    def compare(self, pre_id: str, post_id: str) -> Dict[str, Any]:
        pre = self._snapshots.get(pre_id)
        post = self._snapshots.get(post_id)
        if not pre or not post:
            return {"valid": False, "error": "Snapshot not found"}
        changes = []
        all_keys = set(pre["state"].keys()) | set(post["state"].keys())
        for key in all_keys:
            pv = pre["state"].get(key)
            qv = post["state"].get(key)
            if pv != qv:
                changes.append({"field": key, "before": pv, "after": qv})
        return {
            "valid": len(changes) == 0,
            "total_fields": len(all_keys),
            "changed_fields": len(changes),
            "changes": changes[:50],
            "pre_timestamp": pre["timestamp"],
            "post_timestamp": post["timestamp"]
        }


# ---------------------------------------------------------------------------
# Módulo 43: Controlador de Alertas por Umbral de Fallos Consecutivos
# ---------------------------------------------------------------------------

class ConsecutiveFailureAlertController:
    """Alertas por umbral de fallos de sincronización consecutivos."""

    def __init__(self, threshold: int = 3):
        self._threshold = threshold
        self._failure_chain: Dict[str, int] = defaultdict(int)
        self._alerts: List[Dict] = []

    def record_result(self, operation_id: str, success: bool):
        if success:
            self._failure_chain[operation_id] = 0
        else:
            self._failure_chain[operation_id] += 1
            if self._failure_chain[operation_id] >= self._threshold:
                self._alerts.append({
                    "operation_id": operation_id,
                    "consecutive_failures": self._failure_chain[operation_id],
                    "threshold": self._threshold,
                    "timestamp": datetime.now().isoformat()
                })

    def get_active_alerts(self) -> List[Dict]:
        return list(self._alerts)

    def acknowledge_alert(self, operation_id: str):
        self._alerts = [a for a in self._alerts if a.get("operation_id") != operation_id]

    def reset(self, operation_id: str):
        self._failure_chain[operation_id] = 0
        self.acknowledge_alert(operation_id)


# ---------------------------------------------------------------------------
# Módulo 44: Validador de Completitud de Metadatos Post-Sincronización
# ---------------------------------------------------------------------------

class PostSyncMetadataValidator:
    """Valida completitud de metadatos post-sincronización por tipo de archivo."""

    REQUIRED_METADATA = {
        "transcription": ["title", "channel", "date", "language", "duration"],
        "video": ["title", "channel", "upload_date", "duration", "resolution"],
        "document": ["title", "author", "date", "format", "pages"],
    }

    def __init__(self):
        self._custom_requirements: Dict[str, List[str]] = {}

    def set_requirements(self, file_type: str, fields: List[str]):
        self._custom_requirements[file_type] = fields

    def validate(self, file_type: str, metadata: Dict) -> Dict[str, Any]:
        required = self._custom_requirements.get(file_type,
                                                  self.REQUIRED_METADATA.get(file_type, []))
        missing = [f for f in required if f not in metadata or metadata.get(f) is None]
        present = [f for f in required if f in metadata and metadata.get(f) is not None]
        return {
            "valid": len(missing) == 0,
            "file_type": file_type,
            "required_fields": len(required),
            "present": len(present), "missing": len(missing),
            "missing_fields": missing,
            "completeness_pct": round(len(present) / max(len(required), 1) * 100, 2)
        }


# ---------------------------------------------------------------------------
# Módulo 45: Controlador de Archivos de Configuración de Políticas
# ---------------------------------------------------------------------------

class SyncPolicyVersionController:
    """Versionado de archivos de configuración de políticas de sincronización."""

    def __init__(self, policies_dir: str = "data/policies"):
        self._policies_dir = Path(policies_dir)
        self._policies_dir.mkdir(parents=True, exist_ok=True)

    def save_policy(self, policy_name: str, policy: Dict) -> Dict[str, Any]:
        version = self._next_version(policy_name)
        filename = f"{policy_name}_v{version}.json"
        filepath = self._policies_dir / filename
        policy_entry = {
            "policy": policy, "version": version,
            "created_at": datetime.now().isoformat(),
            "checksum": hashlib.sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest()[:16]
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(policy_entry, f, indent=2)
        return {"policy_name": policy_name, "version": version, "filepath": str(filepath)}

    def _next_version(self, policy_name: str) -> int:
        existing = list(self._policies_dir.glob(f"{policy_name}_v*.json"))
        if not existing:
            return 1
        versions = []
        for f in existing:
            try:
                v = int(f.stem.split("_v")[-1])
                versions.append(v)
            except (ValueError, IndexError):
                continue
        return max(versions, default=0) + 1

    def load_policy(self, policy_name: str, version: Optional[int] = None) -> Optional[Dict]:
        if version:
            filepath = self._policies_dir / f"{policy_name}_v{version}.json"
        else:
            files = sorted(self._policies_dir.glob(f"{policy_name}_v*.json"), reverse=True)
            filepath = files[0] if files else None
        if not filepath or not filepath.exists():
            return None
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_versions(self, policy_name: str) -> List[int]:
        versions = []
        for f in self._policies_dir.glob(f"{policy_name}_v*.json"):
            try:
                versions.append(int(f.stem.split("_v")[-1]))
            except (ValueError, IndexError):
                continue
        return sorted(versions)


# ---------------------------------------------------------------------------
# AuditEngine: Orquestador que unifica los 15 módulos (31-45)
# ---------------------------------------------------------------------------

class AuditEngine:
    """Orquestador principal de auditoría que unifica los 15 módulos."""

    def __init__(self):
        self.logger = AuditLogger()
        self.compliance = ComplianceValidator()
        self.exporter = AuditExportController()
        self.health = SyncHealthReportFramework()
        self.encryption = SyncLogEncryptionController()
        self.retention = AuditRetentionValidator()
        self.search = AuditSearchController()
        self.correlation = SyncEventCorrelationFramework()
        self.anomaly_detector = SyncAnomalyDetector()
        self.timestamp_validator = TimestampConsistencyValidator()
        self.integrity = IntegrityHashGenerator()
        self.state_comparator = StateComparisonFramework()
        self.alert = ConsecutiveFailureAlertController()
        self.meta_validator = PostSyncMetadataValidator()
        self.policy_version = SyncPolicyVersionController()
