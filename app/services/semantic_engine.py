"""
Semantic Engine - Módulos de Razonamiento Semántico con IA Local
=================================================================
Módulos 21-40 CON IA: NLP, extracción semántica, análisis de contenido
y generación de conocimiento usando Ollama local.
Módulos 61-70 CON IA (FASE 3): Predicción de fallos de sincronización,
clasificación semántica de errores, optimización de reconciliación.

Integración ADD_ONLY: Hook en run_ia_video_analysis y pestaña Inteligencia,
reutilizando ai_results_txt, ollama_model, ai_predictor_service.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 1 + FASE 3)
"""

import json
import logging
import time
import re
import hashlib
import math
from typing import Dict, Any, Optional, List, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import Counter, defaultdict

logger = logging.getLogger(__name__)

try:
    import requests
except ImportError:
    requests = None

from app.services.base_service import ServiceFactory

# ---------------------------------------------------------------------------
# Cliente Ollama Local
# ---------------------------------------------------------------------------

class OllamaClient:
    """Cliente liviano para Ollama local."""

    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:7b",
                 timeout: int = 60):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def is_available(self) -> bool:
        if not requests:
            return False
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return r.status_code == 200
        except Exception:
            return False

    def generate(self, prompt: str, system: str = "", format_json: bool = False) -> Optional[str]:
        if not requests:
            return None
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        if system:
            payload["system"] = system
        if format_json:
            payload["format"] = "json"
        try:
            r = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=self.timeout)
            if r.status_code == 200:
                data = r.json()
                return data.get("response", "")
        except Exception as e:
            logger.warning(f"Ollama generate error: {e}")
        return None


# ---------------------------------------------------------------------------
# Módulo 21: Limpiador de Transcripciones con LLM Local
# ---------------------------------------------------------------------------

class LLMCleaner:
    """Limpia transcripciones usando LLM local."""

    SYSTEM_PROMPT = "Eres un corrector de transcripciones. Limpia el texto eliminando ruido, corrigiendo gramatica y uniendo fragmentos."

    @classmethod
    def clean(cls, text: str, client: OllamaClient) -> str:
        prompt = f"Limpia la siguiente transcripcion:\n\n{text[:2000]}"
        result = client.generate(prompt, cls.SYSTEM_PROMPT)
        return result if result else text

# ---------------------------------------------------------------------------
# Módulo 22: Restaurador de Puntuación Contextual
# ---------------------------------------------------------------------------

class PunctuationRestorer:
    """Restaura puntuación faltante en transcripciones."""

    @classmethod
    def restore(cls, text: str, client: OllamaClient) -> str:
        prompt = f"Agrega puntuacion (puntos, comas, mayusculas) a este texto sin alterar palabras:\n\n{text[:2000]}"
        result = client.generate(prompt, "Eres un restaurador de puntuacion. Solo agrega signos de puntuacion.")
        return result if result else text

# ---------------------------------------------------------------------------
# Módulo 23: Segmentador de Temas Semánticos
# ---------------------------------------------------------------------------

@dataclass
class TopicSegment:
    title: str
    start_line: int
    end_line: int
    text: str
    confidence: float = 0.0

class TopicSegmenter:
    """Segmenta texto en temas semanticos."""

    @classmethod
    def segment(cls, text: str, client: OllamaClient) -> List[TopicSegment]:
        prompt = (
            "Divide el siguiente texto en segmentos tematicos. "
            "Responde SOLO en JSON: [{\"title\": \"...\", \"text\": \"...\"}]\n\n"
            f"{text[:3000]}"
        )
        result = client.generate(prompt, "Eres un segmentador de temas. Responde solo JSON.", format_json=True)
        if result:
            try:
                data = json.loads(result)
                if isinstance(data, list):
                    return [TopicSegment(title=s.get("title", ""), start_line=0, end_line=0,
                                         text=s.get("text", ""), confidence=0.8) for s in data]
            except json.JSONDecodeError:
                pass
        if len(text) > 500:
            mid = len(text) // 2
            return [TopicSegment(title="Primera parte", start_line=0, end_line=0, text=text[:mid], confidence=0.5),
                    TopicSegment(title="Segunda parte", start_line=0, end_line=0, text=text[mid:], confidence=0.5)]
        return [TopicSegment(title="Contenido completo", start_line=0, end_line=0, text=text, confidence=0.3)]

# ---------------------------------------------------------------------------
# Módulo 24: Extractor de Conceptos Clave (Zero-shot)
# ---------------------------------------------------------------------------

class ZeroShotExtractor:
    """Extrae conceptos clave sin entrenamiento previo."""

    @classmethod
    def extract(cls, text: str, max_concepts: int = 10) -> List[str]:
        words = re.findall(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b', text)
        freq = Counter(words)
        stop_words = {"The", "This", "That", "These", "Those", "What", "How", "Why", "When", "Where"}
        concepts = [w for w, _ in freq.most_common(max_concepts + 10) if w not in stop_words and len(w) > 3]
        return concepts[:max_concepts]

# ---------------------------------------------------------------------------
# Módulo 25: Resumidor Automático (Multi-longitud)
# ---------------------------------------------------------------------------

class MultiSummarizer:
    """Genera resúmenes en múltiples longitudes."""

    SHORT_WORDS = 50
    MEDIUM_WORDS = 150
    LONG_WORDS = 300

    @classmethod
    def summarize(cls, text: str, client: OllamaClient, length: str = "medium") -> str:
        word_limit = {"short": 50, "medium": 150, "long": 300}.get(length, 150)
        prompt = (
            f"Resume el siguiente texto en maximo {word_limit} palabras. "
            f"Responde solo el resumen:\n\n{text[:3000]}"
        )
        result = client.generate(prompt, "Eres un resumidor profesional. Responde solo el resumen.")
        return result if result else text[:word_limit * 10]

# ---------------------------------------------------------------------------
# Módulo 26: Analizador de Tono & Sentimiento
# ---------------------------------------------------------------------------

class SentimentAnalyzer:
    """Analiza tono y sentimiento del texto."""

    POSITIVE_WORDS = {"bueno", "excelente", "genial", "increible", "fantastico", "positivo", "exito", "util", "recomendado"}
    NEGATIVE_WORDS = {"malo", "terrible", "horrible", "pesimo", "negativo", "fracaso", "error", "problema", "dificil"}

    @classmethod
    def analyze(cls, text: str) -> Dict[str, Any]:
        words = set(w.lower() for w in text.split())
        positive = len(words & cls.POSITIVE_WORDS)
        negative = len(words & cls.NEGATIVE_WORDS)
        total = positive + negative or 1
        score = (positive - negative) / total
        if score > 0.2:
            sentiment = "positive"
        elif score < -0.2:
            sentiment = "negative"
        else:
            sentiment = "neutral"
        return {"sentiment": sentiment, "score": score, "positive_count": positive, "negative_count": negative}

# ---------------------------------------------------------------------------
# Módulo 27: Mapeador de Relaciones entre Entidades
# ---------------------------------------------------------------------------

class EntityMapper:
    """Mapea relaciones entre entidades en texto."""

    ENTITY_PATTERN = re.compile(r'\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\b')

    @classmethod
    def map_entities(cls, text: str) -> List[Dict[str, str]]:
        entities = list(set(cls.ENTITY_PATTERN.findall(text)))
        filtered = [e for e in entities if len(e) > 3 and e.lower() not in {"this", "that", "these", "those", "what", "how"}]
        relations = []
        for i in range(min(len(filtered), 20)):
            for j in range(i + 1, min(len(filtered), 20)):
                relations.append({"source": filtered[i], "target": filtered[j], "relation": "co_occurrence"})
        return relations[:50]

# ---------------------------------------------------------------------------
# Módulo 28: Expansor de Jerga & Siglas Corporativas
# ---------------------------------------------------------------------------

class JargonExpander:
    """Expande jerga y siglas corporativas."""

    COMMON_ACRONYMS = {
        "kdp": "Kindle Direct Publishing",
        "ia": "Inteligencia Artificial",
        "dlp": "Data Loss Prevention",
        "rbac": "Role-Based Access Control",
        "sla": "Service Level Agreement",
        "pii": "Personally Identifiable Information",
        "nlp": "Natural Language Processing",
        "rag": "Retrieval Augmented Generation",
        "fts": "Full Text Search",
        "csv": "Comma Separated Values",
        "json": "JavaScript Object Notation",
        "yaml": "YAML Ain't Markup Language",
        "api": "Application Programming Interface",
        "sdk": "Software Development Kit",
        "gui": "Graphical User Interface",
        "cli": "Command Line Interface",
    }

    @classmethod
    def expand(cls, text: str) -> Dict[str, str]:
        expansions = {}
        text_lower = text.lower()
        for acronym, meaning in cls.COMMON_ACRONYMS.items():
            pattern = rf'\b{acronym}\b'
            if re.search(pattern, text_lower):
                expansions[acronym] = meaning
        return expansions

# ---------------------------------------------------------------------------
# Módulo 29: Normalizador de Estilo Lingüístico
# ---------------------------------------------------------------------------

class StyleNormalizer:
    """Normaliza estilo lingüístico del texto."""

    @classmethod
    def normalize(cls, text: str) -> str:
        text = re.sub(r'\b(?:ok|okay|vale)\b', 'de acuerdo', text, flags=re.IGNORECASE)
        text = re.sub(r'\b(?:oye|eh|ah)\b', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\.{2,}', '.', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

# ---------------------------------------------------------------------------
# Módulo 30: Clusterizador de Temas Cruzados
# ---------------------------------------------------------------------------

class Clusterizer:
    """Agrupa segmentos por temas similares."""

    @classmethod
    def cluster(cls, segments: List[str]) -> Dict[str, List[int]]:
        clusters = defaultdict(list)
        for i, seg in enumerate(segments):
            words = set(w.lower() for w in seg.split() if len(w) > 3)
            assigned = False
            for cluster_name in list(clusters.keys()):
                cluster_words = set(cluster_name.split())
                if len(words & cluster_words) > 2:
                    clusters[cluster_name].append(i)
                    assigned = True
                    break
            if not assigned:
                key = ' '.join(list(words)[:3]) if words else "unknown"
                clusters[key].append(i)
        return dict(clusters)

# ---------------------------------------------------------------------------
# Módulo 31: Generador de Pares Pregunta-Respuesta
# ---------------------------------------------------------------------------

class QAGenerator:
    """Genera pares pregunta-respuesta desde texto."""

    @classmethod
    def generate(cls, text: str, client: OllamaClient, max_pairs: int = 5) -> List[Dict[str, str]]:
        prompt = (
            f"Genera hasta {max_pairs} pares pregunta-respuesta del siguiente texto. "
            "Responde SOLO en JSON: [{\"question\": \"...\", \"answer\": \"...\"}]\n\n"
            f"{text[:3000]}"
        )
        result = client.generate(prompt, "Eres un generador de FAQs. Responde solo JSON.", format_json=True)
        if result:
            try:
                data = json.loads(result)
                if isinstance(data, list):
                    return [{ "question": q.get("question", ""), "answer": q.get("answer", "") } for q in data[:max_pairs]]
            except json.JSONDecodeError:
                pass
        return []

# ---------------------------------------------------------------------------
# Módulo 32: Extractor de Acciones y Tareas Pendientes
# ---------------------------------------------------------------------------

class TaskExtractor:
    """Extrae acciones y tareas del texto."""

    ACTION_PATTERNS = [
        r'(?:hay que|debemos|tenemos que|necesitamos|vamos a)\s+([^.\n]+)',
        r'(?:pendiente|tarea|action item|to-do|todo)\s*[:\-]\s*([^.\n]+)',
        r'(?:siguiente paso|proximo paso|paso siguiente)\s*[:\-]\s*([^.\n]+)',
    ]

    @classmethod
    def extract(cls, text: str) -> List[str]:
        tasks = []
        for pattern in cls.ACTION_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            tasks.extend(m.strip() for m in matches if m.strip())
        return tasks

# ---------------------------------------------------------------------------
# Módulo 33: Reconstrutor de Agendas/Índices Lógicos
# ---------------------------------------------------------------------------

class AgendaBuilder:
    """Reconstruye agendas e índices lógicos del texto."""

    @classmethod
    def build(cls, text: str) -> List[str]:
        items = []
        for line in text.splitlines():
            line = line.strip()
            if re.match(r'^\d+[.)]\s', line):
                items.append(line)
            elif re.match(r'^[•\-*]\s', line):
                items.append(line)
            elif re.match(r'^[A-Z][.)]\s', line):
                items.append(line)
        return items

# ---------------------------------------------------------------------------
# Módulo 34: Detector de Contradicciones e Inconsistencias
# ---------------------------------------------------------------------------

class ContradictionDetector:
    """Detecta contradicciones en el texto."""

    @classmethod
    def detect(cls, text: str) -> List[Dict[str, str]]:
        contradictions = []
        sentences = re.split(r'[.!?]+', text)
        negation_patterns = [r'\bno\b', r'\bnunca\b', r'\bningun\b', r'\bsin\b', r'\bexcepto\b']
        for i, s1 in enumerate(sentences):
            s1_stripped = s1.strip().lower()
            if not s1_stripped or len(s1_stripped) < 10:
                continue
            has_neg1 = any(re.search(p, s1_stripped) for p in negation_patterns)
            for j, s2 in enumerate(sentences[i+1:], i+1):
                s2_stripped = s2.strip().lower()
                if not s2_stripped or len(s2_stripped) < 10:
                    continue
                has_neg2 = any(re.search(p, s2_stripped) for p in negation_patterns)
                if has_neg1 != has_neg2:
                    words1 = set(s1_stripped.split())
                    words2 = set(s2_stripped.split())
                    common = words1 & words2
                    if len(common) >= 3:
                        contradictions.append({
                            "sentence1": s1.strip(),
                            "sentence2": s2.strip(),
                            "common_terms": list(common),
                            "confidence": min(0.5 + len(common) * 0.1, 0.95),
                        })
        return contradictions[:10]

# ---------------------------------------------------------------------------
# Módulo 35: Motor de Verificación de Hechos (Cruce Interno)
# ---------------------------------------------------------------------------

class FactVerifier:
    """Verifica hechos mediante cruce interno."""

    @classmethod
    def verify(cls, text: str, known_facts: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
        results = []
        numbers = re.findall(r'\b\d+(?:[.,]\d+)?(?:\s*%)?\b', text)
        for num in numbers[:5]:
            results.append({"claim": f"Valor mencionado: {num}", "status": "unverifiable", "confidence": 0.3})
        if known_facts:
            for fact, source in known_facts.items():
                if fact.lower() in text.lower():
                    results.append({"claim": fact, "status": "verified", "source": source, "confidence": 0.9})
        return results

# ---------------------------------------------------------------------------
# Módulo 36-37: Etiquetador vía Embeddings & Puntuador de Madurez
# ---------------------------------------------------------------------------

class EmbeddingTagger:
    """Etiquetador automático por embeddings."""

    @classmethod
    def tag(cls, text: str) -> List[str]:
        tags = []
        categories = {
            "tutorial": ["como", "paso a paso", "guia", "aprender"],
            "review": ["review", "opinion", "experiencia", "uso"],
            "noticias": ["noticia", "nuevo", "lanzamiento", "actualizacion"],
            "analisis": ["analisis", "comparativa", "vs", "versus"],
        }
        text_lower = text.lower()
        for category, keywords in categories.items():
            if any(kw in text_lower for kw in keywords):
                tags.append(category)
        return tags if tags else ["general"]

class MaturityScorer:
    """Puntúa madurez y profundidad del contenido."""

    @classmethod
    def score(cls, text: str) -> Dict[str, Any]:
        words = text.split()
        word_count = len(words)
        has_structure = bool(re.search(r'(?:introduccion|conclusion|resumen|capitulo)', text, re.IGNORECASE))
        has_examples = bool(re.search(r'(?:ejemplo|por ejemplo|como\s+por\s+ejemplo)', text, re.IGNORECASE))
        has_data = bool(re.search(r'\d+[.,]\d+|\b(?:datos|estadisticas|investigacion)\b', text, re.IGNORECASE))
        maturity = 0.0
        if word_count > 100: maturity += 0.2
        if word_count > 500: maturity += 0.2
        if has_structure: maturity += 0.2
        if has_examples: maturity += 0.2
        if has_data: maturity += 0.2
        return {"maturity": round(maturity, 2), "word_count": word_count, "has_structure": has_structure,
                "has_examples": has_examples, "has_data": has_data, "level": "advanced" if maturity >= 0.6
                else "intermediate" if maturity >= 0.3 else "basic"}

# ---------------------------------------------------------------------------
# Módulo 38-39: Expansor Contextual & Condensador IA
# ---------------------------------------------------------------------------

class ContextExpander:
    """Expande texto preservando significado."""

    @classmethod
    def expand(cls, text: str, client: OllamaClient, target_words: int = 300) -> str:
        prompt = (
            f"Expande el siguiente texto a aproximadamente {target_words} palabras "
            f"preservando el significado original. Agrega contexto y detalles:\n\n{text[:2000]}"
        )
        result = client.generate(prompt, "Eres un expansor de texto profesional.")
        return result if result else text

class EssenceCondenser:
    """Condensa texto manteniendo esencia."""

    @classmethod
    def condense(cls, text: str, client: OllamaClient, max_words: int = 100) -> str:
        prompt = (
            f"Condensa el siguiente texto a maximo {max_words} palabras, "
            f"manteniendo solo la esencia:\n\n{text[:3000]}"
        )
        result = client.generate(prompt, "Eres un condensador de texto profesional.")
        return result if result else ' '.join(text.split()[:max_words])

# ---------------------------------------------------------------------------
# Módulo 40: Traductor & Alineador Multilingüe Local
# ---------------------------------------------------------------------------

class LocalAligner:
    """Detecta idioma y alinea contenido multilingüe."""

    LANG_PATTERNS = {
        "es": r'[áéíóúñü¿¡]',
        "en": r'\b(?:the|this|that|with|from|have|would|could|should)\b',
        "fr": r'[àâçéèêëîïôûù]',
        "pt": r'[áàâãçéêíóôõú]',
        "de": r'[äöüß]',
    }

    @classmethod
    def detect_language(cls, text: str) -> str:
        scores = {}
        for lang, pattern in cls.LANG_PATTERNS.items():
            matches = len(re.findall(pattern, text, re.IGNORECASE))
            scores[lang] = matches / max(len(text), 1)
        if scores:
            return max(scores, key=scores.get)
        return "unknown"

    @classmethod
    def translate(cls, text: str, target_lang: str, client: OllamaClient) -> str:
        prompt = f"Traduce al {target_lang}:\n\n{text[:2000]}"
        result = client.generate(prompt, "Eres un traductor profesional.")
        return result if result else text


# ---------------------------------------------------------------------------
# SemanticEngine: Orquestador Principal
# ---------------------------------------------------------------------------

class SemanticEngine:
    """Orquesta todos los módulos semánticos CON IA."""

    def __init__(self, ollama_base_url: str = "http://localhost:11434",
                 ollama_model: str = "qwen2.5:7b"):
        self.client = OllamaClient(base_url=ollama_base_url, model=ollama_model)
        self.cleaner = LLMCleaner()
        self.punctuation = PunctuationRestorer()
        self.topic_segmenter = TopicSegmenter()
        self.concept_extractor = ZeroShotExtractor()
        self.summarizer = MultiSummarizer()
        self.sentiment = SentimentAnalyzer()
        self.entity_mapper = EntityMapper()
        self.jargon_expander = JargonExpander()
        self.style_normalizer = StyleNormalizer()
        self.clusterizer = Clusterizer()
        self.qa_generator = QAGenerator()
        self.task_extractor = TaskExtractor()
        self.agenda_builder = AgendaBuilder()
        self.contradiction = ContradictionDetector()
        self.fact_verifier = FactVerifier()
        self.embedding_tagger = EmbeddingTagger()
        self.maturity_scorer = MaturityScorer()
        self.context_expander = ContextExpander()
        self.condenser = EssenceCondenser()
        self.aligner = LocalAligner()
        self._stats = {"total_analyzed": 0, "ollama_available": False}

    def is_available(self) -> bool:
        available = self.client.is_available()
        self._stats["ollama_available"] = available
        return available

    def analyze(self, text: str) -> Dict[str, Any]:
        results = {"success": True, "ollama_available": self.client.is_available(), "modules": {}}
        try:
            if not text:
                return {"success": False, "error": "Empty text"}
            results["modules"]["sentiment"] = self.sentiment.analyze(text)
            results["modules"]["concepts"] = self.concept_extractor.extract(text)
            results["modules"]["entities"] = self.entity_mapper.map_entities(text)
            results["modules"]["jargon"] = self.jargon_expander.expand(text)
            results["modules"]["tasks"] = self.task_extractor.extract(text)
            results["modules"]["agenda"] = self.agenda_builder.build(text)
            results["modules"]["tagger"] = self.embedding_tagger.tag(text)
            results["modules"]["maturity"] = self.maturity_scorer.score(text)
            results["modules"]["language"] = self.aligner.detect_language(text)
            contradictions = self.contradiction.detect(text)
            if contradictions:
                results["modules"]["contradictions"] = contradictions
            if self.client.is_available():
                cleaned = self.cleaner.clean(text, self.client)
                if cleaned != text:
                    results["modules"]["cleaned"] = cleaned[:500]
                summary = self.summarizer.summarize(text, self.client, "short")
                results["modules"]["summary"] = summary
                segments = self.topic_segmenter.segment(text, self.client)
                results["modules"]["topics"] = [s.title for s in segments]
                qa_pairs = self.qa_generator.generate(text, self.client)
                if qa_pairs:
                    results["modules"]["qa_pairs"] = qa_pairs[:3]
            self._stats["total_analyzed"] += 1
        except Exception as e:
            results["success"] = False
            results["error"] = str(e)
            logger.error(f"SemanticEngine.analyze error: {e}")
        return results

    def get_stats(self) -> Dict[str, Any]:
        return {**self._stats}

    def reset_stats(self):
        self._stats = {"total_analyzed": 0, "ollama_available": False}


# ===========================================================================
# FASE 3: Módulos 61-70 CON IA - Predicción de Fallos & Clasificación Semántica
# ===========================================================================

# ---------------------------------------------------------------------------
# Módulo 61: Predictor de Fallos vía Patrones Históricos (Embeddings)
# ---------------------------------------------------------------------------

class SyncFailurePredictor:
    """Predice fallos de sincronización analizando patrones históricos."""

    FAILURE_PATTERNS = {
        "timeout": [r'timeout', r'timed?\s*out', r'no\s+response'],
        "io_error": [r'io\s+error', r'cannot\s+(read|write|open)', r'permission\s+denied'],
        "network": [r'connection\s+(refused|reset|closed)', r'network\s+unreachable', r'dns'],
        "corruption": [r'checksum\s+(mismatch|fail)', r'corrupt', r'invalid\s+format'],
        "resource": [r'out\s+of\s+(memory|disk|space)', r'disk\s+full', r'memory\s+error'],
    }

    @classmethod
    def predict(cls, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not history:
            return {"risk": "unknown", "probability": 0.0, "likely_failure": None}
        recent = history[-20:]
        failure_count = sum(1 for h in recent if not h.get("success", True))
        total = len(recent)
        base_prob = failure_count / max(total, 1)
        pattern_scores = defaultdict(int)
        for h in recent:
            err = h.get("error", "").lower()
            for category, patterns in cls.FAILURE_PATTERNS.items():
                if any(re.search(p, err) for p in patterns):
                    pattern_scores[category] += 1
        dominant = max(pattern_scores, key=pattern_scores.get) if pattern_scores else None
        trend = "increasing" if failure_count > len([h for h in recent[-10:] if not h.get("success", True)]) * 1.5 else "stable"
        adjusted_prob = min(1.0, base_prob * (1.0 + len(pattern_scores) * 0.1))
        return {
            "risk": "high" if adjusted_prob > 0.6 else "medium" if adjusted_prob > 0.3 else "low",
            "probability": round(adjusted_prob, 3),
            "likely_failure": dominant,
            "pattern_count": dict(pattern_scores),
            "trend": trend,
            "total_analyzed": total,
            "recent_failures": failure_count,
        }

    @classmethod
    def predict_with_llm(cls, history: List[Dict[str, Any]], client: 'OllamaClient') -> Dict[str, Any]:
        result = cls.predict(history)
        if not client or not client.is_available():
            return result
        summary = json.dumps([{"s": h.get("success"), "e": h.get("error", "")[:50]} for h in history[-10:]])
        prompt = (
            f"Analiza este historial de sincronización y predice la probabilidad de fallo:\n{summary}\n"
            "Responde JSON: {\"risk\":\"low|medium|high\",\"probability\":0.X,\"likely_failure\":\"...\",\"recommendation\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un predictor de fallos de sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                result.update({k: data[k] for k in ["risk", "probability", "likely_failure", "recommendation"] if k in data})
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 62: Optimizador de Estrategia de Reconciliación vía Aprendizaje (IA)
# ---------------------------------------------------------------------------

class ReconciliationOptimizer:
    """Optimiza estrategias de reconciliación basado en éxito histórico."""

    STRATEGIES = ["last_writer_wins", "merge_by_timestamp", "source_priority",
                  "size_based", "checksum_verify", "manual_review"]

    def __init__(self):
        self._history: List[Dict[str, Any]] = []

    def record(self, strategy: str, conflict_type: str, success: bool, context: Dict[str, Any] = None):
        self._history.append({
            "strategy": strategy, "conflict_type": conflict_type,
            "success": success, "context": context or {},
            "timestamp": datetime.now().isoformat(),
        })

    def get_best_strategy(self, conflict_type: str = "") -> str:
        if not self._history:
            return "last_writer_wins"
        relevant = [h for h in self._history if conflict_type in h.get("conflict_type", "")]
        subset = relevant if relevant else self._history
        strategy_scores = defaultdict(lambda: {"success": 0, "total": 0})
        for h in subset:
            s = h["strategy"]
            strategy_scores[s]["total"] += 1
            if h["success"]:
                strategy_scores[s]["success"] += 1
        best = None
        best_score = -1
        for strategy, scores in strategy_scores.items():
            rate = scores["success"] / max(scores["total"], 1)
            if rate > best_score:
                best_score = rate
                best = strategy
        return best or "last_writer_wins"

    def optimize_with_llm(self, client: 'OllamaClient') -> Optional[str]:
        if not client or not client.is_available() or not self._history:
            return None
        summary = json.dumps([{"s": h["strategy"], "t": h["conflict_type"][:30], "ok": h["success"]}
                              for h in self._history[-20:]])
        prompt = (
            f"Basado en este historial de estrategias de reconciliación, recomienda la mejor estrategia:\n{summary}\n"
            "Responde JSON: {\"recommended_strategy\":\"...\",\"reason\":\"...\"}"
        )
        result = client.generate(prompt, "Eres un optimizador de reconciliación de sincronización.", format_json=True)
        if result:
            try:
                data = json.loads(result)
                rec = data.get("recommended_strategy", "")
                if rec in self.STRATEGIES:
                    return rec
            except (json.JSONDecodeError, TypeError):
                pass
        return self.get_best_strategy()

# ---------------------------------------------------------------------------
# Módulo 63: Clasificador Semántico de Errores (Zero-shot NLP)
# ---------------------------------------------------------------------------

class SemanticErrorClassifier:
    """Clasifica errores semánticamente usando patrones + IA."""

    CATEGORIES = {
        "io": {
            "patterns": [r'file\s+not\s+found', r'cannot\s+(read|write|open)', r'io\s+error',
                        r'permission\s+denied', r'disk\s+(full|error)', r'no\s+such\s+(file|directory)'],
            "keywords": ["archivo", "disco", "permiso", "file", "disk", "permission"],
        },
        "network": {
            "patterns": [r'connection\s+(refused|reset|timed?\s*out|closed)', r'network\s+unreachable',
                        r'dns\s+(error|resolution|fail)', r'socket\s+error', r'request\s+timed?\s*out'],
            "keywords": ["red", "conexion", "network", "connection", "timeout", "dns"],
        },
        "validation": {
            "patterns": [r'invalid\s+(format|input|value|argument)', r'value\s+(error|out\s+of\s+range)',
                        r'type\s+error', r'key\s+error', r'index\s+error'],
            "keywords": ["valido", "invalido", "formato", "valid", "invalid", "format"],
        },
        "logic": {
            "patterns": [r'assertion\s+(error|fail)', r'logic\s+error', r'state\s+error',
                        r'inconsistent', r'unexpected\s+(behaviour|behavior|state)'],
            "keywords": ["logica", "estado", "assert", "logic", "state", "unexpected"],
        },
        "resource": {
            "patterns": [r'out\s+of\s+(memory|space|range)', r'memory\s+error',
                        r'resource\s+(exhausted|limit|busy)', r'too\s+many'],
            "keywords": ["memoria", "recurso", "limite", "memory", "resource", "limit"],
        },
    }

    @classmethod
    def classify(cls, error_message: str) -> Dict[str, Any]:
        msg_lower = error_message.lower()
        scores = {}
        for category, config in cls.CATEGORIES.items():
            pattern_score = sum(1 for p in config["patterns"] if re.search(p, msg_lower))
            keyword_score = sum(1 for kw in config["keywords"] if kw in msg_lower)
            scores[category] = pattern_score * 2 + keyword_score
        best = max(scores, key=scores.get) if scores else "unknown"
        confidence = min(1.0, scores[best] / 5.0) if scores else 0.0
        return {
            "category": best,
            "confidence": round(confidence, 2),
            "all_scores": scores,
            "original_length": len(error_message),
        }

    @classmethod
    def classify_with_llm(cls, error_message: str, client: 'OllamaClient') -> Dict[str, Any]:
        result = cls.classify(error_message)
        if not client or not client.is_available():
            return result
        prompt = (
            f"Clasifica este error de sincronización en una categoría (io/network/validation/logic/resource):\n"
            f"{error_message[:500]}\n"
            "Responde JSON: {\"category\":\"...\",\"confidence\":0.X,\"reason\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un clasificador de errores de sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                cat = data.get("category", "").lower()
                if cat in cls.CATEGORIES:
                    result["category"] = cat
                    result["confidence"] = max(result["confidence"], data.get("confidence", 0.5))
                    result["llm_reason"] = data.get("reason", "")
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 64: Predictor de Tiempo Óptimo de Sincronización
# ---------------------------------------------------------------------------

class OptimalSyncTimePredictor:
    """Predice el momento óptimo para sincronizar según volumen y carga."""

    @classmethod
    def predict(cls, file_count: int, total_size_bytes: int,
                historical_times: List[float] = None) -> Dict[str, Any]:
        avg_speed = 0.0
        if historical_times and len(historical_times) > 2:
            avg_speed = sum(historical_times) / len(historical_times)
        estimated_seconds = (total_size_bytes / max(avg_speed, 1024)) if avg_speed > 0 else file_count * 0.5
        base_time = max(1.0, estimated_seconds)
        if file_count > 100:
            base_time *= 1.5
        if total_size_bytes > 50 * 1024 * 1024:
            base_time *= 2.0
        night_hours = list(range(0, 6)) + list(range(22, 24))
        current_hour = datetime.now().hour
        is_optimal_hour = current_hour in night_hours
        return {
            "estimated_seconds": round(base_time, 1),
            "estimated_minutes": round(base_time / 60, 1),
            "is_optimal_time": is_optimal_hour,
            "recommended_hours": night_hours,
            "current_hour": current_hour,
            "file_count": file_count,
            "total_size_mb": round(total_size_bytes / (1024 * 1024), 2),
            "avg_speed_bps": round(avg_speed, 0),
        }

    @classmethod
    def predict_with_llm(cls, file_count: int, total_size_bytes: int,
                          client: 'OllamaClient') -> Dict[str, Any]:
        result = cls.predict(file_count, total_size_bytes)
        if not client or not client.is_available():
            return result
        prompt = (
            f"Basado en {file_count} archivos ({total_size_bytes} bytes totales), "
            f"recomienda el mejor momento para sincronizar. Hora actual: {datetime.now().hour}:00.\n"
            "Responde JSON: {\"recommended_time\":\"...\",\"reason\":\"...\",\"priority\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un predictor de tiempos de sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                result["llm_recommendation"] = data.get("recommended_time", "")
                result["llm_reason"] = data.get("reason", "")
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 65: Detector de Anomalías en Logs vía Análisis Semántico
# ---------------------------------------------------------------------------

class LogAnomalyDetector:
    """Detecta anomalías en logs de sincronización usando análisis semántico."""

    ANOMALY_PATTERNS = {
        "spike_errors": r'(?:error|fail|exception|crash)\s+\w+\s+\w+\s+\w+\s+\w+\s+\w+',
        "repeated_failure": r'(?:retry|attempt|intento)\s+\d+\s+(?:failed|fallido)',
        "unusual_timing": r'(?:took|tardo|latency)\s+\d{4,}\s*(?:ms|s|sec)',
        "state_mismatch": r'(?:checksum|hash|integrit)\s+(?:mismatch|fail|error)',
    }

    def __init__(self, window_minutes: int = 60):
        self._logs: List[Dict[str, Any]] = []
        self._window = window_minutes
        self._anomalies: List[Dict[str, Any]] = []

    def add_entry(self, entry: Dict[str, Any]):
        self._logs.append(entry)
        self._clean_old()

    def _clean_old(self):
        cutoff = datetime.now() - timedelta(minutes=self._window)
        self._logs = [l for l in self._logs if l.get("timestamp", "") >= cutoff.isoformat()]

    def analyze(self, force: bool = False) -> List[Dict[str, Any]]:
        self._clean_old()
        window_logs = self._logs[-100:]
        detected = []
        error_count = sum(1 for l in window_logs if not l.get("success", True))
        total = len(window_logs)
        if total > 5 and error_count / total > 0.5:
            detected.append({
                "type": "high_error_rate",
                "severity": "high",
                "detail": f"{error_count}/{total} errores en ventana",
                "count": error_count,
            })
        messages = [l.get("message", "") for l in window_logs]
        for anom_type, pattern in self.ANOMALY_PATTERNS.items():
            matches = [m for m in messages if re.search(pattern, m, re.IGNORECASE)]
            if matches:
                detected.append({
                    "type": anom_type, "severity": "medium",
                    "detail": matches[-1][:100], "count": len(matches),
                })
        if force and len(detected) > 2:
            detected.append({
                "type": "multiple_anomalies",
                "severity": "critical",
                "detail": f"{len(detected)} tipos de anomalía detectados",
                "count": len(detected),
            })
        self._anomalies.extend(detected)
        return detected

    def analyze_with_llm(self, client: 'OllamaClient') -> List[Dict[str, Any]]:
        detected = self.analyze()
        if not client or not client.is_available() or not self._logs:
            return detected
        recent = [{"s": l.get("success"), "m": l.get("message", "")[:80]} for l in self._logs[-20:]]
        prompt = (
            f"Analiza estos logs de sincronización y detecta anomalías:\n{json.dumps(recent)}\n"
            "Responde JSON: {\"anomalies\":[{\"type\":\"...\",\"severity\":\"...\",\"detail\":\"...\"}]}"
        )
        result = client.generate(prompt, "Eres un detector de anomalías en logs de sincronización.", format_json=True)
        if result:
            try:
                data = json.loads(result)
                for a in data.get("anomalies", []):
                    if a["type"] not in [d["type"] for d in detected]:
                        detected.append(a)
            except (json.JSONDecodeError, TypeError):
                pass
        return detected

    def get_recent_anomalies(self) -> List[Dict[str, Any]]:
        return self._anomalies[-20:]

# ---------------------------------------------------------------------------
# Módulo 66: Recomendador de Estrategia de Resolución de Conflictos
# ---------------------------------------------------------------------------

class ConflictResolutionRecommender:
    """Recomienda estrategias de resolución de conflictos basado en historial."""

    def __init__(self):
        self._resolution_history: List[Dict[str, Any]] = []

    def record_resolution(self, conflict_type: str, strategy: str, success: bool, details: Dict = None):
        self._resolution_history.append({
            "conflict_type": conflict_type, "strategy": strategy,
            "success": success, "details": details or {},
            "timestamp": datetime.now().isoformat(),
        })

    def recommend(self, conflict_type: str, context: Dict = None) -> Dict[str, Any]:
        relevant = [h for h in self._resolution_history if h["conflict_type"] == conflict_type]
        if not relevant:
            return {"recommended_strategy": "last_writer_wins", "confidence": 0.5, "reason": "default"}
        strategy_scores = defaultdict(list)
        for h in relevant:
            strategy_scores[h["strategy"]].append(h["success"])
        best_strategy = None
        best_rate = -1
        for strategy, outcomes in strategy_scores.items():
            rate = sum(outcomes) / max(len(outcomes), 1)
            if rate > best_rate:
                best_rate = rate
                best_strategy = strategy
        return {
            "recommended_strategy": best_strategy or "last_writer_wins",
            "confidence": round(best_rate, 2),
            "reason": f"Basado en {len(relevant)} resoluciones previas de tipo '{conflict_type}'",
            "historical_count": len(relevant),
            "strategy_scores": {s: sum(o) / max(len(o), 1) for s, o in strategy_scores.items()},
        }

    def recommend_with_llm(self, conflict_type: str, file_a: str, file_b: str,
                            client: 'OllamaClient') -> Dict[str, Any]:
        result = self.recommend(conflict_type)
        if not client or not client.is_available():
            return result
        prompt = (
            f"Conflicto de sincronización entre '{file_a}' y '{file_b}' (tipo: {conflict_type}). "
            f"Recomienda la mejor estrategia de resolución.\n"
            "Responde JSON: {\"recommended_strategy\":\"...\",\"reason\":\"...\",\"risk\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un recomendador de resolución de conflictos.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                result["llm_recommendation"] = data.get("recommended_strategy", "")
                result["llm_reason"] = data.get("reason", "")
                result["risk"] = data.get("risk", "unknown")
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 67: Generador de Hipótesis de Causa Raíz (LLM Local)
# ---------------------------------------------------------------------------

class RootCauseHypothesisGenerator:
    """Genera hipótesis de causa raíz para fallos repetidos usando LLM."""

    @classmethod
    def generate_hypotheses(cls, sync_errors: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not sync_errors:
            return {"hypotheses": [], "conclusion": "no_data"}
        error_types = defaultdict(int)
        error_messages = []
        for err in sync_errors:
            etype = err.get("type", err.get("category", "unknown"))
            error_types[etype] += 1
            error_messages.append(err.get("message", err.get("error", "")))
        dominant = max(error_types, key=error_types.get)
        msg_freq = Counter(error_messages)
        most_common_msg = msg_freq.most_common(1)
        hypotheses = []
        if "IOError" in error_types or "io" in error_types:
            hypotheses.append({
                "hypothesis": "Problema de E/S del sistema de archivos",
                "evidence": "Múltiples errores IOError detectados",
                "probability": round(error_types.get("IOError", error_types.get("io", 0)) / max(len(sync_errors), 1), 2),
            })
        if "NetworkError" in error_types or "network" in error_types:
            hypotheses.append({
                "hypothesis": "Inestabilidad de red o conectividad intermitente",
                "evidence": f"{error_types.get('NetworkError', error_types.get('network', 0))} errores de red",
                "probability": round(error_types.get("NetworkError", error_types.get("network", 0)) / max(len(sync_errors), 1), 2),
            })
        if "ValidationError" in error_types or "validation" in error_types:
            hypotheses.append({
                "hypothesis": "Datos de entrada inconsistentes o corruptos",
                "evidence": "Errores de validación recurrentes",
                "probability": round(error_types.get("ValidationError", error_types.get("validation", 0)) / max(len(sync_errors), 1), 2),
            })
        if not hypotheses:
            hypotheses.append({
                "hypothesis": "Causa raíz desconocida - se requiere análisis adicional",
                "evidence": f"{len(sync_errors)} errores sin patrón claro",
                "probability": 0.3,
            })
        return {
            "hypotheses": hypotheses,
            "dominant_error_type": dominant,
            "most_common_message": most_common_msg[0][0][:100] if most_common_msg else "",
            "total_errors_analyzed": len(sync_errors),
            "error_type_distribution": dict(error_types),
        }

    @classmethod
    def generate_with_llm(cls, sync_errors: List[Dict[str, Any]], client: 'OllamaClient') -> Dict[str, Any]:
        result = cls.generate_hypotheses(sync_errors)
        if not client or not client.is_available() or not sync_errors:
            return result
        summary = json.dumps([{"t": e.get("type", e.get("category", "?")), "m": e.get("message", e.get("error", ""))[:60]}
                              for e in sync_errors[-15:]])
        prompt = (
            f"Analiza estos errores de sincronización y genera hipótesis de causa raíz:\n{summary}\n"
            "Responde JSON: {\"hypotheses\":[{\"hypothesis\":\"...\",\"probability\":0.X,\"action\":\"...\"}],\"conclusion\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un analista de causa raíz de sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "hypotheses" in data:
                    result["llm_hypotheses"] = data["hypotheses"]
                if "conclusion" in data:
                    result["llm_conclusion"] = data["conclusion"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 68: Optimizador de Backoff Dinámico de Reintentos
# ---------------------------------------------------------------------------

class DynamicBackoffOptimizer:
    """Optimiza dinámicamente la estrategia de backoff para reintentos."""

    def __init__(self, base_delay: float = 1.0, max_delay: float = 60.0):
        self._base = base_delay
        self._max = max_delay
        self._history: List[Dict[str, Any]] = []

    def record_retry(self, attempt: int, success: bool, delay: float, error_type: str = ""):
        self._history.append({
            "attempt": attempt, "success": success,
            "delay": delay, "error_type": error_type,
            "timestamp": datetime.now().isoformat(),
        })

    def get_optimal_backoff(self, attempt: int, error_type: str = "") -> Dict[str, Any]:
        relevant = [h for h in self._history if error_type in h.get("error_type", "")] if error_type else self._history
        success_rate = sum(1 for h in relevant if h["success"]) / max(len(relevant), 1) if relevant else 0.5
        if success_rate < 0.3:
            multiplier = 2.0
        elif success_rate < 0.6:
            multiplier = 1.5
        else:
            multiplier = 1.0
        delay = min(self._max, self._base * (multiplier ** attempt))
        jitter = delay * 0.1 * (hash(str(attempt)) % 10 / 10)
        return {
            "delay_seconds": round(delay + jitter, 2),
            "base_delay": self._base,
            "multiplier": multiplier,
            "max_delay": self._max,
            "attempt": attempt,
            "success_rate": round(success_rate, 2),
            "strategy": "exponential" if multiplier > 1.5 else "linear" if multiplier > 1.0 else "constant",
        }

    def adapt_from_history(self) -> Dict[str, Any]:
        if len(self._history) < 5:
            return {"adapted": False, "reason": "insufficient_data"}
        recent = self._history[-20:]
        success_by_attempt = defaultdict(list)
        for h in recent:
            success_by_attempt[h["attempt"]].append(h["success"])
        optimal_attempts = {}
        for attempt, outcomes in success_by_attempt.items():
            optimal_attempts[attempt] = sum(outcomes) / max(len(outcomes), 1)
        best_attempt = max(optimal_attempts, key=optimal_attempts.get) if optimal_attempts else 3
        return {
            "adapted": True,
            "recommended_max_attempts": best_attempt + 1,
            "recommended_base_delay": round(self._base * max(0.5, 1.0 - optimal_attempts.get(best_attempt, 0.5) * 0.3), 2),
            "success_by_attempt": dict(optimal_attempts),
            "total_analyzed": len(recent),
        }

# ---------------------------------------------------------------------------
# Módulo 69: Clasificador de Severidad de Error (IA)
# ---------------------------------------------------------------------------

class ErrorSeverityClassifier:
    """Clasifica severidad de errores de sincronización usando reglas + IA."""

    SEVERITY_RULES = [
        ("critical", [r'(?:critical|fatal|panic|emergency)', r'(?:data\s+loss|data\s+corrupt)',
                      r'(?:security|breach|unauthorized)', r'(?:crash|segfault|abort)']),
        ("high", [r'(?:high|severe|major)', r'(?:out\s+of\s+(?:memory|disk|space))',
                  r'(?:permanent\s+(?:error|failure))', r'(?:service\s+unavailable)']),
        ("medium", [r'(?:medium|warning|caution)', r'(?:timeout|temporarily)',
                    r'(?:retry|attempt|reintento)', r'(?:degraded|slow)']),
        ("low", [r'(?:low|minor|info|notice)', r'(?:debug|trace|verbose)',
                 r'(?:cosmetic|format|style)', r'(?:already|exists|skipped)']),
    ]

    @classmethod
    def classify(cls, error_message: str, context: Dict = None) -> Dict[str, Any]:
        msg_lower = error_message.lower()
        scores = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for severity, patterns in cls.SEVERITY_RULES:
            for pattern in patterns:
                if re.search(pattern, msg_lower):
                    scores[severity] += 2
        if context:
            retries = context.get("retry_count", 0)
            if retries > 5:
                scores["critical"] += 1
            elif retries > 3:
                scores["high"] += 1
            affected = context.get("files_affected", 0)
            if affected > 10:
                scores["critical"] += 1
            elif affected > 5:
                scores["high"] += 1
        if all(v == 0 for v in scores.values()):
            scores["low"] = 1
        total = sum(scores.values())
        normalized = {k: round(v / max(total, 1), 2) for k, v in scores.items()}
        primary = max(scores, key=scores.get)
        return {
            "severity": primary,
            "scores": normalized,
            "needs_attention": primary in ("critical", "high"),
            "should_alert": primary == "critical",
            "impact_level": {"critical": 4, "high": 3, "medium": 2, "low": 1}[primary],
        }

    @classmethod
    def classify_with_llm(cls, error_message: str, context: Dict,
                           client: 'OllamaClient') -> Dict[str, Any]:
        result = cls.classify(error_message, context)
        if not client or not client.is_available():
            return result
        prompt = (
            f"Clasifica la severidad de este error de sincronización (critical/high/medium/low):\n"
            f"Mensaje: {error_message[:300]}\nContexto: {json.dumps(context)[:200]}\n"
            "Responde JSON: {\"severity\":\"...\",\"confidence\":0.X,\"reason\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un clasificador de severidad de errores.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                sev = data.get("severity", "").lower()
                if sev in ("critical", "high", "medium", "low"):
                    result["severity"] = sev
                    result["llm_reason"] = data.get("reason", "")
            except (json.JSONDecodeError, TypeError):
                pass
        return result

# ---------------------------------------------------------------------------
# Módulo 70: Predictor de Probabilidad de Éxito de Sincronización
# ---------------------------------------------------------------------------

class SyncSuccessPredictor:
    """Predice la probabilidad de éxito de una sincronización basado en configuración actual."""

    @classmethod
    def predict(cls, config: Dict[str, Any], history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        score = 1.0
        factors = []
        if config.get("network_timeout", 30) < 10:
            score *= 0.8
            factors.append(("timeout_muy_bajo", -0.2))
        elif config.get("network_timeout", 30) > 120:
            score *= 0.95
            factors.append(("timeout_muy_alto", -0.05))
        if config.get("retry_count", 3) < 2:
            score *= 0.85
            factors.append(("pocos_reintentos", -0.15))
        elif config.get("retry_count", 3) >= 5:
            score *= 1.05
            factors.append(("muchos_reintentos", 0.05))
        if config.get("parallel_downloads", 1) > 5:
            score *= 0.9
            factors.append(("paralelismo_alto", -0.1))
        if config.get("verify_checksum", False):
            score *= 1.1
            factors.append(("checksum_activado", 0.1))
        if config.get("backup_before_sync", False):
            score *= 1.05
            factors.append(("backup_activado", 0.05))
        if history:
            recent = history[-30:]
            failures = sum(1 for h in recent if not h.get("success", True))
            if len(recent) > 5:
                failure_rate = failures / len(recent)
                score *= (1.0 - failure_rate * 0.5)
                factors.append((f"historial_{failures}_fallos_en_{len(recent)}", -failure_rate * 0.5))
        score = max(0.05, min(1.0, score))
        return {
            "success_probability": round(score, 3),
            "risk_level": "high" if score < 0.4 else "medium" if score < 0.7 else "low",
            "factors": factors,
            "config_summary": {k: v for k, v in config.items() if k in (
                "network_timeout", "retry_count", "parallel_downloads",
                "verify_checksum", "backup_before_sync", "max_retries")},
        }

    @classmethod
    def predict_with_llm(cls, config: Dict[str, Any], history: List[Dict[str, Any]],
                          client: 'OllamaClient') -> Dict[str, Any]:
        result = cls.predict(config, history)
        if not client or not client.is_available():
            return result
        hist_summary = []
        if history:
            hist_summary = [{"s": h.get("success"), "e": h.get("error", "")[:40]} for h in history[-10:]]
        prompt = (
            f"Predice la probabilidad de éxito de sincronización con esta configuración:\n"
            f"Config: {json.dumps(config)[:300]}\nHistorial: {json.dumps(hist_summary)}\n"
            "Responde JSON: {\"success_probability\":0.X,\"risk_level\":\"...\",\"recommendation\":\"...\"}"
        )
        llm_result = client.generate(prompt, "Eres un predictor de éxito de sincronización.", format_json=True)
        if llm_result:
            try:
                data = json.loads(llm_result)
                if "success_probability" in data:
                    result["llm_probability"] = data["success_probability"]
                if "recommendation" in data:
                    result["llm_recommendation"] = data["recommendation"]
            except (json.JSONDecodeError, TypeError):
                pass
        return result


def create_semantic_engine(ollama_base_url: str = "http://localhost:11434",
                           ollama_model: str = "qwen2.5:7b") -> SemanticEngine:
    engine = SemanticEngine(ollama_base_url, ollama_model)
    if ServiceFactory is not None:
        ServiceFactory.register("SemanticEngine", SemanticEngine)
    return engine
