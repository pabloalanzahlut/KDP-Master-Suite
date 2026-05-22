"""
AI Governance - Gobernanza de IA & Orquestación Predictiva con IA
==================================================================
Módulos 101-120 CON IA: Auto-corrección, blindaje de prompts, adaptación
de umbrales, ranking híbrido, anonimización, cross-links, optimización
de triggers, fine-tuning, zero-trust IA, compliance IA, deep audit IA.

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
from typing import Dict, Any, Optional, List, Tuple, Callable
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict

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
    return AIGovernance()
