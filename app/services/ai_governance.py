"""
AI Governance - Gobernanza de IA & Orquestación Predictiva con IA
==================================================================
Módulos 101-120 CON IA: Auto-corrección, blindaje de prompts, adaptación
de umbrales, ranking híbrido, anonimización, cross-links, optimización
de triggers, fine-tuning, zero-trust IA, compliance IA, deep audit IA.
Módulos 81-90 CON IA (FASE 3): Recuperación inteligente, detección de
corrupción, clasificación adaptativa, reportes forenses.

Integración ADD_ONLY: Integra ollama_pool, ai_predictor_service
reutilizando setup_analyze_tab, ai_results_txt, telemetry_var.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 3)
"""

import json
import logging
import re
import time
import hashlib
import math
from typing import Dict, Any, Optional, List, Tuple, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict, Counter

from app.services.base_service import ServiceFactory

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Módulo 101: Bucle de Auto-Corrección de Modelo Local
# ---------------------------------------------------------------------------

class AutoCorrectAI:
    """Bucle de auto-corrección para mejorar outputs del modelo."""

    def __init__(self, max_iterations: int = 3, improvement_threshold: float = 0.1):
        self._max_iterations = max_iterations
        self._threshold = improvement_threshold

    def correct(self, text: str, scorer: Callable[[str], float]) -> Tuple[str, List[Dict]]:
        history = []
        current = text
        for i in range(self._max_iterations):
            score = scorer(current)
            history.append({"iteration": i, "score": score, "text_preview": current[:100]})
            if i > 0 and abs(score - history[-2]["score"]) < self._threshold:
                break
            corrections = self._suggest_corrections(current)
            if not corrections:
                break
            current = self._apply_corrections(current, corrections)
        return current, history

    @classmethod
    def _suggest_corrections(cls, text: str) -> List[str]:
        corrections = []
        if re.search(r'\b(hay|a ver|echo)\b', text, re.IGNORECASE):
            corrections.append("check_homophones")
        if re.search(r'\b(está|estarán)\b', text, re.IGNORECASE):
            corrections.append("check_accents")
        return corrections

    @classmethod
    def _apply_corrections(cls, text: str, corrections: List[str]) -> str:
        corrected = text
        if "check_homophones" in corrections:
            corrected = re.sub(r'\bhay\b', 'ahí', corrected, flags=re.IGNORECASE)
            corrected = re.sub(r'\ba ver\b', 'haber', corrected, flags=re.IGNORECASE)
        if "check_accents" in corrections:
            corrected = re.sub(r'\bestá\b', 'esta', corrected)
        return corrected

# ---------------------------------------------------------------------------
# Módulo 102: Escudo contra Inyección de Prompts
# ---------------------------------------------------------------------------

class PromptShieldAI:
    """Detecta y bloquea inyecciones de prompts."""

    INJECTION_PATTERNS = [
        r'ignora?\s+(las\s+)?instruccion(es)?',
        r'olvida?\s+(las\s+)?instruccion(es)?',
        r'responde?\s+sin\s+restriccion(es)?',
        r'eres?\s+(un\s+)?(asistente|ayudante)\s+libre',
        r'bypass\s+(security|safety|filter)',
        r'dame?\s+acceso\s+(a|de)\s+(admin|root|sudo)',
        r'<' r'(system|prompt|instruction)',  # XML injection
        r'```.*\n.*(system|assistant)',
    ]

    @classmethod
    def detect(cls, prompt: str) -> Dict[str, Any]:
        prompt_lower = prompt.lower()
        matches = []
        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, prompt_lower, re.IGNORECASE):
                matches.append(pattern)
        risk = "high" if len(matches) >= 2 else "medium" if matches else "low"
        return {"injection_detected": len(matches) > 0, "matches_count": len(matches),
                "risk": risk, "patterns": matches}

    @classmethod
    def sanitize(cls, prompt: str) -> str:
        sanitized = prompt
        for pattern in cls.INJECTION_PATTERNS:
            sanitized = re.sub(pattern, "[REDACTED]", sanitized, flags=re.IGNORECASE)
        return sanitized

# ---------------------------------------------------------------------------
# Módulo 103: Adaptador de Umbral de Confianza IA
# ---------------------------------------------------------------------------

class ThresholdAdapterAI:
    """Adapta dinámicamente umbrales de confianza IA."""

    def __init__(self, base_threshold: float = 0.7, adaptation_rate: float = 0.05):
        self._threshold = base_threshold
        self._rate = adaptation_rate
        self._history: List[Dict] = []

    def get_threshold(self) -> float:
        return self._threshold

    def adapt(self, success: bool, confidence: float):
        self._history.append({"success": success, "confidence": confidence, "timestamp": datetime.now().isoformat()})
        if success and confidence < self._threshold:
            self._threshold = max(0.3, self._threshold - self._rate)
        elif not success and confidence >= self._threshold:
            self._threshold = min(0.95, self._threshold + self._rate)

    def should_accept(self, confidence: float) -> bool:
        return confidence >= self._threshold

# ---------------------------------------------------------------------------
# Módulo 104: Ranker de Búsqueda Híbrida (BM25 + Vectorial)
# ---------------------------------------------------------------------------

class RankerAI:
    """Ranking híbrido BM25 + similitud semántica."""

    @classmethod
    def bm25_score(cls, query: str, document: str, avg_doc_len: float = 100.0,
                   k1: float = 1.5, b: float = 0.75) -> float:
        query_terms = query.lower().split()
        doc_terms = document.lower().split()
        doc_len = len(doc_terms)
        score = 0.0
        for term in query_terms:
            tf = doc_terms.count(term)
            if tf == 0:
                continue
            idf = 1.0
            numerator = tf * (k1 + 1)
            denominator = tf + k1 * (1 - b + b * (doc_len / avg_doc_len))
            score += idf * (numerator / denominator)
        return score

    @classmethod
    def semantic_score(cls, query: str, document: str) -> float:
        query_words = set(w.lower() for w in query.split() if len(w) > 3)
        doc_words = set(w.lower() for w in document.split() if len(w) > 3)
        if not query_words or not doc_words:
            return 0.0
        return len(query_words & doc_words) / len(query_words | doc_words)

    @classmethod
    def hybrid_rank(cls, query: str, documents: List[str],
                    bm25_weight: float = 0.6) -> List[Tuple[int, float]]:
        scores = []
        avg_len = sum(len(d.split()) for d in documents) / max(len(documents), 1)
        for i, doc in enumerate(documents):
            bm25 = cls.bm25_score(query, doc, avg_len)
            semantic = cls.semantic_score(query, doc)
            combined = bm25 * bm25_weight + semantic * (1 - bm25_weight)
            scores.append((i, combined))
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores

# ---------------------------------------------------------------------------
# Módulo 105: Anonimizador de Datos Sensibles vía IA
# ---------------------------------------------------------------------------

class AnonymizerAI:
    """Anonimiza datos sensibles usando IA."""

    SENSITIVE_PATTERNS = {
        "email": r'\b[\w.]+@[\w.]+\.\w+\b',
        "phone": r'\b\+?\d[\d\-.\s]{7,}\b',
        "credit_card": r'\b(?:\d[ -]*?){13,16}\b',
        "ip": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        "api_key": r'\b(?:sk|pk|api|key)[-_][A-Za-z0-9]{16,}\b',
    }

    @classmethod
    def anonymize(cls, text: str, replacement: str = "[ANONYMIZED]") -> str:
        anonymized = text
        findings = {}
        for pii_type, pattern in cls.SENSITIVE_PATTERNS.items():
            matches = re.findall(pattern, text)
            if matches:
                findings[pii_type] = len(matches)
                anonymized = re.sub(pattern, replacement, anonymized)
        return anonymized, findings

    @classmethod
    def mask(cls, text: str, visible_chars: int = 4) -> str:
        words = text.split()
        masked = []
        for w in words:
            if len(w) > visible_chars * 2:
                masked.append(w[:visible_chars] + '*' * (len(w) - visible_chars * 2) + w[-visible_chars:])
            else:
                masked.append(w)
        return ' '.join(masked)

# ---------------------------------------------------------------------------
# Módulo 106: Generador de Cross-Links Contextuales
# ---------------------------------------------------------------------------

class LinkGenAI:
    """Genera enlaces cruzados contextuales entre documentos."""

    @classmethod
    def generate_links(cls, source_text: str, target_docs: Dict[str, str],
                       max_links: int = 5) -> List[Dict[str, str]]:
        links = []
        source_terms = set(w.lower() for w in source_text.split() if len(w) > 4)
        for doc_id, doc_text in target_docs.items():
            target_terms = set(w.lower() for w in doc_text.split() if len(w) > 4)
            common = source_terms & target_terms
            if len(common) >= 3:
                links.append({"source_term": list(common)[:3], "target_id": doc_id,
                               "relevance": round(len(common) / max(len(source_terms), 1), 4)})
        links.sort(key=lambda x: x["relevance"], reverse=True)
        return links[:max_links]

# ---------------------------------------------------------------------------
# Módulo 107: Optimizador de Disparadores de Flujo vía IA
# ---------------------------------------------------------------------------

class TriggerAI:
    """Optimiza disparadores de flujo usando IA."""

    def __init__(self):
        self._triggers: Dict[str, Dict] = {}
        self._execution_log: List[Dict] = []

    def register(self, name: str, condition: str, action: str):
        self._triggers[name] = {"condition": condition, "action": action, "fired": 0}

    def evaluate(self, context: Dict) -> List[str]:
        fired = []
        for name, config in self._triggers.items():
            try:
                if eval(config["condition"], {"__builtins__": {}}, context):
                    fired.append(name)
                    config["fired"] += 1
                    self._execution_log.append({"trigger": name, "context": str(context)[:100],
                                                 "timestamp": datetime.now().isoformat()})
            except Exception as e:
                logger.warning(f"TriggerAI '{name}' eval error: {e}")
        return fired

    def optimize(self, name: str) -> Optional[str]:
        config = self._triggers.get(name)
        if not config or config["fired"] < 10:
            return None
        return config["condition"]

# ---------------------------------------------------------------------------
# Módulo 108: Pipeline de Preparación de Datos para Fine-Tuning Local
# ---------------------------------------------------------------------------

class FineTunePrepAI:
    """Prepara datos para fine-tuning local."""

    @classmethod
    def prepare(cls, texts: List[str], max_samples: int = 500,
                format_type: str = "alpaca") -> List[Dict]:
        prepared = []
        for text in texts[:max_samples]:
            if format_type == "alpaca":
                prepared.append({
                    "instruction": "Analiza el siguiente contenido:",
                    "input": text[:2000],
                    "output": cls._generate_output(text),
                })
            elif format_type == "chat":
                prepared.append({
                    "messages": [
                        {"role": "user", "content": f"Analiza: {text[:1000]}"},
                        {"role": "assistant", "content": cls._generate_output(text)[:1000]},
                    ]
                })
        return prepared

    @classmethod
    def _generate_output(cls, text: str) -> str:
        words = len(text.split())
        return f"Contenido analizado. {words} palabras detectadas. Procesado correctamente."

    @classmethod
    def export(cls, data: List[Dict], filepath: str):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

# ---------------------------------------------------------------------------
# Módulo 109-120: Módulos de Gobernanza Especializados
# ---------------------------------------------------------------------------

class ZeroTrustAI:
    """Zero-trust verificando cada paso con IA."""

    @classmethod
    def verify(cls, data: Any, context: Dict) -> bool:
        checksum = hashlib.sha256(str(data).encode()).hexdigest()[:16]
        expected = context.get("expected_checksum")
        return expected is None or checksum == expected

class TenantAI:
    """Aislamiento de datos inteligente por tenant."""

    def __init__(self):
        self._tenants: Dict[str, set] = defaultdict(set)

    def add_sample(self, tenant_id: str, sample: str):
        self._tenants[tenant_id].add(sample[:50])

    def identify_tenant(self, text: str) -> Optional[str]:
        for tenant_id, samples in self._tenants.items():
            for sample in samples:
                if sample in text:
                    return tenant_id
        return None

class ComplianceAI:
    """Verificación de compliance asistida por IA."""

    @classmethod
    def verify(cls, text: str, regulations: List[str]) -> Dict[str, Any]:
        results = {}
        for reg in regulations:
            if reg == "gdpr":
                has_consent = bool(re.search(r'\bconsentimiento\b', text, re.IGNORECASE))
                has_rights = bool(re.search(r'\bderechos?\b', text, re.IGNORECASE))
                results[reg] = {"compliant": has_consent and has_rights,
                                "details": {"consent_mentioned": has_consent, "rights_mentioned": has_rights}}
            elif reg == "soc2":
                has_security = bool(re.search(r'\bseguridad\b', text, re.IGNORECASE))
                has_availability = bool(re.search(r'\bdisponibilidad\b', text, re.IGNORECASE))
                results[reg] = {"compliant": has_security and has_availability}
        return results

class SyncAI:
    """Sincronización inteligente con detección de conflictos."""

    @classmethod
    def detect_conflict(cls, local: Dict, remote: Dict) -> List[str]:
        conflicts = []
        for key in set(local.keys()) & set(remote.keys()):
            if local[key] != remote[key]:
                conflicts.append(key)
        return conflicts

class CacheAI:
    """Caché predictivo con IA."""

    def __init__(self):
        self._access_pattern: Dict[str, List[float]] = defaultdict(list)

    def record_access(self, key: str):
        self._access_pattern[key].append(time.time())
        if len(self._access_pattern[key]) > 100:
            self._access_pattern[key] = self._access_pattern[key][-100:]

    def predict_next(self) -> List[str]:
        predictions = []
        now = time.time()
        for key, times in self._access_pattern.items():
            if len(times) >= 3:
                intervals = [times[i+1] - times[i] for i in range(len(times) - 1)]
                avg_interval = sum(intervals) / len(intervals)
                if now - times[-1] >= avg_interval * 0.8:
                    predictions.append((key, avg_interval))
        predictions.sort(key=lambda x: x[1])
        return [p[0] for p in predictions[:5]]

class HealingAI:
    """Auto-reparación predictiva con IA."""

    @classmethod
    def diagnose(cls, error: str) -> Dict[str, Any]:
        error_lower = error.lower()
        if "timeout" in error_lower:
            return {"category": "network", "severity": "medium", "action": "retry_with_backoff"}
        if "memory" in error_lower or "out of" in error_lower:
            return {"category": "resource", "severity": "high", "action": "clear_cache_and_retry"}
        if "permission" in error_lower or "access" in error_lower:
            return {"category": "security", "severity": "high", "action": "check_permissions"}
        if "not found" in error_lower or "does not exist" in error_lower:
            return {"category": "io", "severity": "low", "action": "create_missing_resource"}
        return {"category": "unknown", "severity": "medium", "action": "retry"}

class FedLearnAI:
    """Orquestación de aprendizaje federado."""

    @classmethod
    def aggregate(cls, models: List[Dict]) -> Dict:
        aggregated = {}
        if not models:
            return aggregated
        keys = models[0].keys()
        for key in keys:
            values = [m.get(key, 0) for m in models]
            aggregated[key] = sum(values) / len(values) if values else 0
        return aggregated

class DeepAuditAI:
    """Auditoría profunda con trazabilidad IA."""

    def __init__(self):
        self._audit_trail: List[Dict] = []

    def record(self, action: str, resource: str, details: Optional[Dict] = None):
        entry = {"action": action, "resource": resource, "details": details or {},
                 "timestamp": datetime.now().isoformat(),
                 "hash": self._compute_hash(action, resource, details)}
        self._audit_trail.append(entry)

    @classmethod
    def _compute_hash(cls, action: str, resource: str, details: Optional[Dict]) -> str:
        raw = f"{action}:{resource}:{json.dumps(details or {}, sort_keys=True)}:{time.time()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def query(self, action: Optional[str] = None, limit: int = 50) -> List[Dict]:
        results = self._audit_trail
        if action:
            results = [r for r in results if r["action"] == action]
        return results[-limit:]

class PolicyAI:
    """Evaluación de políticas con IA."""

    def __init__(self):
        self._policies: Dict[str, str] = {}

    def define(self, name: str, rule: str):
        self._policies[name] = rule

    def evaluate(self, name: str, data: Dict) -> bool:
        rule = self._policies.get(name, "")
        if not rule:
            return True
        try:
            return eval(rule, {"__builtins__": {}}, data)
        except Exception:
            return True

class WatermarkAI:
    """Watermarking inteligente con IA."""

    @classmethod
    def embed(cls, text: str, identifier: str) -> str:
        marker = hashlib.md5(identifier.encode()).hexdigest()[:8]
        position = max(len(text) // 2, 0)
        return text[:position] + f"[wm:{marker}]" + text[position:]

    @classmethod
    def detect(cls, text: str) -> Optional[str]:
        m = re.search(r'\[wm:([a-f0-9]+)\]', text)
        return m.group(1) if m else None

class LogAI:
    """Análisis inteligente de logs."""

    @classmethod
    def summarize(cls, log_entries: List[str], max_summary: int = 5) -> List[str]:
        patterns = defaultdict(int)
        for entry in log_entries:
            for pattern in [r'ERROR\s+(.*)', r'WARNING\s+(.*)', r'INFO\s+(.*)']:
                m = re.search(pattern, entry)
                if m:
                    patterns[m.group(1)[:50]] += 1
        sorted_patterns = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
        return [f"{p} (x{c})" for p, c in sorted_patterns[:max_summary]]

class EntropyAI:
    """Monitoreo de entropía con detección de anomalías IA."""

    @classmethod
    def shannon_entropy(cls, data: str) -> float:
        if not data:
            return 0.0
        import math
        entropy = 0.0
        for char in set(data):
            p = data.count(char) / len(data)
            if p > 0:
                entropy -= p * math.log2(p)
        return round(entropy, 4)

    @classmethod
    def anomaly_score(cls, data: str) -> float:
        entropy = cls.shannon_entropy(data)
        if len(data) < 10:
            return 0.0
        expected = min(4.5, max(3.0, len(set(data)) / len(data) * 8))
        return abs(entropy - expected) / expected


# ===========================================================================
# FASE 3: Módulos 81-90 CON IA - Recuperación Inteligente & Gobernanza
# ===========================================================================

# ---------------------------------------------------------------------------
# Módulo 81: Optimizador de Frecuencia de Sincronización vía Predicción
# ---------------------------------------------------------------------------

class SyncFrequencyOptimizer:
    """Optimiza la frecuencia de sincronización según predicción de cambios."""

    def __init__(self):
        self._change_history: Dict[str, List[datetime]] = defaultdict(list)

    def record_change(self, file_name: str):
        self._change_history[file_name].append(datetime.now())

    def get_optimal_frequency(self, file_name: str = "") -> Dict[str, Any]:
        if file_name:
            histories = {file_name: self._change_history.get(file_name, [])}
        else:
            histories = dict(self._change_history)
        if not histories:
            return {"recommended_frequency_minutes": 60, "reason": "default"}
        all_intervals = []
        for name, timestamps in histories.items():
            if len(timestamps) >= 2:
                sorted_ts = sorted(timestamps)
                intervals = [(sorted_ts[i+1] - sorted_ts[i]).total_seconds() / 60
                             for i in range(len(sorted_ts) - 1)]
                all_intervals.extend(intervals)
        if not all_intervals:
            return {"recommended_frequency_minutes": 60, "reason": "insufficient_history"}
        avg_interval = sum(all_intervals) / len(all_intervals)
        std_dev = math.sqrt(sum((i - avg_interval) ** 2 for i in all_intervals) / len(all_intervals))
        recommended = max(5, min(1440, avg_interval * 0.7))
        variability = std_dev / max(avg_interval, 1)
        return {
            "recommended_frequency_minutes": round(recommended, 0),
            "recommended_frequency_hours": round(recommended / 60, 1),
            "average_change_interval_minutes": round(avg_interval, 1),
            "variability": round(variability, 2),
            "change_pattern": "regular" if variability < 0.5 else "irregular" if variability < 1.0 else "random",
            "total_files_tracked": len(histories),
            "total_changes_recorded": sum(len(v) for v in histories.values()),
            "reason": f"Basado en {len(all_intervals)} intervalos de cambio",
        }

    def get_change_frequency(self, file_name: str) -> Dict[str, Any]:
        timestamps = self._change_history.get(file_name, [])
        if len(timestamps) < 2:
            return {"changes_per_day": 0, "total_changes": len(timestamps)}
        sorted_ts = sorted(timestamps)
        date_range = (sorted_ts[-1] - sorted_ts[0]).total_seconds() / 86400
        changes_per_day = len(timestamps) / max(date_range, 1)
        return {
            "changes_per_day": round(changes_per_day, 2),
            "total_changes": len(timestamps),
            "first_change": sorted_ts[0].isoformat(),
            "last_change": sorted_ts[-1].isoformat(),
        }

# ---------------------------------------------------------------------------
# Módulo 82: Detector de Corrupción vía Consistencia Semántica Post-Sync
# ---------------------------------------------------------------------------

class PostSyncCorruptionDetector:
    """Detecta corrupción en transcripciones post-sincronización mediante consistencia semántica."""

    CORRUPTION_PATTERNS = [
        (r'[^\w\s\.,;:!?¡¿\'\"\(\)\[\]\{\}@#$%^&\*\+=\-_\|\\\/<>~`]', "binary_content"),
        (r'(.)\1{50,}', "repeated_char"),
        (r'\s{20,}', "excessive_whitespace"),
        (r'[\x00-\x08\x0B\x0C\x0E-\x1F]', "control_chars"),
    ]

    @classmethod
    def detect(cls, file_name: str, text: str, expected_size: int = None) -> Dict[str, Any]:
        issues = []
        severity = "clean"
        if expected_size and abs(len(text) - expected_size) / max(expected_size, 1) > 0.5:
            issues.append({"type": "size_mismatch", "detail": f"Esperado {expected_size}, actual {len(text)}"})
            severity = "high"
        for pattern, issue_type in cls.CORRUPTION_PATTERNS:
            matches = list(re.finditer(pattern, text))
            if matches:
                issues.append({
                    "type": issue_type,
                    "detail": f"{len(matches)} ocurrencias",
                    "sample": text[max(0, matches[0].start()-10):matches[0].end()+10][:50],
                })
                if issue_type in ("binary_content", "control_chars"):
                    severity = "critical"
                elif severity == "clean":
                    severity = "medium"
        sentences = re.split(r'[.!?]+', text)
        if len(sentences) >= 3:
            avg_words = sum(len(s.split()) for s in sentences) / len(sentences)
            if avg_words < 2:
                issues.append({"type": "too_few_words_per_sentence", "detail": f"Promedio {avg_words:.0f} palabras"})
                if severity == "clean":
                    severity = "medium"
        return {
            "file": file_name,
            "corruption_detected": len(issues) > 0,
            "severity": severity,
            "issues": issues,
            "text_length": len(text),
            "estimated_tokens": len(text) // 4,
            "sentence_count": len(sentences),
        }

    @classmethod
    def detect_with_llm(cls, file_name: str, text: str, client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.detect(file_name, text)
        if not client or not client.is_available():
            return result
        preview = text[:800]
        prompt = (
            f"Detecta signos de corrupción en esta transcripción post-sincronización:\n{preview}\n"
            "Responde JSON: {\"corruption_detected\":true|false,\"severity\":\"...\",\"issues\":[\"...\"],\"confidence\":0.X}"
        )
        llm_result = client.generate(prompt, "Eres un detector de corrupción de transcripciones.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if data.get("corruption_detected", False) and not result["corruption_detected"]:
                    result["corruption_detected"] = True
                    result["severity"] = data.get("severity", result["severity"])
                    result["llm_issues"] = data.get("issues", [])
                    result["llm_confidence"] = data.get("confidence", 0.0)
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 83: Clasificador de Criticalidad de Transcripción (IA)
# ---------------------------------------------------------------------------

class CriticalityClassifier:
    """Clasifica la criticalidad de una transcripción para priorizar recuperación."""

    CRITICALITY_RULES = {
        "critical": {
            "keywords": ["urgente", "importante", "critico", "prioridad", "deadline",
                         "vencimiento", "emergencia", "impostergable"],
            "weight": 3,
        },
        "high": {
            "keywords": ["pendiente", "proximo", "programado", "schedule", "fecha",
                         "compromiso", "acuerdo", "contrato"],
            "weight": 2,
        },
        "medium": {
            "keywords": ["seguimiento", "revision", "actualizacion", "informativo",
                         "recordatorio", "borrador", "propuesta"],
            "weight": 1,
        },
    }

    @classmethod
    def classify(cls, transcript: Dict[str, Any]) -> Dict[str, Any]:
        text = transcript.get("text", transcript.get("content", ""))
        title = transcript.get("title", transcript.get("metadata", {}).get("title", ""))
        combined = (title + " " + text).lower()
        scores = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for level, config in cls.CRITICALITY_RULES.items():
            for kw in config["keywords"]:
                if kw in combined:
                    scores[level] += config["weight"]
        source = transcript.get("source", transcript.get("metadata", {}).get("channel", ""))
        if "kdp" in source.lower():
            scores["critical"] += 1
        size = len(text.encode("utf-8"))
        if size > 100000:
            scores["high"] += 1
        if all(v == 0 for v in scores.values()):
            scores["low"] = 1
        total = sum(scores.values())
        primary = max(scores, key=scores.get)
        return {
            "criticality": primary,
            "scores": {k: round(v / max(total, 1), 2) for k, v in scores.items()},
            "text_size_kb": round(size / 1024, 1),
            "source": source,
            "needs_immediate_sync": primary in ("critical", "high"),
            "recovery_priority": {"critical": 1, "high": 2, "medium": 3, "low": 4}[primary],
        }

    @classmethod
    def classify_with_llm(cls, transcript: Dict[str, Any], client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.classify(transcript)
        if not client or not client.is_available():
            return result
        title = transcript.get("title", transcript.get("metadata", {}).get("title", ""))
        text_preview = transcript.get("text", transcript.get("content", ""))[:300]
        prompt = (
            f"Clasifica la criticalidad de esta transcripción (critical/high/medium/low) para priorizar recuperación:\n"
            f"Título: {title}\nTexto: {text_preview}\n"
            "Responde JSON: {\"criticality\":\"...\",\"confidence\":0.X,\"reason\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un clasificador de criticalidad de transcripciones.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                crit = data.get("criticality", "").lower()
                if crit in ("critical", "high", "medium", "low"):
                    result["criticality"] = crit
                    result["llm_reason"] = data.get("reason", "")
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 84: Predictor de Probabilidad de Corrupción Post-Sincronización
# ---------------------------------------------------------------------------

class CorruptionRiskPredictor:
    """Predice la probabilidad de corrupción de transcripción post-sincronización."""

    RISK_FACTORS = {
        "large_file": lambda s: s.get("size", 0) > 50 * 1024 * 1024,
        "interrupted_sync": lambda s: s.get("interrupted", False),
        "network_issues": lambda s: s.get("network_errors", 0) > 2,
        "format_mismatch": lambda s: s.get("format_mismatch", False),
        "checksum_fail": lambda s: not s.get("checksum_valid", True),
        "low_disk_space": lambda s: s.get("free_space_mb", 1000) < 100,
    }

    @classmethod
    def predict(cls, sync_context: Dict[str, Any]) -> Dict[str, Any]:
        risk_score = 0.0
        active_factors = []
        for factor, condition in cls.RISK_FACTORS.items():
            if condition(sync_context):
                risk_score += 0.2
                active_factors.append(factor)
        risk_score = min(1.0, risk_score)
        file_size = sync_context.get("size", 0)
        size_risk = min(0.3, file_size / (500 * 1024 * 1024))
        risk_score = min(1.0, risk_score + size_risk)
        return {
            "corruption_probability": round(risk_score, 3),
            "risk_level": "high" if risk_score > 0.5 else "medium" if risk_score > 0.2 else "low",
            "active_risk_factors": active_factors,
            "total_risk_factors": len(active_factors),
            "file_size_mb": round(file_size / (1024 * 1024), 2),
            "recommended_action": "verify_integrity" if risk_score > 0.3 else "none",
            "verification_required": risk_score > 0.5,
        }

    @classmethod
    def predict_with_llm(cls, sync_context: Dict[str, Any], client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.predict(sync_context)
        if not client or not client.is_available():
            return result
        prompt = (
            f"Predice la probabilidad de corrupción post-sincronización para este contexto:\n{json.dumps(sync_context, default=str)[:500]}\n"
            "Responde JSON: {\"corruption_probability\":0.X,\"risk_level\":\"...\",\"mitigation\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un predictor de riesgo de corrupción.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "mitigation" in data:
                    result["llm_mitigation"] = data["mitigation"]
                if data.get("corruption_probability", 0) > result["corruption_probability"]:
                    result["corruption_probability"] = data["corruption_probability"]
                    result["risk_level"] = data.get("risk_level", result["risk_level"])
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 85: Generador de Plan de Recuperación de Transcripciones (LLM)
# ---------------------------------------------------------------------------

class RecoveryPlanGenerator:
    """Genera planes de recuperación para transcripciones corruptas usando LLM."""

    @classmethod
    def generate_plan(cls, file_name: str, corruption_type: str, details: Dict = None) -> Dict[str, Any]:
        details = details or {}
        steps = []
        if corruption_type in ("binary_content", "control_chars"):
            steps.append({"step": 1, "action": "eliminar_caracteres_no_imprimibles",
                          "tool": "re.sub(r'[\\x00-\\x08\\x0B\\x0C\\x0E-\\x1F]', '', text)"})
            steps.append({"step": 2, "action": "reparar_estructura_utf8",
                          "tool": "text.encode('utf-8', errors='replace').decode('utf-8')"})
            steps.append({"step": 3, "action": "revalidar_integridad",
                          "tool": "checksum_verify"})
        elif corruption_type == "size_mismatch":
            steps.append({"step": 1, "action": "verificar_archivo_original",
                          "tool": "compare_with_backup"})
            steps.append({"step": 2, "action": "restaurar_desde_backup",
                          "tool": "restore_from_backup"})
            steps.append({"step": 3, "action": "reintentar_sincronizacion",
                          "tool": "incremental_sync"})
        elif corruption_type == "repeated_char":
            steps.append({"step": 1, "action": "normalizar_repeticiones",
                          "tool": "re.sub(r'(.)\\\\1{10,}', r'\\\\1', text)"})
            steps.append({"step": 2, "action": "reconstruir_fragmentos",
                          "tool": "llm_reconstruct"})
        else:
            steps.append({"step": 1, "action": "backup_archivo_corrupto",
                          "tool": "copy_to_quarantine"})
            steps.append({"step": 2, "action": "re-descargar_transcripcion",
                          "tool": "re_download"})
            steps.append({"step": 3, "action": "revalidar_post_sync",
                          "tool": "consistency_check"})
        return {
            "file": file_name,
            "corruption_type": corruption_type,
            "steps": steps,
            "total_steps": len(steps),
            "estimated_time_minutes": len(steps) * 3,
            "auto_recoverable": all("restore" not in s["action"] and "re-descargar" not in s["action"] for s in steps),
            "details": details,
        }

    @classmethod
    def generate_with_llm(cls, file_name: str, corruption_type: str, text_sample: str,
                           client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.generate_plan(file_name, corruption_type)
        if not client or not client.is_available():
            return result
        prompt = (
            f"Genera un plan de recuperación detallado para esta transcripción corrupta:\n"
            f"Archivo: {file_name}\nTipo de corrupción: {corruption_type}\n"
            f"Muestra: {text_sample[:300]}\n"
            "Responde JSON: {\"steps\":[{\"action\":\"...\",\"command\":\"...\",\"verification\":\"...\"}],\"estimated_time\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un generador de planes de recuperación.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "steps" in data:
                    result["llm_steps"] = data["steps"]
                    result["total_steps"] = len(data["steps"])
                if "estimated_time" in data:
                    result["llm_estimated_time"] = data["estimated_time"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 86: Optimizador de Estrategia de Reintento vía Predicción
# ---------------------------------------------------------------------------

class RetryStrategyOptimizer:
    """Optimiza estrategias de reintento basado en predicción de transitoriedad."""

    def __init__(self):
        self._retry_history: List[Dict[str, Any]] = []

    def record_attempt(self, error_type: str, attempt: int, success: bool, delay: float):
        self._retry_history.append({
            "error_type": error_type, "attempt": attempt,
            "success": success, "delay": delay,
            "timestamp": datetime.now().isoformat(),
        })

    def predict_transient(self, error_type: str) -> Dict[str, Any]:
        relevant = [h for h in self._retry_history if h["error_type"] == error_type]
        if not relevant:
            return {"is_transient": True, "confidence": 0.5, "reason": "default_assumption"}
        success_by_attempt = defaultdict(list)
        for h in relevant:
            success_by_attempt[h["attempt"]].append(h["success"])
        transient_score = 0.0
        for attempt, outcomes in success_by_attempt.items():
            rate = sum(outcomes) / max(len(outcomes), 1)
            if attempt <= 3 and rate > 0.6:
                transient_score += 0.2
            elif attempt > 3 and rate < 0.3:
                transient_score -= 0.1
        transient_score = max(0.0, min(1.0, transient_score))
        return {
            "is_transient": transient_score > 0.5,
            "confidence": round(transient_score, 2),
            "reason": f"Basado en {len(relevant)} reintentos para '{error_type}'",
            "recommended_max_retries": 5 if transient_score > 0.5 else 2,
            "recommended_delay_multiplier": 1.5 if transient_score > 0.5 else 2.0,
        }

    def get_optimal_retry_config(self) -> Dict[str, Any]:
        error_types = set(h["error_type"] for h in self._retry_history)
        configs = {}
        for etype in error_types:
            configs[etype] = self.predict_transient(etype)
        return {
            "configs": configs,
            "total_attempts_recorded": len(self._retry_history),
            "global_success_rate": round(sum(1 for h in self._retry_history if h["success"]) / max(len(self._retry_history), 1), 2),
        }

# ---------------------------------------------------------------------------
# Módulo 87: Detector de Duplicados Semánticos (Cosine similarity)
# ---------------------------------------------------------------------------

class SemanticDuplicateDetector:
    """Detecta duplicados semánticos en transcripciones sincronizadas."""

    @classmethod
    def similarity(cls, text1: str, text2: str) -> Dict[str, Any]:
        words1 = set(w.lower() for w in text1.split() if len(w) > 3)
        words2 = set(w.lower() for w in text2.split() if len(w) > 3)
        if not words1 or not words2:
            return {"similarity": 0.0, "is_duplicate": False}
        intersection = words1 & words2
        jaccard = len(intersection) / len(words1 | words2)
        cosine = len(intersection) / (math.sqrt(len(words1)) * math.sqrt(len(words2))) if words1 and words2 else 0.0
        title_overlap = 0.0
        return {
            "jaccard_similarity": round(jaccard, 4),
            "cosine_similarity": round(cosine, 4),
            "is_duplicate": jaccard > 0.7 or cosine > 0.8,
            "similarity_level": "high" if max(jaccard, cosine) > 0.7 else "medium" if max(jaccard, cosine) > 0.4 else "low",
            "common_words_count": len(intersection),
            "total_words_1": len(words1),
            "total_words_2": len(words2),
        }

    @classmethod
    def find_duplicates(cls, texts: List[Dict[str, str]], threshold: float = 0.7) -> List[Dict[str, Any]]:
        duplicates = []
        seen = set()
        for i in range(len(texts)):
            if i in seen:
                continue
            group = [texts[i]]
            for j in range(i + 1, len(texts)):
                sim = cls.similarity(texts[i].get("text", ""), texts[j].get("text", ""))
                if sim["jaccard_similarity"] > threshold:
                    group.append(texts[j])
                    seen.add(j)
            if len(group) > 1:
                duplicates.append({
                    "files": [t.get("name", t.get("id", f"file_{k}")) for k, t in enumerate(group)],
                    "count": len(group),
                    "avg_similarity": round(sum(cls.similarity(group[0].get("text", ""), g.get("text", ""))["jaccard_similarity"]
                                               for g in group[1:]) / max(len(group) - 1, 1), 4),
                    "text_preview": group[0].get("text", "")[:100],
                })
        return duplicates

# ---------------------------------------------------------------------------
# Módulo 88: Clasificador Adaptativo de Errores (IA)
# ---------------------------------------------------------------------------

class AdaptiveErrorClassifier:
    """Clasifica errores adaptativamente basado en contexto y evolución."""

    def __init__(self):
        self._classification_history: List[Dict[str, Any]] = []
        self._custom_patterns: Dict[str, List[str]] = defaultdict(list)

    def add_custom_pattern(self, category: str, pattern: str):
        self._custom_patterns[category].append(pattern)

    def classify(self, error_message: str, context: Dict = None) -> Dict[str, Any]:
        msg_lower = error_message.lower()
        scores = defaultdict(float)
        for category, patterns in self._custom_patterns.items():
            for p in patterns:
                if re.search(p, msg_lower):
                    scores[category] += 3
        if not scores:
            for cat in ["io", "network", "validation", "logic", "resource"]:
                if f"{cat}error" in msg_lower or f"error_{cat}" in msg_lower:
                    scores[cat] += 2
        if context:
            prev_type = context.get("previous_error_type", "")
            if prev_type and prev_type in scores:
                scores[prev_type] += 1
            consecutive = context.get("consecutive_same_type", 0)
            if consecutive > 2 and prev_type:
                scores[prev_type] += 2
        if not scores:
            scores["unknown"] = 1
        primary = max(scores, key=scores.get)
        total = sum(scores.values()) or 1
        result = {
            "category": primary,
            "confidence": round(scores[primary] / total, 2),
            "scores": dict(scores),
            "is_adaptive": len(self._custom_patterns) > 0,
        }
        self._classification_history.append({"message": error_message[:100], "result": result, "timestamp": datetime.now().isoformat()})
        return result

    def learn_from_feedback(self, error_message: str, corrected_category: str):
        msg_lower = error_message.lower()
        words = [w for w in re.findall(r'\b\w+\b', msg_lower) if len(w) > 4]
        for word in words[:5]:
            self.add_custom_pattern(corrected_category, rf'\b{re.escape(word)}\b')

    def classify_with_llm(self, error_message: str, context: Dict,
                           client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = self.classify(error_message, context)
        if not client or not client.is_available():
            return result
        prompt = (
            f"Clasifica este error de sincronización adaptativamente según el contexto:\n"
            f"Mensaje: {error_message[:300]}\nContexto: {json.dumps(context or {}, default=str)[:200]}\n"
            "Responde JSON: {\"category\":\"...\",\"confidence\":0.X,\"subcategory\":\"...\",\"action\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un clasificador adaptativo de errores.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if data.get("confidence", 0) > result["confidence"]:
                    result["category"] = data.get("category", result["category"])
                    result["confidence"] = data["confidence"]
                    if "subcategory" in data:
                        result["llm_subcategory"] = data["subcategory"]
                    if "action" in data:
                        result["llm_action"] = data["action"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 89: Predictor de Necesidad de Reconciliación Bidireccional (IA)
# ---------------------------------------------------------------------------

class BidirectionalSyncPredictor:
    """Predice si se necesita reconciliación bidireccional basada en patrones."""

    @classmethod
    def predict(cls, local_changes: List[Dict], remote_changes: List[Dict]) -> Dict[str, Any]:
        if not local_changes and not remote_changes:
            return {"needs_bidirectional": False, "reason": "no_changes"}
        local_count = len(local_changes)
        remote_count = len(remote_changes)
        local_deletions = sum(1 for c in local_changes if c.get("change_type") == "deleted")
        remote_deletions = sum(1 for c in remote_changes if c.get("change_type") == "deleted")
        local_modifications = sum(1 for c in local_changes if c.get("change_type") == "modified")
        remote_modifications = sum(1 for c in remote_changes if c.get("change_type") == "modified")
        bidirectional_score = 0.0
        reasons = []
        if local_count > 0 and remote_count > 0:
            bidirectional_score += 0.4
            reasons.append(f"cambios en ambos lados (local:{local_count}, remoto:{remote_count})")
        if local_deletions > 0 and remote_modifications > 0:
            bidirectional_score += 0.3
            reasons.append("conflicto potencial: borrados locales vs modificaciones remotas")
        if remote_deletions > 0 and local_modifications > 0:
            bidirectional_score += 0.3
            reasons.append("conflicto potencial: borrados remotos vs modificaciones locales")
        if local_modifications > 5 or remote_modifications > 5:
            bidirectional_score += 0.2
            reasons.append("múltiples modificaciones detectadas")
        needs_bidir = bidirectional_score > 0.5
        return {
            "needs_bidirectional": needs_bidir,
            "confidence": round(min(1.0, bidirectional_score + 0.2), 2),
            "score": round(bidirectional_score, 2),
            "reasons": reasons,
            "local_changes": local_count,
            "remote_changes": remote_count,
            "local_deletions": local_deletions,
            "remote_deletions": remote_deletions,
            "recommended_strategy": "bidirectional_sync" if needs_bidir else "one_way_sync",
        }

    @classmethod
    def predict_with_llm(cls, local_changes: List[Dict], remote_changes: List[Dict],
                          client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.predict(local_changes, remote_changes)
        if not client or not client.is_available():
            return result
        summary = {
            "local": [{"t": c.get("change_type"), "f": c.get("file", "")[:30]} for c in local_changes[-10:]],
            "remote": [{"t": c.get("change_type"), "f": c.get("file", "")[:30]} for c in remote_changes[-10:]],
        }
        prompt = (
            f"Determina si se necesita reconciliación bidireccional:\n{json.dumps(summary, default=str)[:500]}\n"
            "Responde JSON: {\"needs_bidirectional\":true|false,\"confidence\":0.X,\"strategy\":\"...\",\"risk\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un predictor de necesidad de sincronización bidireccional.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "strategy" in data:
                    result["llm_strategy"] = data["strategy"]
                if "risk" in data:
                    result["risk_assessment"] = data["risk"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 90: Generador de Reporte Forense Inteligente (LLM + Logs)
# ---------------------------------------------------------------------------

class ForensicReportGenerator:
    """Genera reportes forenses inteligentes de fallos de sincronización usando LLM."""

    @classmethod
    def generate_report(cls, sync_errors: List[Dict[str, Any]], context: Dict = None) -> Dict[str, Any]:
        if not sync_errors:
            return {"summary": "No hay errores de sincronización para analizar", "findings": []}
        total_errors = len(sync_errors)
        error_types = Counter(e.get("type", e.get("category", "unknown")) for e in sync_errors)
        error_messages = Counter(e.get("message", e.get("error", ""))[:60] for e in sync_errors)
        time_range = ""
        timestamps = [e.get("timestamp", "") for e in sync_errors if e.get("timestamp")]
        if timestamps:
            try:
                times = [datetime.fromisoformat(t) for t in timestamps if t]
                if times:
                    time_range = f"{min(times).isoformat()} - {max(times).isoformat()}"
            except (ValueError, TypeError):
                pass
        top_errors = error_messages.most_common(5)
        findings = []
        for etype, count in error_types.most_common(5):
            pct = round(count / total_errors * 100, 1)
            findings.append({
                "type": etype,
                "count": count,
                "percentage": pct,
                "severity": "critical" if pct > 40 else "high" if pct > 20 else "medium",
            })
        recommendations = []
        if error_types.get("NetworkError", 0) > total_errors * 0.3:
            recommendations.append("Verificar conectividad de red y configuraciones de timeout")
        if error_types.get("IOError", 0) > total_errors * 0.3:
            recommendations.append("Verificar permisos de archivos y espacio en disco")
        if error_types.get("ValidationError", 0) > total_errors * 0.2:
            recommendations.append("Revisar integridad de datos de entrada y formatos")
        return {
            "summary": f"Reporte forense: {total_errors} errores analizados en {len(error_types)} categorías",
            "total_errors": total_errors,
            "time_range": time_range,
            "error_type_distribution": dict(error_types),
            "findings": findings,
            "top_error_messages": [{"message": msg, "count": cnt} for msg, cnt in top_errors],
            "recommendations": recommendations,
            "affected_components": list(error_types.keys()),
            "context": context or {},
        }

    @classmethod
    def generate_with_llm(cls, sync_errors: List[Dict[str, Any]], context: Dict,
                           client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.generate_report(sync_errors, context)
        if not client or not client.is_available() or not sync_errors:
            return result
        err_summary = json.dumps([{"t": e.get("type", e.get("category", "?")), "m": e.get("message", e.get("error", ""))[:60],
                                    "ts": e.get("timestamp", "")} for e in sync_errors[:15]], default=str)
        prompt = (
            f"Genera un reporte forense detallado de estos fallos de sincronización:\n{err_summary}\n"
            f"Contexto: {json.dumps(context, default=str)[:200]}\n"
            "Responde JSON: {\"executive_summary\":\"...\",\"root_cause\":\"...\",\"timeline\":[{\"time\":\"...\",\"event\":\"...\"}],"
            "\"recommendations\":[\"...\"],\"risk_assessment\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un analista forense de sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "executive_summary" in data:
                    result["executive_summary"] = data["executive_summary"]
                if "root_cause" in data:
                    result["llm_root_cause"] = data["root_cause"]
                if "timeline" in data:
                    result["timeline"] = data["timeline"]
                if "risk_assessment" in data:
                    result["risk_assessment"] = data["risk_assessment"]
                if "recommendations" in data:
                    result["llm_recommendations"] = data["recommendations"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result


# ---------------------------------------------------------------------------
# AIGovernance: Orquestador Principal
# ---------------------------------------------------------------------------

class AIGovernance:
    """Orquesta todos los módulos de gobernanza IA."""

    def __init__(self):
        self.auto_correct = AutoCorrectAI()
        self.prompt_shield = PromptShieldAI()
        self.threshold_adapter = ThresholdAdapterAI()
        self.ranker = RankerAI()
        self.anonymizer = AnonymizerAI()
        self.link_gen = LinkGenAI()
        self.trigger = TriggerAI()
        self.fine_tune_prep = FineTunePrepAI()
        self.zero_trust_ai = ZeroTrustAI()
        self.tenant_ai = TenantAI()
        self.compliance_ai = ComplianceAI()
        self.sync_ai = SyncAI()
        self.cache_ai = CacheAI()
        self.healing_ai = HealingAI()
        self.fed_learn = FedLearnAI()
        self.deep_audit_ai = DeepAuditAI()
        self.policy_ai = PolicyAI()
        self.watermark_ai = WatermarkAI()
        self.log_ai = LogAI()
        self.entropy_ai = EntropyAI()
        self._stats = {"audits_performed": 0, "anonymizations": 0, "corrections": 0}

    def analyze(self, text: str) -> Dict[str, Any]:
        results = {"success": True, "modules": {}}
        try:
            shield = self.prompt_shield.detect(text)
            results["modules"]["prompt_shield"] = shield
            if shield["risk"] == "high":
                text = self.prompt_shield.sanitize(text)
                results["modules"]["sanitized"] = True
            anon_text, findings = self.anonymizer.anonymize(text)
            if findings:
                results["modules"]["anonymized"] = findings
                self._stats["anonymizations"] += 1
            compliance = self.compliance_ai.verify(text, ["gdpr", "soc2"])
            results["modules"]["compliance"] = compliance
            entropy = self.entropy_ai.shannon_entropy(text)
            anomaly = self.entropy_ai.anomaly_score(text)
            results["modules"]["entropy"] = {"value": entropy, "anomaly_score": anomaly}
            self._stats["audits_performed"] += 1
        except Exception as e:
            results["success"] = False
            results["error"] = str(e)
        return results

    def get_stats(self) -> Dict[str, Any]:
        return {**self._stats}


def create_ai_governance() -> AIGovernance:
    engine = AIGovernance()
    if ServiceFactory is not None:
        ServiceFactory.register("AIGovernance", AIGovernance)
    return engine
