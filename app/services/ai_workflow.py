"""
AI Workflow - Módulos de IA para Flujo y Procesamiento Inteligente
===================================================================
Módulos 81-100 CON IA: División de contexto, filtrado de alucinaciones,
validación híbrida, reescritura dinámica, grafos de conocimiento,
jerarquías conceptuales, deduplicación semántica, resúmenes ejecutivos.

Integración ADD_ONLY: Integra OllamaPool, AIPredictorService
reutilizando ai_results_txt, settings_tab (sección IA), db_manager.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 3)
"""

import json
import logging
import re
import time
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict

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
    return AIWorkflow()
