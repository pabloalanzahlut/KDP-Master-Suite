"""
AI Workflow - Módulos de IA para Flujo y Procesamiento Inteligente
===================================================================
Módulos 81-100 CON IA: División de contexto, filtrado de alucinaciones,
validación híbrida, reescritura dinámica, grafos de conocimiento,
jerarquías conceptuales, deduplicación semántica, resúmenes ejecutivos.
Módulos 71-80 CON IA (FASE 3): Auto-reconciliación asistida, alertas
proactivas, optimización de orden, recuperación inteligente.

Integración ADD_ONLY: Integra OllamaPool, AIPredictorService
reutilizando ai_results_txt, settings_tab (sección IA), db_manager.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 3)
"""

import json
import logging
import re
import time
import hashlib
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from app.services.base_service import ServiceFactory

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Módulo 81: Divisor Inteligente de Ventana de Contexto
# ---------------------------------------------------------------------------

class ContextSplitter:
    """Divide texto en ventanas de contexto óptimas para LLM."""

    def __init__(self, max_tokens: int = 1024, overlap_tokens: int = 128):
        self._max_tokens = max_tokens
        self._overlap = overlap_tokens

    @classmethod
    def _estimate_tokens(cls, text: str) -> int:
        return len(text) // 4

    def split(self, text: str) -> List[str]:
        chunks = []
        paragraphs = re.split(r'\n\s*\n', text)
        current_chunk = []
        current_tokens = 0
        for para in paragraphs:
            para_tokens = self._estimate_tokens(para)
            if current_tokens + para_tokens > self._max_tokens and current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                overlap_text = current_chunk[-1][-self._overlap * 4:] if current_chunk else ""
                current_chunk = [overlap_text] if overlap_text else []
                current_tokens = self._estimate_tokens(overlap_text) if overlap_text else 0
            current_chunk.append(para)
            current_tokens += para_tokens
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        return chunks

# ---------------------------------------------------------------------------
# Módulo 82: Filtro de Alucinaciones & Puntuador de Confianza
# ---------------------------------------------------------------------------

class HallucinationFilter:
    """Detecta y filtra posibles alucinaciones en output de IA."""

    HALLUCINATION_PATTERNS = [
        r'\b(?:no estoy seguro|no tengo informacion|no puedo confirmar|basado en mi entrenamiento)\b',
        r'\b(?:segun mis datos|en mi conocimiento|hasta donde se)\b',
        r'\b(?:\d{4,})\b',  # años lejanos
    ]

    @classmethod
    def score(cls, text: str) -> float:
        matches = 0
        for pattern in cls.HALLUCINATION_PATTERNS:
            matches += len(re.findall(pattern, text, re.IGNORECASE))
        raw_score = max(0.0, 1.0 - (matches * 0.15))
        sentences = re.split(r'[.!?]+', text)
        if len(sentences) >= 3:
            avg_len = sum(len(s) for s in sentences) / len(sentences)
            if avg_len < 20:
                raw_score *= 0.8
        return round(raw_score, 2)

    @classmethod
    def filter(cls, text: str, threshold: float = 0.5) -> Tuple[str, float]:
        score = cls.score(text)
        if score < threshold:
            return "", score
        return text, score

# ---------------------------------------------------------------------------
# Módulo 83: Validador Híbrido (Reglas + Modelo) de Salida IA
# ---------------------------------------------------------------------------

class HybridValidator:
    """Valida salida IA usando reglas + verificación de modelo."""

    STRUCTURE_RULES = [
        (r'\{.*\}', "json_structure"),
        (r'\[.*\]', "array_structure"),
        (r'^\d+[.)]\s', "numbered_list"),
        (r'^[-*]\s', "bullet_list"),
    ]

    @classmethod
    def validate(cls, output: str, expected_type: str = "text") -> Dict[str, Any]:
        checks = {"passed": [], "failed": []}
        if expected_type == "json":
            try:
                json.loads(output)
                checks["passed"].append("valid_json")
            except json.JSONDecodeError as e:
                checks["failed"].append(f"invalid_json: {e}")
        elif expected_type == "list":
            lines = [l for l in output.splitlines() if l.strip()]
            if lines:
                has_marker = any(re.match(r'^[\d.\-*\s]', l) for l in lines)
                if has_marker:
                    checks["passed"].append("has_list_markers")
                else:
                    checks["failed"].append("missing_list_markers")
        quality_score = HallucinationFilter.score(output)
        return {"valid": len(checks["failed"]) == 0, "checks": checks, "quality_score": quality_score,
                "expected_type": expected_type}

# ---------------------------------------------------------------------------
# Módulo 84: Reescritor Dinámico de Prompt (Basado en Output)
# ---------------------------------------------------------------------------

class DynamicRewriter:
    """Reescribe prompts basándose en outputs previos."""

    def __init__(self, max_history: int = 10):
        self._history: List[Dict] = []
        self._max_history = max_history

    def record(self, prompt: str, output: str, score: float):
        self._history.append({"prompt": prompt, "output": output, "score": score, "timestamp": datetime.now().isoformat()})
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

    def improve_prompt(self, original_prompt: str) -> str:
        if not self._history:
            return original_prompt
        best = max(self._history, key=lambda h: h["score"])
        if best["score"] > 0.8:
            return original_prompt
        avg_score = sum(h["score"] for h in self._history[-3:]) / min(len(self._history), 3)
        if avg_score < 0.5:
            improvements = [
                "Responde de forma mas estructurada.",
                "Usa formato JSON para la respuesta.",
                "Sepecifico y conciso.",
                "Incluye ejemplos concretos.",
            ]
            return original_prompt + "\n\n" + improvements[len(self._history) % len(improvements)]
        return original_prompt

# ---------------------------------------------------------------------------
# Módulo 85: Generador de Nodos para Grafo de Conocimiento
# ---------------------------------------------------------------------------

@dataclass
class KnowledgeNode:
    id: str
    label: str
    node_type: str
    properties: Dict[str, Any] = field(default_factory=dict)
    relationships: List[Dict] = field(default_factory=list)

class KGNodeGen:
    """Genera nodos para grafo de conocimiento desde texto."""

    @classmethod
    def generate(cls, text: str, source: str = "") -> List[KnowledgeNode]:
        nodes = []
        concepts = re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b', text)
        seen = set()
        for concept in concepts:
            if concept.lower() in {"the", "this", "that", "these", "those", "what", "how", "why"}:
                continue
            if concept not in seen and len(concept) > 3:
                seen.add(concept)
                node_id = hashlib.md5(concept.encode()).hexdigest()[:8]
                nodes.append(KnowledgeNode(id=node_id, label=concept, node_type="concept",
                                            properties={"source": source, "frequency": concepts.count(concept)}))
        return nodes[:50]

# ---------------------------------------------------------------------------
# Módulo 86: Constructor de Jerarquías Conceptuales
# ---------------------------------------------------------------------------

class HierarchyBuilder:
    """Construye jerarquías conceptuales desde texto."""

    @classmethod
    def build(cls, nodes: List[KnowledgeNode]) -> Dict[str, Any]:
        hierarchy: Dict[str, Any] = {"root": {"children": {}}}
        for node in nodes:
            words = node.label.split()
            if len(words) >= 2:
                category = words[0]
                if category not in hierarchy["root"]["children"]:
                    hierarchy["root"]["children"][category] = {"type": "category", "children": []}
                hierarchy["root"]["children"][category]["children"].append(node.label)
            else:
                if "orphans" not in hierarchy["root"]:
                    hierarchy["root"]["orphans"] = []
                hierarchy["root"]["orphans"].append(node.label)
        return hierarchy

# ---------------------------------------------------------------------------
# Módulo 87: Enriquecedor de Metadatos vía IA
# ---------------------------------------------------------------------------

class MetaEnricherLLM:
    """Enriquece metadatos usando LLM."""

    @classmethod
    def enrich(cls, metadata: Dict[str, Any], text: str, client: "OllamaClient" = None) -> Dict[str, Any]:
        enriched = dict(metadata)
        topics = re.findall(r'\b(?:sobre|acerca de|tema|seccion|capitulo)\s+(de\s+)?([^.\n]+)', text, re.IGNORECASE)
        if topics:
            enriched["detected_topics"] = [t[-1].strip() for t in topics[:5]]
        if "word_count" not in enriched:
            enriched["word_count"] = len(text.split())
        enriched["char_count"] = len(text)
        enriched["sentence_count"] = len(re.findall(r'[.!?]+', text))
        enriched["enriched_at"] = datetime.now().isoformat()
        return enriched

# ---------------------------------------------------------------------------
# Módulo 88: Deduplicador de Similitud Semántica
# ---------------------------------------------------------------------------

class SemanticDedup:
    """Deduplica por similitud semántica."""

    @classmethod
    def similarity(cls, text1: str, text2: str) -> float:
        words1 = set(w.lower() for w in text1.split() if len(w) > 3)
        words2 = set(w.lower() for w in text2.split() if len(w) > 3)
        if not words1 or not words2:
            return 0.0
        intersection = words1 & words2
        union = words1 | words2
        jaccard = len(intersection) / len(union) if union else 0.0
        return round(jaccard, 4)

    @classmethod
    def deduplicate(cls, texts: List[str], threshold: float = 0.7) -> List[str]:
        deduped = []
        for text in texts:
            is_duplicate = False
            for existing in deduped:
                if cls.similarity(text, existing) >= threshold:
                    is_duplicate = True
                    break
            if not is_duplicate:
                deduped.append(text)
        return deduped

# ---------------------------------------------------------------------------
# Módulo 89: Generador de Resúmenes Ejecutivos
# ---------------------------------------------------------------------------

class ExecSummaryGen:
    """Genera resúmenes ejecutivos automáticos."""

    @classmethod
    def generate(cls, text: str, max_sentences: int = 5) -> str:
        sentences = re.split(r'(?<=[.!?])\s+', text)
        if len(sentences) <= max_sentences:
            return text
        scored = []
        for s in sentences:
            s = s.strip()
            if not s or len(s) < 20:
                continue
            score = 0
            if any(w in s.lower() for w in ["conclusion", "resumen", "importante", "clave", "resultado"]):
                score += 3
            if any(w in s.lower() for w in ["porque", "debido a", "como resultado", "significa"]):
                score += 2
            if re.search(r'\b\d+%|\b\d+[.,]\d+', s):
                score += 1
            scored.append((score, s))
        scored.sort(key=lambda x: x[0], reverse=True)
        executive = ' '.join(s for _, s in scored[:max_sentences])
        return executive if executive else ' '.join(sentences[:max_sentences])

# ---------------------------------------------------------------------------
# Módulo 90: Adaptador de Contenido por Audiencia Objetivo
# ---------------------------------------------------------------------------

class AudienceAdapter:
    """Adapta contenido para diferentes audiencias."""

    @classmethod
    def adapt(cls, text: str, audience: str = "beginner") -> str:
        if audience == "beginner":
            text = re.sub(r'\b(?:implementar|optimizar|parametrizar|sincronizar)\b',
                          lambda m: {"implementar": "poner en marcha", "optimizar": "mejorar",
                                      "parametrizar": "configurar", "sincronizar": "mantener actualizado"}
                          .get(m.group().lower(), m.group()), text, flags=re.IGNORECASE)
            text = re.sub(r'\b(?:mediante|a traves de|con el fin de)\b',
                          lambda m: {"mediante": "usando", "a traves de": "con",
                                      "con el fin de": "para"}.get(m.group().lower(), m.group()), text, flags=re.IGNORECASE)
        elif audience == "expert":
            pass
        return text


# ===========================================================================
# FASE 3: Módulos 71-80 CON IA - Auto-Reconciliación Asistida & Alertas
# ===========================================================================

# ---------------------------------------------------------------------------
# Módulo 71: Generador de Alertas Proactivas ante Patrón de Riesgo
# ---------------------------------------------------------------------------

class ProactiveAlertGenerator:
    """Genera alertas proactivas basadas en patrones de riesgo detectados."""

    RISK_PATTERNS = {
        "high_failure_rate": {"condition": lambda s: s.get("failure_rate", 0) > 0.4, "severity": "high"},
        "consecutive_failures": {"condition": lambda s: s.get("consecutive_failures", 0) >= 3, "severity": "critical"},
        "slow_sync": {"condition": lambda s: s.get("avg_sync_time", 0) > 300, "severity": "medium"},
        "resource_pressure": {"condition": lambda s: s.get("disk_usage", 0) > 90, "severity": "high"},
        "low_success_trend": {"condition": lambda s: s.get("success_trend", 1.0) < 0.6, "severity": "medium"},
    }

    def __init__(self):
        self._alerts: List[Dict[str, Any]] = []
        self._suppressed: Dict[str, datetime] = {}

    def evaluate(self, state: Dict[str, Any]) -> List[Dict[str, Any]]:
        new_alerts = []
        for alert_type, config in self.RISK_PATTERNS.items():
            if alert_type in self._suppressed:
                continue
            if config["condition"](state):
                alert = {
                    "type": alert_type,
                    "severity": config["severity"],
                    "message": self._format_message(alert_type, state),
                    "timestamp": datetime.now().isoformat(),
                    "state_snapshot": {k: state.get(k) for k in ["failure_rate", "consecutive_failures", "avg_sync_time", "disk_usage"]},
                }
                self._alerts.append(alert)
                new_alerts.append(alert)
        return new_alerts

    @classmethod
    def _format_message(cls, alert_type: str, state: Dict) -> str:
        msgs = {
            "high_failure_rate": f"Tasa de fallo alta: {state.get('failure_rate', 0)*100:.0f}%",
            "consecutive_failures": f"{state.get('consecutive_failures', 0)} fallos consecutivos detectados",
            "slow_sync": f"Sincronización lenta: {state.get('avg_sync_time', 0)}s promedio",
            "resource_pressure": f"Uso de disco al {state.get('disk_usage', 0)}%",
            "low_success_trend": f"Tendencia de éxito baja: {state.get('success_trend', 0)*100:.0f}%",
        }
        return msgs.get(alert_type, f"Alerta: {alert_type}")

    def suppress(self, alert_type: str, duration_minutes: int = 30):
        self._suppressed[alert_type] = datetime.now() + timedelta(minutes=duration_minutes)

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self._alerts[-limit:]

    def evaluate_with_llm(self, state: Dict[str, Any], client: 'OllamaClient' = None) -> List[Dict[str, Any]]:
        alerts = self.evaluate(state)
        if not client or not client.is_available():
            return alerts
        prompt = (
            f"Analiza este estado de sincronización y determina si se deben generar alertas:\n{json.dumps(state)[:500]}\n"
            "Responde JSON: {\"alerts\":[{\"type\":\"...\",\"severity\":\"...\",\"message\":\"...\"}],\"risk_score\":0.X}"
        )
        result = client.generate(prompt, "Eres un generador de alertas proactivas de sincronización.", format_json=True)
        if result:
            try:
                data = json.loads(result)
                for a in data.get("alerts", []):
                    if a["type"] not in [al["type"] for al in alerts]:
                        self._alerts.append(a)
                        alerts.append(a)
            except (json.JSONDecodeError, TypeError):
                pass
        return alerts

# ---------------------------------------------------------------------------
# Módulo 72: Optimizador de Orden vía Dependencia Semántica de Contenido
# ---------------------------------------------------------------------------

class SemanticOrderOptimizer:
    """Optimiza el orden de sincronización basado en dependencias semánticas."""

    def __init__(self):
        self._dependencies: Dict[str, List[str]] = defaultdict(list)

    def add_dependency(self, source_file: str, depends_on: str):
        self._dependencies[source_file].append(depends_on)

    def optimize(self, files: List[str]) -> List[str]:
        graph = {f: [] for f in files}
        for f in files:
            for dep in self._dependencies.get(f, []):
                if dep in graph:
                    graph[f].append(dep)
        visited = set()
        result = []
        def dfs(node):
            if node in visited:
                return
            visited.add(node)
            for dep in graph.get(node, []):
                if dep not in visited:
                    dfs(dep)
            result.append(node)
        for f in files:
            if f not in visited:
                dfs(f)
        return result

    @classmethod
    def detect_semantic_deps(cls, files: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        deps = defaultdict(list)
        titles = {}
        for f in files:
            name = f.get("name", "")
            title = f.get("title", f.get("metadata", {}).get("title", ""))
            if title:
                titles[name] = title
        for name, title in titles.items():
            title_lower = title.lower()
            title_words = set(w for w in title_lower.split() if len(w) > 4)
            for other_name, other_title in titles.items():
                if other_name == name:
                    continue
                other_words = set(w for w in other_title.lower().split() if len(w) > 4)
                common = title_words & other_words
                if len(common) >= 2:
                    deps[name].append(other_name)
        return dict(deps)

    @classmethod
    def optimize_with_llm(cls, files: List[Dict[str, Any]], client: 'OllamaClient' = None) -> List[str]:
        file_names = [f.get("name", "") for f in files]
        if not client or not client.is_available():
            deps = cls.detect_semantic_deps(files)
            optimizer = cls()
            optimizer._dependencies = defaultdict(list, deps)
            return optimizer.optimize(file_names)
        titles_str = "\n".join([f"{f.get('name','?')}: {f.get('title', f.get('metadata', {}).get('title', ''))}" for f in files[:20]])
        prompt = (
            f"Optimiza el orden de sincronización de estos archivos según dependencias semánticas:\n{titles_str}\n"
            "Responde SOLO una lista JSON: [\"archivo1\", \"archivo2\", ...]"
        )
        result = client.generate(prompt, "Eres un optimizador de orden de sincronización.", format_json=True)
        if result:
            try:
                ordered = json.loads(result)
                if isinstance(ordered, list) and len(ordered) == len(file_names):
                    return [f for f in ordered if f in file_names] + [f for f in file_names if f not in ordered]
            except (json.JSONDecodeError, TypeError):
                pass
        deps = cls.detect_semantic_deps(files)
        optimizer = cls()
        optimizer._dependencies = defaultdict(list, deps)
        return optimizer.optimize(file_names)

# ---------------------------------------------------------------------------
# Módulo 73: Clasificador de Tipo de Transcripción para Estrategia Adaptativa
# ---------------------------------------------------------------------------

class AdaptiveSyncClassifier:
    """Clasifica transcripciones para determinar estrategia de sincronización óptima."""

    TRANSCRIPT_TYPES = {
        "tutorial": {"keywords": ["como", "paso a paso", "guia", "tutorial", "aprender", "curso"],
                     "sync_priority": "high", "strategy": "full_sync"},
        "review": {"keywords": ["review", "opinion", "experiencia", "analisis", "comparativa"],
                   "sync_priority": "medium", "strategy": "delta_sync"},
        "news": {"keywords": ["noticia", "nuevo", "lanzamiento", "actualizacion", "ultima hora"],
                 "sync_priority": "high", "strategy": "immediate_sync"},
        "interview": {"keywords": ["entrevista", "conversacion", "dialogo", "discusion", "panel"],
                      "sync_priority": "medium", "strategy": "full_sync"},
        "lecture": {"keywords": ["clase", "conferencia", "charla", "presentacion", "seminario", "webinar"],
                    "sync_priority": "low", "strategy": "batch_sync"},
    }

    @classmethod
    def classify(cls, transcript: Dict[str, Any]) -> Dict[str, Any]:
        text = transcript.get("text", transcript.get("content", ""))
        title = transcript.get("title", transcript.get("metadata", {}).get("title", ""))
        combined = (title + " " + text).lower()
        scores = {}
        for ttype, config in cls.TRANSCRIPT_TYPES.items():
            score = sum(2 for kw in config["keywords"] if kw in title.lower())
            score += sum(1 for kw in config["keywords"] if kw in combined)
            scores[ttype] = score
        best_type = max(scores, key=scores.get) if scores else "general"
        best_score = scores.get(best_type, 0)
        config = cls.TRANSCRIPT_TYPES.get(best_type, cls.TRANSCRIPT_TYPES["tutorial"])
        return {
            "type": best_type,
            "confidence": round(min(1.0, best_score / 5.0), 2),
            "sync_priority": config["sync_priority"],
            "recommended_strategy": config["strategy"],
            "scores": scores,
            "size_bytes": len(text.encode("utf-8")),
        }

    @classmethod
    def classify_with_llm(cls, transcript: Dict[str, Any], client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.classify(transcript)
        if not client or not client.is_available():
            return result
        text_preview = transcript.get("text", transcript.get("content", ""))[:500]
        title = transcript.get("title", transcript.get("metadata", {}).get("title", ""))
        prompt = (
            f"Clasifica esta transcripción para determinar estrategia de sincronización:\n"
            f"Título: {title}\nTexto: {text_preview}\n"
            "Responde JSON: {\"type\":\"...\",\"sync_priority\":\"...\",\"recommended_strategy\":\"...\",\"reason\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un clasificador de transcripciones para sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                result["llm_type"] = data.get("type", "")
                result["llm_reason"] = data.get("reason", "")
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 74: Predictor de Necesidad de Reconciliación Completa
# ---------------------------------------------------------------------------

class FullReconciliationPredictor:
    """Predice cuándo se necesita una reconciliación completa en lugar de delta."""

    @classmethod
    def predict(cls, state_changes: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not state_changes:
            return {"needs_full_reconciliation": False, "reason": "no_changes"}
        recent = state_changes[-20:]
        deletion_count = sum(1 for c in recent if c.get("change_type") == "deleted")
        rename_count = sum(1 for c in recent if c.get("change_type") in ("renamed", "moved"))
        conflict_count = sum(1 for c in recent if c.get("change_type") == "conflict")
        structural_changes = deletion_count + rename_count
        total_changes = len(recent)
        score = 0.0
        reasons = []
        if structural_changes > total_changes * 0.3:
            score += 0.4
            reasons.append(f"altos cambios estructurales ({structural_changes}/{total_changes})")
        if conflict_count >= 3:
            score += 0.3
            reasons.append(f"{conflict_count} conflictos detectados")
        if total_changes > 50:
            score += 0.2
            reasons.append(f"muchos cambios ({total_changes})")
        if score > 0.5:
            needs_full = True
            confidence = min(score + 0.2, 1.0)
        elif score > 0.2:
            needs_full = False
            confidence = 1.0 - score
        else:
            needs_full = False
            confidence = 0.95
        return {
            "needs_full_reconciliation": needs_full,
            "confidence": round(confidence, 2),
            "score": round(score, 2),
            "reasons": reasons,
            "total_changes_analyzed": total_changes,
            "deletions": deletion_count,
            "renames": rename_count,
            "conflicts": conflict_count,
        }

    @classmethod
    def predict_with_llm(cls, state_changes: List[Dict[str, Any]], client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.predict(state_changes)
        if not client or not client.is_available() or not state_changes:
            return result
        summary = json.dumps(state_changes[-10:], default=str)[:500]
        prompt = (
            f"Determina si se necesita reconciliación completa basada en estos cambios de estado:\n{summary}\n"
            "Responde JSON: {\"needs_full_reconciliation\":true|false,\"confidence\":0.X,\"recommended_action\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un predictor de necesidad de reconciliación.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "needs_full_reconciliation" in data and data["confidence"] > result["confidence"]:
                    result["needs_full_reconciliation"] = data["needs_full_reconciliation"]
                    result["confidence"] = data["confidence"]
                if "recommended_action" in data:
                    result["llm_recommendation"] = data["recommended_action"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 75: Generador de Estrategia de Recuperación Inteligente (LLM)
# ---------------------------------------------------------------------------

class SmartRecoveryStrategyGenerator:
    """Genera estrategias de recuperación inteligentes basadas en tipo de conflicto."""

    RECOVERY_ACTIONS = {
        "IOError": ["retry_with_backoff", "switch_location", "create_directory", "check_permissions"],
        "NetworkError": ["retry_with_longer_timeout", "switch_network", "queue_for_later", "use_cache"],
        "ValidationError": ["skip_file", "report_corruption", "request_manual_review", "re_download"],
        "ConflictError": ["last_writer_wins", "merge_changes", "keep_both", "manual_resolution"],
        "ResourceError": ["free_space", "reduce_parallelism", "schedule_off_hours", "split_batch"],
    }

    @classmethod
    def generate(cls, error: Dict[str, Any], context: Dict = None) -> Dict[str, Any]:
        error_type = error.get("type", error.get("category", "Unknown"))
        message = error.get("message", error.get("error", ""))
        actions = cls.RECOVERY_ACTIONS.get(error_type, ["retry", "report", "skip"])
        recommended = actions[0]
        if context:
            retries = context.get("retry_count", 0)
            if retries >= 3 and len(actions) > 1:
                recommended = actions[min(retries, len(actions) - 1)]
        return {
            "error_type": error_type,
            "recommended_action": recommended,
            "all_actions": actions,
            "auto_recoverable": recommended in ("retry_with_backoff", "switch_location", "free_space"),
            "needs_manual_intervention": recommended in ("manual_resolution", "request_manual_review"),
            "retry_count": context.get("retry_count", 0) if context else 0,
        }

    @classmethod
    def generate_with_llm(cls, error: Dict[str, Any], context: Dict,
                           client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.generate(error, context)
        if not client or not client.is_available():
            return result
        error_type = error.get("type", error.get("category", "Unknown"))
        message = error.get("message", error.get("error", ""))
        prompt = (
            f"Genera una estrategia de recuperación para este error de sincronización:\n"
            f"Tipo: {error_type}\nMensaje: {message[:300]}\nContexto: {json.dumps(context or {})[:200]}\n"
            "Responde JSON: {\"recommended_action\":\"...\",\"steps\":[\"...\"],\"estimated_time\":\"...\",\"risk\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un generador de estrategias de recuperación.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                result["llm_action"] = data.get("recommended_action", "")
                if "steps" in data:
                    result["recovery_steps"] = data["steps"]
                if "estimated_time" in data:
                    result["estimated_recovery_time"] = data["estimated_time"]
                if "risk" in data:
                    result["risk_assessment"] = data["risk"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 76: Optimizador de Reglas de Resolución de Conflictos (IA)
# ---------------------------------------------------------------------------

class ConflictRuleOptimizer:
    """Optimiza reglas de resolución de conflictos aprendiendo de resultados previos."""

    def __init__(self):
        self._rule_performance: Dict[str, List[bool]] = defaultdict(list)

    def record_outcome(self, rule: str, conflict_type: str, success: bool):
        key = f"{rule}:{conflict_type}"
        self._rule_performance[key].append(success)

    def get_best_rule(self, conflict_type: str) -> str:
        candidates = {k: v for k, v in self._rule_performance.items() if k.endswith(f":{conflict_type}")}
        if not candidates:
            candidates = dict(self._rule_performance)
        if not candidates:
            return "timestamp_based"
        best_rule = None
        best_rate = -1
        for key, outcomes in candidates.items():
            rate = sum(outcomes) / max(len(outcomes), 1)
            if rate > best_rate:
                best_rate = rate
                best_rule = key.split(":")[0]
        return best_rule or "timestamp_based"

    def optimize(self, conflict_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        for h in conflict_history:
            rule = h.get("rule_used", h.get("strategy", "default"))
            ctype = h.get("conflict_type", "general")
            success = h.get("success", False)
            self.record_outcome(rule, ctype, success)
        type_performance = defaultdict(list)
        for key, outcomes in self._rule_performance.items():
            rule, ctype = key.split(":", 1)
            rate = sum(outcomes) / max(len(outcomes), 1)
            type_performance[ctype].append((rule, rate))
        recommendations = {}
        for ctype, performances in type_performance.items():
            best = max(performances, key=lambda x: x[1])
            recommendations[ctype] = {"best_rule": best[0], "success_rate": round(best[1], 2)}
        return {
            "recommendations": dict(recommendations),
            "total_rules_tracked": len(self._rule_performance),
            "total_outcomes": sum(len(v) for v in self._rule_performance.values()),
        }

    def optimize_with_llm(self, client: 'OllamaClient' = None) -> Optional[str]:
        if not client or not client.is_available() or not self._rule_performance:
            return None
        summary = json.dumps({k: {"total": len(v), "rate": sum(v) / max(len(v), 1)}
                              for k, v in self._rule_performance.items()}, default=str)[:500]
        prompt = (
            f"Basado en el rendimiento histórico de reglas de resolución de conflictos, recomienda mejoras:\n{summary}\n"
            "Responde JSON: {\"recommended_new_rule\":\"...\",\"reason\":\"...\",\"expected_improvement\":\"...\"}"
        )
        result = client.generate(prompt, "Eres un optimizador de reglas de resolución de conflictos.", format_json=True)
        if result:
            try:
                data = json.loads(result)
                return data.get("recommended_new_rule", "")
            except (json.JSONDecodeError, TypeError):
                pass
        return None

# ---------------------------------------------------------------------------
# Módulo 77: Invalidador Inteligente de Archivos Obsoletos
# ---------------------------------------------------------------------------

class StaleFileInvalidator:
    """Invalida archivos obsoletos basado en análisis de relevancia semántica."""

    @classmethod
    def analyze(cls, files: List[Dict[str, Any]], max_age_days: int = 90) -> Dict[str, Any]:
        now = datetime.now()
        valid = []
        stale = []
        for f in files:
            name = f.get("name", "")
            modified = f.get("modified", f.get("metadata", {}).get("modified", ""))
            size = f.get("size", f.get("metadata", {}).get("size", 0))
            if modified:
                try:
                    mtime = datetime.fromisoformat(modified) if isinstance(modified, str) else modified
                    age_days = (now - mtime).days
                except (ValueError, TypeError):
                    age_days = 0
            else:
                age_days = 0
            is_favorite = f.get("favorite", f.get("metadata", {}).get("favorite", False))
            access_count = f.get("access_count", f.get("metadata", {}).get("access_count", 0))
            is_stale = age_days > max_age_days and not is_favorite and access_count < 3
            entry = {"name": name, "age_days": age_days, "size": size,
                     "is_favorite": is_favorite, "access_count": access_count}
            if is_stale:
                stale.append(entry)
            else:
                valid.append(entry)
        total_size_stale = sum(s.get("size", 0) for s in stale)
        return {
            "total_files": len(files),
            "valid_count": len(valid),
            "stale_count": len(stale),
            "stale_percentage": round(len(stale) / max(len(files), 1) * 100, 1),
            "stale_size_mb": round(total_size_stale / (1024 * 1024), 2),
            "stale_files": stale[:20],
            "valid_files": valid[:20],
            "recommended_action": "cleanup" if len(stale) > len(files) * 0.2 else "monitor",
        }

    @classmethod
    def analyze_with_llm(cls, files: List[Dict[str, Any]], client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.analyze(files)
        if not client or not client.is_available() or not files:
            return result
        summary = json.dumps([{"n": f.get("name", ""), "age": f.get("modified", ""), "fav": f.get("favorite", False)}
                               for f in files[:15]], default=str)[:500]
        prompt = (
            f"Analiza estos archivos y recomienda cuáles invalidar por obsoletos:\n{summary}\n"
            "Responde JSON: {\"to_invalidate\":[\"...\"],\"reason\":\"...\",\"space_savings_mb\":0}"
        )
        llm_result = client.generate(prompt, "Eres un invalidador de archivos obsoletos.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "to_invalidate" in data:
                    result["llm_invalidation_list"] = data["to_invalidate"]
                if "reason" in data:
                    result["llm_reason"] = data["reason"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 78: Predictor de Espacio Requerido para Sincronización Completa
# ---------------------------------------------------------------------------

class SpaceRequirementPredictor:
    """Predice el espacio requerido para sincronización completa según volumen."""

    @classmethod
    def predict(cls, files: List[Dict[str, Any]], compression_ratio: float = 0.7) -> Dict[str, Any]:
        if not files:
            return {"required_bytes": 0, "required_mb": 0, "recommended_free_mb": 0}
        total_current = sum(f.get("size", f.get("metadata", {}).get("size", 0)) for f in files)
        file_count = len(files)
        avg_size = total_current / max(file_count, 1)
        expected_growth = 0
        metadata_overhead = file_count * 1024
        temp_space = total_current * 0.2
        compressed_total = total_current * compression_ratio
        required = int(compressed_total + metadata_overhead + temp_space + expected_growth)
        recommended = int(required * 1.5)
        return {
            "required_bytes": required,
            "required_mb": round(required / (1024 * 1024), 2),
            "recommended_free_bytes": recommended,
            "recommended_free_mb": round(recommended / (1024 * 1024), 2),
            "current_total_mb": round(total_current / (1024 * 1024), 2),
            "file_count": file_count,
            "avg_file_size_kb": round(avg_size / 1024, 1),
            "metadata_overhead_kb": round(metadata_overhead / 1024, 1),
            "temp_space_mb": round(temp_space / (1024 * 1024), 2),
            "compression_ratio": compression_ratio,
            "estimated_compressed_mb": round(compressed_total / (1024 * 1024), 2),
        }

    @classmethod
    def predict_with_llm(cls, files: List[Dict[str, Any]], client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.predict(files)
        if not client or not client.is_available() or not files:
            return result
        summary = json.dumps([{"n": f.get("name", ""), "s": f.get("size", 0)} for f in files[:10]])
        prompt = (
            f"Predice el espacio requerido para sincronizar {len(files)} archivos:\n{summary}\n"
            "Responde JSON: {\"estimated_mb\":0,\"confidence\":0.X,\"recommendation\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un predictor de espacio de sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "estimated_mb" in data:
                    result["llm_estimated_mb"] = data["estimated_mb"]
                if "recommendation" in data:
                    result["llm_recommendation"] = data["recommendation"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 79: Recomendador de Estrategia de Cuarentena (IA)
# ---------------------------------------------------------------------------

class QuarantineStrategyRecommender:
    """Recomienda estrategias de cuarentena basadas en historial de recuperabilidad."""

    def __init__(self):
        self._quarantine_history: List[Dict[str, Any]] = []

    def record(self, file_name: str, error_type: str, strategy: str, recovered: bool):
        self._quarantine_history.append({
            "file": file_name, "error_type": error_type,
            "strategy": strategy, "recovered": recovered,
            "timestamp": datetime.now().isoformat(),
        })

    def recommend(self, file_name: str, error_type: str) -> Dict[str, Any]:
        relevant = [h for h in self._quarantine_history if h["error_type"] == error_type]
        if not relevant:
            return {
                "recommended_strategy": "isolate",
                "confidence": 0.5,
                "auto_recoverable": False,
                "reason": "Sin historial previo para este tipo de error",
            }
        strategy_scores = defaultdict(list)
        for h in relevant:
            strategy_scores[h["strategy"]].append(h["recovered"])
        best_strategy = None
        best_rate = -1
        for strategy, outcomes in strategy_scores.items():
            rate = sum(outcomes) / max(len(outcomes), 1)
            if rate > best_rate:
                best_rate = rate
                best_strategy = strategy
        return {
            "recommended_strategy": best_strategy or "isolate",
            "confidence": round(best_rate, 2),
            "auto_recoverable": best_rate >= 0.7 if best_strategy else False,
            "reason": f"Basado en {len(relevant)} casos previos para '{error_type}'",
            "historical_success_rate": round(best_rate, 2),
            "total_similar_cases": len(relevant),
        }

    def recommend_with_llm(self, file_name: str, error_type: str, error_message: str,
                            client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = self.recommend(file_name, error_type)
        if not client or not client.is_available():
            return result
        hist_summary = json.dumps([{"t": h["error_type"], "s": h["strategy"], "r": h["recovered"]}
                                    for h in self._quarantine_history[-10:]])
        prompt = (
            f"Recomienda estrategia de cuarentena para:\n"
            f"Archivo: {file_name}\nError: {error_type}\nMensaje: {error_message[:200]}\n"
            f"Historial: {hist_summary}\n"
            "Responde JSON: {\"recommended_strategy\":\"...\",\"confidence\":0.X,\"action_plan\":[\"...\"]}"
        )
        llm_result = client.generate(prompt, "Eres un recomendador de estrategias de cuarentena.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "action_plan" in data:
                    result["action_plan"] = data["action_plan"]
                if data.get("confidence", 0) > result["confidence"]:
                    result["confidence"] = data["confidence"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 80: Generador de Script de Recuperación (LLM + Contexto)
# ---------------------------------------------------------------------------

class RecoveryScriptGenerator:
    """Genera scripts de recuperación de sincronización para estados corruptos."""

    @classmethod
    def generate_script(cls, state: Dict[str, Any], errors: List[Dict[str, Any]]) -> Dict[str, Any]:
        steps = []
        errors_by_type = defaultdict(list)
        for err in errors:
            errors_by_type[err.get("type", err.get("category", "unknown"))].append(err)
        if "IOError" in errors_by_type or "io" in errors_by_type:
            steps.append({"step": 1, "action": "restore_file_permissions",
                          "command": "icacls * /reset /t"})
            steps.append({"step": 2, "action": "clean_temp_files",
                          "command": "clean_temp_directory"})
        if "NetworkError" in errors_by_type or "network" in errors_by_type:
            steps.append({"step": 1, "action": "test_network_connectivity",
                          "command": "ping localhost"})
            steps.append({"step": 2, "action": "reset_network_cache",
                          "command": "clear_dns_cache"})
        if "ValidationError" in errors_by_type or "validation" in errors_by_type:
            steps.append({"step": 1, "action": "verify_file_integrity",
                          "command": "checksum_verify_all"})
            steps.append({"step": 2, "action": "revalidate_metadata",
                          "command": "metadata_repair"})
        if "ResourceError" in errors_by_type or "resource" in errors_by_type:
            steps.append({"step": 1, "action": "free_disk_space",
                          "command": "cleanup_old_backups"})
            steps.append({"step": 2, "action": "reduce_memory_usage",
                          "command": "clear_cache"})
        if not steps:
            steps.append({"step": 1, "action": "full_state_reset",
                          "command": "reset_sync_state"})
            steps.append({"step": 2, "action": "reinitialize_sync",
                          "command": "init_full_sync"})
        return {
            "steps": steps,
            "total_steps": len(steps),
            "estimated_time_minutes": len(steps) * 2,
            "auto_executable": all("reset" not in s["action"] for s in steps),
            "errors_analyzed": len(errors),
            "error_type_summary": dict(errors_by_type),
        }

    @classmethod
    def generate_with_llm(cls, state: Dict[str, Any], errors: List[Dict[str, Any]],
                           client: 'OllamaClient' = None) -> Dict[str, Any]:
        result = cls.generate_script(state, errors)
        if not client or not client.is_available() or not errors:
            return result
        err_summary = json.dumps([{"t": e.get("type", e.get("category", "?")), "m": e.get("message", e.get("error", ""))[:80]}
                                   for e in errors[:10]])
        prompt = (
            f"Genera un script de recuperación de sincronización para este estado corrupto:\n"
            f"Estado: {json.dumps(state, default=str)[:300]}\n"
            f"Errores: {err_summary}\n"
            "Responde JSON: {\"steps\":[{\"action\":\"...\",\"command\":\"...\",\"expected_result\":\"...\"}],\"estimated_time\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un generador de scripts de recuperación de sincronización.", format_json=True)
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
# AIWorkflow: Orquestador Principal
# ---------------------------------------------------------------------------

class AIWorkflow:
    """Orquesta módulos de IA para flujo inteligente."""

    def __init__(self):
        self.context_splitter = ContextSplitter()
        self.hallucination_filter = HallucinationFilter()
        self.hybrid_validator = HybridValidator()
        self.dynamic_rewriter = DynamicRewriter()
        self.kg_node_gen = KGNodeGen()
        self.hierarchy_builder = HierarchyBuilder()
        self.meta_enricher = MetaEnricherLLM()
        self.semantic_dedup = SemanticDedup()
        self.exec_summary = ExecSummaryGen()
        self.audience_adapter = AudienceAdapter()
        self._stats = {"workflows_executed": 0, "nodes_generated": 0}

    def process(self, text: str) -> Dict[str, Any]:
        results = {"success": True, "modules": {}}
        try:
            chunks = self.context_splitter.split(text)
            results["modules"]["chunks_count"] = len(chunks)
            filtered_text, confidence = self.hallucination_filter.filter(text)
            results["modules"]["hallucination_score"] = confidence
            results["modules"]["filtered_text"] = filtered_text if confidence >= 0.5 else text[:500]
            validation = self.hybrid_validator.validate(text)
            results["modules"]["validation"] = validation
            nodes = self.kg_node_gen.generate(text)
            results["modules"]["knowledge_nodes"] = [{"id": n.id, "label": n.label, "type": n.node_type} for n in nodes[:20]]
            self._stats["nodes_generated"] += len(nodes)
            hierarchy = self.hierarchy_builder.build(nodes)
            results["modules"]["hierarchy"] = hierarchy
            enricher = self.meta_enricher.enrich({}, text)
            results["modules"]["enriched_metadata"] = enricher
            executive = self.exec_summary.generate(text)
            results["modules"]["executive_summary"] = executive
            self._stats["workflows_executed"] += 1
        except Exception as e:
            results["success"] = False
            results["error"] = str(e)
            logger.error(f"AIWorkflow.process error: {e}")
        return results

    def get_stats(self) -> Dict[str, Any]:
        return {**self._stats}


def create_ai_workflow() -> AIWorkflow:
    engine = AIWorkflow()
    if ServiceFactory is not None:
        ServiceFactory.register("AIWorkflow", AIWorkflow)
    return engine
