"""
Semantic Engine - Módulos de Razonamiento Semántico con IA Local
=================================================================
Módulos 21-40 CON IA: NLP, extracción semántica, análisis de contenido
y generación de conocimiento usando Ollama local.

Integración ADD_ONLY: Hook en run_ia_video_analysis y pestaña Inteligencia,
reutilizando ai_results_txt, ollama_model, ai_predictor_service.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 1)
"""

import json
import logging
import time
import re
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
from collections import Counter, defaultdict

logger = logging.getLogger(__name__)

try:
    import requests
except ImportError:
    requests = None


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


def create_semantic_engine(ollama_base_url: str = "http://localhost:11434",
                           ollama_model: str = "qwen2.5:7b") -> SemanticEngine:
    return SemanticEngine(ollama_base_url, ollama_model)
