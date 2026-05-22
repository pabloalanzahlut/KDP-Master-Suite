"""
Elite Corporate Features - Funcionalidades Corporativas de Alto Nivel
======================================================================
10 funcionalidades Elite Corporate para filtros, métricas, monitoreo,
cooldown y automatización.

Integración ADD_ONLY: Reutiliza NotificationRouter, db_manager, settings,
monitor_service, metrics, audit_logger, ToastNotification, treeviews.

Autor: KDP_MASTER AI Team
Version: 1.0.0
"""

import json
import logging
import re
import os
import time
import threading
import sqlite3
from typing import Dict, Any, Optional, List, Tuple, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


# ===========================================================================
# FEATURE 1: Dashboard de Métricas de Filtros
# ===========================================================================

@dataclass
class FilterMetricsSnapshot:
    accepted: int = 0
    rejected: int = 0
    false_negatives: int = 0
    total_evaluated: int = 0
    hits_by_keyword: Dict[str, int] = field(default_factory=dict)
    phase_breakdown: Dict[str, int] = field(default_factory=dict)

class FilterMetricsDashboard:
    """Dashboard de métricas de filtros: aceptados/rechazados por fase,
    tasa de falsos negativos, hits por keyword."""

    def __init__(self, db_path: str = "data/filter_metrics.db"):
        self.db_path = db_path
        self._lock = threading.Lock()
        self._init_db()
        self._cache: Dict[str, Any] = {}
        self._last_refresh = 0.0

    def _init_db(self):
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute('''CREATE TABLE IF NOT EXISTS filter_decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT,
                channel_name TEXT,
                phase TEXT,
                decision TEXT,
                reason TEXT,
                keyword_matched TEXT,
                timestamp TEXT,
                confidence REAL DEFAULT 1.0
            )''')
            conn.execute('''CREATE INDEX IF NOT EXISTS idx_filter_ts ON filter_decisions(timestamp)''')
            conn.execute('''CREATE INDEX IF NOT EXISTS idx_filter_decision ON filter_decisions(decision)''')
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"FilterMetricsDashboard DB init: {e}")

    def record_decision(self, video_id: str, channel: str, phase: str,
                        decision: str, reason: str = "", keyword: str = "",
                        confidence: float = 1.0):
        with self._lock:
            try:
                conn = sqlite3.connect(self.db_path)
                conn.execute('''INSERT INTO filter_decisions
                    (video_id, channel_name, phase, decision, reason, keyword_matched, timestamp, confidence)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                    (video_id, channel, phase, decision, reason, keyword,
                     datetime.now().isoformat(), confidence))
                conn.commit()
                conn.close()
                self._cache = {}
            except Exception as e:
                logger.error(f"record_decision error: {e}")

    def get_snapshot(self) -> FilterMetricsSnapshot:
        snap = FilterMetricsSnapshot()
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            for row in conn.execute("SELECT decision, COUNT(*) as cnt FROM filter_decisions GROUP BY decision"):
                if row["decision"] == "accepted":
                    snap.accepted = row["cnt"]
                elif row["decision"] == "rejected":
                    snap.rejected = row["cnt"]
            for row in conn.execute("SELECT phase, COUNT(*) as cnt FROM filter_decisions GROUP BY phase"):
                snap.phase_breakdown[row["phase"]] = row["cnt"]
            for row in conn.execute("SELECT keyword_matched, COUNT(*) as cnt FROM filter_decisions WHERE keyword_matched != '' GROUP BY keyword_matched ORDER BY cnt DESC LIMIT 20"):
                snap.hits_by_keyword[row["keyword_matched"]] = row["cnt"]
            snap.total_evaluated = snap.accepted + snap.rejected
            conn.close()
        except Exception as e:
            logger.error(f"get_snapshot error: {e}")
        return snap

    def get_false_negative_rate(self) -> float:
        snap = self.get_snapshot()
        if snap.total_evaluated == 0:
            return 0.0
        return snap.false_negatives / snap.total_evaluated

    def get_recent_decisions(self, limit: int = 50) -> List[Dict]:
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            rows = conn.execute('''SELECT * FROM filter_decisions ORDER BY timestamp DESC LIMIT ?''',
                                (limit,)).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception:
            return []

    def get_stats_summary(self) -> Dict[str, Any]:
        snap = self.get_snapshot()
        return {
            "accepted": snap.accepted,
            "rejected": snap.rejected,
            "total": snap.total_evaluated,
            "false_negative_rate": round(self.get_false_negative_rate() * 100, 2),
            "acceptance_rate": round((snap.accepted / max(snap.total_evaluated, 1)) * 100, 2),
            "top_keywords": dict(sorted(snap.hits_by_keyword.items(), key=lambda x: x[1], reverse=True)[:10]),
            "phases": snap.phase_breakdown,
        }


# ===========================================================================
# FEATURE 2: Logs de Cooldown por Canal & Próxima Ventana
# ===========================================================================

@dataclass
class CooldownEntry:
    channel: str
    last_notification: str
    next_allowed: str
    notifications_count: int = 0
    cooldown_minutes: int = 60

class CooldownLogger:
    """Registra y consulta cooldown por canal con próxima ventana disponible."""

    def __init__(self, default_cooldown_minutes: int = 60):
        self._entries: Dict[str, CooldownEntry] = {}
        self._default_cooldown = default_cooldown_minutes
        self._lock = threading.Lock()

    def record_notification(self, channel: str, cooldown_minutes: Optional[int] = None):
        with self._lock:
            now = datetime.now()
            cd = cooldown_minutes or self._default_cooldown
            next_allowed = now + timedelta(minutes=cd)
            if channel in self._entries:
                self._entries[channel].last_notification = now.isoformat()
                self._entries[channel].next_allowed = next_allowed.isoformat()
                self._entries[channel].notifications_count += 1
                self._entries[channel].cooldown_minutes = cd
            else:
                self._entries[channel] = CooldownEntry(
                    channel=channel,
                    last_notification=now.isoformat(),
                    next_allowed=next_allowed.isoformat(),
                    notifications_count=1,
                    cooldown_minutes=cd,
                )

    def can_notify(self, channel: str) -> bool:
        entry = self._entries.get(channel)
        if not entry:
            return True
        try:
            next_allowed = datetime.fromisoformat(entry.next_allowed)
            return datetime.now() >= next_allowed
        except (ValueError, TypeError):
            return True

    def get_cooldown_status(self, channel: str) -> Optional[Dict]:
        entry = self._entries.get(channel)
        if not entry:
            return None
        return {
            "channel": entry.channel,
            "last_notification": entry.last_notification,
            "next_allowed": entry.next_allowed,
            "cooldown_minutes": entry.cooldown_minutes,
            "notifications_count": entry.notifications_count,
            "can_notify": self.can_notify(channel),
        }

    def get_all_status(self) -> List[Dict]:
        return [self.get_cooldown_status(ch) for ch in self._entries]

    def get_channels_in_cooldown(self) -> List[str]:
        return [ch for ch in self._entries if not self.can_notify(ch)]

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_channels_tracked": len(self._entries),
            "in_cooldown": len(self.get_channels_in_cooldown()),
            "total_notifications": sum(e.notifications_count for e in self._entries.values()),
        }


# ===========================================================================
# FEATURE 3: Alertas de Rendimiento (Umbrales Dinámicos)
# ===========================================================================

class PerformanceAlert:
    """Evalúa rendimiento del filtro y dispara alertas si supera umbral."""

    def __init__(self, rejection_threshold: float = 50.0, window_size: int = 100):
        self._rejection_threshold = rejection_threshold
        self._window_size = window_size
        self._decisions: deque = deque(maxlen=window_size)
        self._alert_callbacks: List[Callable] = []
        self._alerts_triggered: List[Dict] = []

    def record_decision(self, accepted: bool):
        self._decisions.append(accepted)

    def get_rejection_rate(self) -> float:
        if not self._decisions:
            return 0.0
        rejected = sum(1 for d in self._decisions if not d)
        return (rejected / len(self._decisions)) * 100

    def check_and_alert(self) -> Optional[Dict]:
        rate = self.get_rejection_rate()
        if rate > self._rejection_threshold:
            alert = {
                "type": "FILTER_PERFORMANCE",
                "rejection_rate": round(rate, 2),
                "threshold": self._rejection_threshold,
                "window_size": len(self._decisions),
                "timestamp": datetime.now().isoformat(),
                "message": f"Filtro híbrido activa {rate:.1f}% de veces (umbral: {self._rejection_threshold}%)",
            }
            self._alerts_triggered.append(alert)
            for cb in self._alert_callbacks:
                try:
                    cb(alert)
                except Exception as e:
                    logger.warning(f"PerformanceAlert callback error: {e}")
            return alert
        return None

    def set_threshold(self, threshold: float):
        self._rejection_threshold = threshold

    def on_alert(self, callback: Callable):
        self._alert_callbacks.append(callback)

    def get_alert_history(self) -> List[Dict]:
        return self._alerts_triggered

    def get_stats(self) -> Dict[str, Any]:
        return {
            "rejection_rate": round(self.get_rejection_rate(), 2),
            "threshold": self._rejection_threshold,
            "window_size": len(self._decisions),
            "total_alerts": len(self._alerts_triggered),
            "last_alert": self._alerts_triggered[-1] if self._alerts_triggered else None,
        }


# ===========================================================================
# FEATURE 4: Exportar/Importar Configuración de Filtros
# ===========================================================================

class FilterConfigIO:
    """Exporta e importa configuración completa de filtros a JSON."""

    FILTER_KEYS = [
        "keywords_blacklist", "keywords_whitelist", "hybrid_threshold",
        "cooldown_minutes", "performance_alert_threshold", "channels_enabled",
        "filters_active", "rejection_threshold", "channel_overrides",
    ]

    @classmethod
    def export(cls, settings: Dict, filepath: str) -> bool:
        config = {key: settings.get(key) for key in cls.FILTER_KEYS if key in settings}
        config["_exported_at"] = datetime.now().isoformat()
        config["_version"] = "1.0"
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"FilterConfigIO export error: {e}")
            return False

    @classmethod
    def import_config(cls, filepath: str) -> Optional[Dict]:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                config = json.load(f)
            required = ["_version"]
            for key in required:
                if key not in config:
                    logger.warning(f"FilterConfigIO: missing key {key}")
                    return None
            return config
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"FilterConfigIO import error: {e}")
            return None

    @classmethod
    def validate(cls, config: Dict) -> List[str]:
        errors = []
        for key in cls.FILTER_KEYS:
            if key not in config:
                errors.append(f"Missing key: {key}")
        return errors

    @classmethod
    def merge(cls, current: Dict, imported: Dict) -> Dict:
        merged = dict(current)
        for key in cls.FILTER_KEYS:
            if key in imported:
                merged[key] = imported[key]
        return merged


# ===========================================================================
# FEATURE 5: Filtros por Canal Específicos (Overrides)
# ===========================================================================

class ChannelFilterOverrides:
    """Permite definir keywords override por canal específico."""

    def __init__(self, storage_path: str = "data/channel_filter_overrides.json"):
        self.storage_path = storage_path
        self._overrides: Dict[str, Dict] = {}
        self._load()

    def _load(self):
        path = Path(self.storage_path)
        if path.exists():
            try:
                with open(path, "r") as f:
                    self._overrides = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._overrides = {}

    def _save(self):
        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self._overrides, f, indent=2, ensure_ascii=False)

    def set_override(self, channel: str, include_keywords: List[str] = None,
                     exclude_keywords: List[str] = None, override_global: bool = False):
        if channel not in self._overrides:
            self._overrides[channel] = {"include": [], "exclude": [], "override_global": False}
        if include_keywords is not None:
            self._overrides[channel]["include"] = include_keywords
        if exclude_keywords is not None:
            self._overrides[channel]["exclude"] = exclude_keywords
        self._overrides[channel]["override_global"] = override_global
        self._save()

    def get_override(self, channel: str) -> Optional[Dict]:
        return self._overrides.get(channel)

    def get_keywords(self, channel: str, global_include: List[str],
                     global_exclude: List[str]) -> Tuple[List[str], List[str]]:
        override = self._overrides.get(channel)
        if override and override.get("override_global"):
            return override.get("include", []), override.get("exclude", [])
        if override:
            return global_include + override.get("include", []), global_exclude + override.get("exclude", [])
        return global_include, global_exclude

    def list_channels(self) -> List[str]:
        return list(self._overrides.keys())

    def remove_override(self, channel: str):
        self._overrides.pop(channel, None)
        self._save()


# ===========================================================================
# FEATURE 6: Modo Batch Asíncrono (Metadata Fetch Overnight)
# ===========================================================================

@dataclass
class BatchJob:
    job_id: str
    items: List[Dict]
    status: str = "pending"
    created_at: str = ""
    scheduled_for: str = ""
    completed_at: str = ""
    results: List[Dict] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

class AsyncBatchQueue:
    """Cola de procesamiento batch asíncrono con programación nocturna."""

    def __init__(self, storage_path: str = "data/async_batch_queue.json"):
        self.storage_path = storage_path
        self._jobs: List[BatchJob] = []
        self._lock = threading.Lock()
        self._load()

    def _load(self):
        path = Path(self.storage_path)
        if path.exists():
            try:
                with open(path, "r") as f:
                    data = json.load(f)
                self._jobs = [BatchJob(**j) for j in data]
            except (json.JSONDecodeError, IOError):
                self._jobs = []

    def _save(self):
        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w") as f:
            json.dump([j.__dict__ for j in self._jobs], f, indent=2)

    def enqueue(self, items: List[Dict], schedule_hour: int = 3) -> str:
        job_id = f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self._jobs)}"
        now = datetime.now()
        scheduled = now.replace(hour=schedule_hour, minute=0, second=0, microsecond=0)
        if scheduled <= now:
            scheduled += timedelta(days=1)
        with self._lock:
            job = BatchJob(
                job_id=job_id,
                items=items,
                status="scheduled",
                created_at=now.isoformat(),
                scheduled_for=scheduled.isoformat(),
            )
            self._jobs.append(job)
            self._save()
        return job_id

    def get_pending_jobs(self) -> List[BatchJob]:
        with self._lock:
            now = datetime.now()
            return [j for j in self._jobs
                    if j.status == "scheduled"
                    and datetime.fromisoformat(j.scheduled_for) <= now]

    def mark_running(self, job_id: str):
        with self._lock:
            for j in self._jobs:
                if j.job_id == job_id:
                    j.status = "running"
                    self._save()
                    break

    def mark_completed(self, job_id: str, results: List[Dict]):
        with self._lock:
            for j in self._jobs:
                if j.job_id == job_id:
                    j.status = "completed"
                    j.completed_at = datetime.now().isoformat()
                    j.results = results
                    self._save()
                    break

    def mark_failed(self, job_id: str, error: str):
        with self._lock:
            for j in self._jobs:
                if j.job_id == job_id:
                    j.status = "failed"
                    j.errors.append(error)
                    self._save()
                    break

    def get_job(self, job_id: str) -> Optional[BatchJob]:
        for j in self._jobs:
            if j.job_id == job_id:
                return j
        return None

    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total": len(self._jobs),
                "pending": sum(1 for j in self._jobs if j.status == "scheduled"),
                "running": sum(1 for j in self._jobs if j.status == "running"),
                "completed": sum(1 for j in self._jobs if j.status == "completed"),
                "failed": sum(1 for j in self._jobs if j.status == "failed"),
            }


# ===========================================================================
# FEATURE 7: Auto-Tuning de Keywords (Heurística/IA)
# ===========================================================================

class AutoKeywordTuner:
    """Sugiere keywords basándose en histórico de decisiones del filtro."""

    def __init__(self, min_acceptance_rate: float = 0.8, min_occurrences: int = 3):
        self._min_acceptance = min_acceptance_rate
        self._min_occurrences = min_occurrences
        self._keyword_stats: Dict[str, Dict] = defaultdict(lambda: {"accepted": 0, "rejected": 0, "total": 0})

    def record(self, keyword: str, accepted: bool):
        self._keyword_stats[keyword]["total"] += 1
        if accepted:
            self._keyword_stats[keyword]["accepted"] += 1
        else:
            self._keyword_stats[keyword]["rejected"] += 1

    def get_suggestions(self) -> List[Dict]:
        suggestions = []
        for keyword, stats in self._keyword_stats.items():
            if stats["total"] < self._min_occurrences:
                continue
            rate = stats["accepted"] / stats["total"]
            if rate >= self._min_acceptance:
                suggestions.append({
                    "keyword": keyword,
                    "acceptance_rate": round(rate, 2),
                    "occurrences": stats["total"],
                    "accepted": stats["accepted"],
                    "rejected": stats["rejected"],
                    "recommendation": "add_to_whitelist",
                })
        suggestions.sort(key=lambda x: x["acceptance_rate"], reverse=True)
        return suggestions

    def get_underperformers(self) -> List[Dict]:
        under = []
        for keyword, stats in self._keyword_stats.items():
            if stats["total"] < self._min_occurrences:
                continue
            rate = stats["accepted"] / stats["total"]
            if rate < 0.3:
                under.append({
                    "keyword": keyword,
                    "acceptance_rate": round(rate, 2),
                    "occurrences": stats["total"],
                    "recommendation": "review_or_remove",
                })
        under.sort(key=lambda x: x["acceptance_rate"])
        return under

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_keywords_tracked": len(self._keyword_stats),
            "suggestions": len(self.get_suggestions()),
            "underperformers": len(self.get_underperformers()),
        }


# ===========================================================================
# FEATURE 8: Historial de Decisiones de Filtros
# ===========================================================================

class FilterDecisionHistory:
    """Historial completo de decisiones del filtro con exportación."""

    def __init__(self, db_path: str = "data/filter_decisions_log.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute('''CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT,
                channel TEXT,
                title TEXT,
                rule_triggered TEXT,
                action TEXT,
                confidence REAL,
                details TEXT,
                timestamp TEXT
            )''')
            conn.execute('''CREATE INDEX IF NOT EXISTS idx_decisions_video ON decisions(video_id)''')
            conn.execute('''CREATE INDEX IF NOT EXISTS idx_decisions_channel ON decisions(channel)''')
            conn.execute('''CREATE INDEX IF NOT EXISTS idx_decisions_action ON decisions(action)''')
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"FilterDecisionHistory DB init: {e}")

    def record(self, video_id: str, channel: str, title: str, rule: str,
               action: str, confidence: float = 1.0, details: Optional[Dict] = None):
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute('''INSERT INTO decisions (video_id, channel, title, rule_triggered, action, confidence, details, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (video_id, channel, title, rule, action, confidence,
                 json.dumps(details) if details else "", datetime.now().isoformat()))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"FilterDecisionHistory record error: {e}")

    def query(self, channel: Optional[str] = None, action: Optional[str] = None,
              rule: Optional[str] = None, limit: int = 100) -> List[Dict]:
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            conditions = []
            params = []
            if channel:
                conditions.append("channel = ?")
                params.append(channel)
            if action:
                conditions.append("action = ?")
                params.append(action)
            if rule:
                conditions.append("rule_triggered = ?")
                params.append(rule)
            where = "WHERE " + " AND ".join(conditions) if conditions else ""
            rows = conn.execute(f"SELECT * FROM decisions {where} ORDER BY timestamp DESC LIMIT ?",
                                params + [limit]).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error(f"FilterDecisionHistory query error: {e}")
            return []

    def export_to_csv(self, filepath: str) -> bool:
        try:
            import csv
            decisions = self.query(limit=100000)
            if not decisions:
                return False
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=decisions[0].keys())
                writer.writeheader()
                writer.writerows(decisions)
            return True
        except Exception as e:
            logger.error(f"FilterDecisionHistory CSV export error: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        try:
            conn = sqlite3.connect(self.db_path)
            stats = {}
            for row in conn.execute("SELECT action, COUNT(*) as cnt FROM decisions GROUP BY action"):
                stats[row[0]] = row[1]
            for row in conn.execute("SELECT channel, COUNT(*) as cnt FROM decisions GROUP BY channel ORDER BY cnt DESC LIMIT 10"):
                stats[f"channel_{row[0]}"] = row[1]
            conn.close()
            return stats
        except Exception:
            return {}


# ===========================================================================
# FEATURE 9: Filtros Compuestos (Regex, Wildcards, Proximidad)
# ===========================================================================

class CompoundFilterEngine:
    """Motor de filtros compuestos: regex, wildcards, proximidad."""

    @classmethod
    def match_regex(cls, pattern: str, text: str) -> bool:
        try:
            return bool(re.search(pattern, text, re.IGNORECASE))
        except re.error:
            return False

    @classmethod
    def match_wildcard(cls, pattern: str, text: str) -> bool:
        regex = re.escape(pattern).replace(r'\*', '.*').replace(r'\?', '.')
        return bool(re.match(regex, text, re.IGNORECASE))

    @classmethod
    def match_proximity(cls, term1: str, term2: str, text: str, max_distance: int = 5) -> bool:
        words = text.lower().split()
        positions1 = [i for i, w in enumerate(words) if term1.lower() in w]
        positions2 = [i for i, w in enumerate(words) if term2.lower() in w]
        for p1 in positions1:
            for p2 in positions2:
                if abs(p1 - p2) <= max_distance:
                    return True
        return False

    @classmethod
    def evaluate(cls, rule: str, text: str) -> bool:
        """Evalúa una regla compuesta. Formatos:
        - regex:/patron/
        - wildcard:patron*
        - proximity:term1~5~term2
        - simple: keyword
        """
        rule = rule.strip()
        if rule.startswith("regex:") or rule.startswith("re:"):
            pattern = rule.split(":", 1)[1]
            return cls.match_regex(pattern, text)
        elif rule.startswith("wildcard:") or rule.startswith("wc:"):
            pattern = rule.split(":", 1)[1]
            return cls.match_wildcard(pattern, text)
        elif rule.startswith("proximity:") or rule.startswith("prox:"):
            parts = rule.split(":", 1)[1].split("~")
            if len(parts) == 3:
                return cls.match_proximity(parts[0], parts[2], text, int(parts[1]))
            return False
        elif rule.startswith("!"):
            return rule[1:].lower() not in text.lower()
        else:
            return rule.lower() in text.lower()

    @classmethod
    def evaluate_rules(cls, rules: List[str], text: str, mode: str = "any") -> Tuple[bool, List[str]]:
        """
        Evalúa múltiples reglas.
        mode="any": True si alguna regla coincide
        mode="all": True si todas las reglas coinciden
        """
        matched = []
        for rule in rules:
            if cls.evaluate(rule, text):
                matched.append(rule)
        if mode == "any":
            return len(matched) > 0, matched
        elif mode == "all":
            return len(matched) == len(rules), matched
        return len(matched) > 0, matched

    @classmethod
    def validate_rule(cls, rule: str) -> Tuple[bool, Optional[str]]:
        try:
            if rule.startswith("regex:"):
                re.compile(rule.split(":", 1)[1])
            elif rule.startswith("proximity:"):
                parts = rule.split(":", 1)[1].split("~")
                if len(parts) != 3:
                    return False, "Proximity necesita formato: term1~distancia~term2"
                int(parts[1])
            return True, None
        except re.error as e:
            return False, f"Regex invalido: {e}"
        except (ValueError, IndexError) as e:
            return False, str(e)


# ===========================================================================
# FEATURE 10: Configuración UI Centralizada para Filtros
# ===========================================================================

class FilterConfigManager:
    """Gestiona la configuración centralizada de filtros desde UI."""

    DEFAULT_CONFIG = {
        "hybrid_filter_enabled": True,
        "hybrid_threshold": 0.7,
        "cooldown_enabled": True,
        "cooldown_minutes": 60,
        "performance_alerts_enabled": True,
        "performance_alert_threshold": 50.0,
        "compound_mode": "any",
        "keywords_blacklist": [],
        "keywords_whitelist": [],
        "compound_rules": [],
        "channel_overrides_enabled": False,
        "log_filter_decisions": True,
    }

    def __init__(self, storage_path: str = "data/filter_config.json"):
        self.storage_path = storage_path
        self._config: Dict = dict(self.DEFAULT_CONFIG)
        self._load()

    def _load(self):
        path = Path(self.storage_path)
        if path.exists():
            try:
                with open(path, "r") as f:
                    saved = json.load(f)
                self._config = {**self.DEFAULT_CONFIG, **saved}
            except (json.JSONDecodeError, IOError):
                self._config = dict(self.DEFAULT_CONFIG)

    def save(self):
        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)

    def get(self, key: str, default: Any = None) -> Any:
        return self._config.get(key, default)

    def set(self, key: str, value: Any):
        self._config[key] = value
        self.save()

    def set_many(self, updates: Dict):
        self._config.update(updates)
        self.save()

    def get_all(self) -> Dict:
        return dict(self._config)

    def reset_defaults(self):
        self._config = dict(self.DEFAULT_CONFIG)
        self.save()

    def to_ui_state(self) -> Dict:
        return {
            "filter_active": self._config["hybrid_filter_enabled"],
            "threshold": self._config["hybrid_threshold"],
            "cooldown": self._config["cooldown_minutes"],
            "alert_pct": self._config["performance_alert_threshold"],
            "keywords_blacklist": self._config["keywords_blacklist"],
            "keywords_whitelist": self._config["keywords_whitelist"],
            "compound_rules": self._config["compound_rules"],
        }

    def from_ui_state(self, ui_state: Dict):
        mapping = {
            "filter_active": "hybrid_filter_enabled",
            "threshold": "hybrid_threshold",
            "cooldown": "cooldown_minutes",
            "alert_pct": "performance_alert_threshold",
        }
        for ui_key, config_key in mapping.items():
            if ui_key in ui_state:
                self._config[config_key] = ui_state[ui_key]
        if "keywords_blacklist" in ui_state:
            self._config["keywords_blacklist"] = ui_state["keywords_blacklist"]
        if "keywords_whitelist" in ui_state:
            self._config["keywords_whitelist"] = ui_state["keywords_whitelist"]
        if "compound_rules" in ui_state:
            self._config["compound_rules"] = ui_state["compound_rules"]
        self.save()


# ===========================================================================
# EliteCorporateHub: Orquestador de todas las funcionalidades
# ===========================================================================

class EliteCorporateHub:
    """Hub central que expone las 10 funcionalidades Elite Corporate."""

    def __init__(self):
        self.metrics_dashboard = FilterMetricsDashboard()
        self.cooldown_logger = CooldownLogger()
        self.performance_alert = PerformanceAlert()
        self.filter_config_io = FilterConfigIO()
        self.channel_overrides = ChannelFilterOverrides()
        self.async_batch = AsyncBatchQueue()
        self.keyword_tuner = AutoKeywordTuner()
        self.decision_history = FilterDecisionHistory()
        self.compound_engine = CompoundFilterEngine()
        self.config_manager = FilterConfigManager()
        self._stats = {"total_decisions": 0, "alerts_triggered": 0}

    def evaluate_filters(self, video_id: str, channel: str, title: str,
                         text: str, keywords_include: List[str],
                         keywords_exclude: List[str]) -> Dict[str, Any]:
        result = {"accepted": True, "reasons": [], "rules_matched": [], "phase": ""}
        try:
            overrides = self.channel_overrides.get_keywords(channel, keywords_include, keywords_exclude)
            effective_include, effective_exclude = overrides
            compound_rules = self.config_manager.get("compound_rules", [])
            mode = self.config_manager.get("compound_mode", "any")

            if compound_rules:
                matched, rules = self.compound_engine.evaluate_rules(compound_rules, text, mode)
                if not matched:
                    result["accepted"] = False
                    result["reasons"].append("compound_rules_not_met")
                    result["phase"] = "compound"
                    self.decision_history.record(video_id, channel, title, "compound_rules", "rejected")
                    self.metrics_dashboard.record_decision(video_id, channel, "compound", "rejected", "rules_not_met")
                    self.performance_alert.record_decision(False)
                    return result

            for kw in effective_exclude:
                if self.compound_engine.evaluate(kw, text):
                    result["accepted"] = False
                    result["reasons"].append(f"excluded_keyword: {kw}")
                    result["phase"] = "blacklist"
                    self.decision_history.record(video_id, channel, title, kw, "rejected")
                    self.metrics_dashboard.record_decision(video_id, channel, "blacklist", "rejected", kw)
                    self.performance_alert.record_decision(False)
                    return result

            if effective_include:
                any_match = any(self.compound_engine.evaluate(kw, text) for kw in effective_include)
                if not any_match:
                    result["accepted"] = False
                    result["reasons"].append("no_include_keywords_matched")
                    result["phase"] = "whitelist"
                    self.decision_history.record(video_id, channel, title, "whitelist_check", "rejected")
                    self.metrics_dashboard.record_decision(video_id, channel, "whitelist", "rejected", "no_match")
                    self.performance_alert.record_decision(False)
                    return result

            result["accepted"] = True
            result["reasons"].append("passed_all_filters")
            result["phase"] = "accepted"
            self.decision_history.record(video_id, channel, title, "all_filters", "accepted")
            self.metrics_dashboard.record_decision(video_id, channel, "accepted", "accepted", "passed")
            self.performance_alert.record_decision(True)
            self._stats["total_decisions"] += 1
            alert = self.performance_alert.check_and_alert()
            if alert:
                self._stats["alerts_triggered"] += 1
                result["alert"] = alert
        except Exception as e:
            result["accepted"] = True
            result["reasons"].append(f"filter_error_fallback: {e}")
            logger.error(f"EliteCorporateHub.evaluate_filters error: {e}")
        return result

    def get_all_stats(self) -> Dict[str, Any]:
        return {
            "filters": self.metrics_dashboard.get_stats_summary(),
            "cooldown": self.cooldown_logger.get_stats(),
            "performance": self.performance_alert.get_stats(),
            "keyword_tuner": self.keyword_tuner.get_stats(),
            "async_batch": self.async_batch.get_stats(),
            "history": self.decision_history.get_stats(),
            "hub": self._stats,
        }


def create_elite_corporate_hub() -> EliteCorporateHub:
    return EliteCorporateHub()
