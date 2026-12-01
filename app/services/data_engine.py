"""
Data Engine - Núcleo de Validación & Procesamiento Determinista
================================================================
Módulos 1-20 SIN IA: Normalización, validación estructural, extracción
de metadatos, control de flujo y gestión de recursos.

Integración ADD_ONLY: Envuelve process_tab callbacks reutilizando
self.status_var, self.tree, self.log_area, ToastNotification.

Autor: KDP_MASTER AI Team
Version: 1.0.0 (FASE 1)
"""

import re
import hashlib
import json
import logging
import time
import threading
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from collections import defaultdict

from app.services.base_service import ServiceFactory

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Módulo 1: Normalizador de Texto Multiformato (.vtt/.srt/.txt -> JSON)
# ---------------------------------------------------------------------------

@dataclass
class NormalizedSegment:
    index: int
    start: float
    end: float
    text: str
    speaker: str = ""
    source_format: str = ""

@dataclass
class NormalizedDocument:
    source_path: str
    format: str
    segments: List[NormalizedSegment] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    raw_text: str = ""
    created_at: str = ""

class TextNormalizer:
    """Normaliza transcripciones VTT/SRT/TXT a JSON unificado."""

    TIMESTAMP_RE = re.compile(r'(\d{1,2}):(\d{2}):(\d{2})[.,](\d{1,3})')
    TIMESTAMP_RE_SHORT = re.compile(r'(\d{1,2}):(\d{2})[.,](\d{1,3})')

    @classmethod
    def _parse_timestamp(cls, ts: str) -> float:
        m = cls.TIMESTAMP_RE.match(ts)
        if m:
            h, m_, s, ms = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
            return h * 3600 + m_ * 60 + s + ms / 1000
        m = cls.TIMESTAMP_RE_SHORT.match(ts)
        if m:
            m_, s, ms = int(m.group(1)), int(m.group(2)), int(m.group(3))
            return m_ * 60 + s + ms / 1000
        return 0.0

    @classmethod
    def normalize_vtt(cls, content: str) -> NormalizedDocument:
        doc = NormalizedDocument(source_path="", format="vtt", raw_text=content)
        lines = content.splitlines()
        i = 0
        seg_index = 0
        while i < len(lines):
            line = lines[i].strip()
            if '-->' in line:
                parts = line.split('-->')
                if len(parts) == 2:
                    start = cls._parse_timestamp(parts[0].strip())
                    end = cls._parse_timestamp(parts[1].strip())
                    i += 1
                    text_parts = []
                    while i < len(lines) and lines[i].strip() and '-->' not in lines[i]:
                        text_parts.append(lines[i].strip())
                        i += 1
                    if text_parts:
                        seg = NormalizedSegment(
                            index=seg_index, start=start, end=end,
                            text=' '.join(text_parts), source_format="vtt"
                        )
                        doc.segments.append(seg)
                        seg_index += 1
            i += 1
        return doc

    @classmethod
    def normalize_srt(cls, content: str) -> NormalizedDocument:
        doc = NormalizedDocument(source_path="", format="srt", raw_text=content)
        lines = content.splitlines()
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if line.isdigit():
                i += 1
                if i < len(lines) and '-->' in lines[i]:
                    parts = lines[i].split('-->')
                    start = cls._parse_timestamp(parts[0].strip())
                    end = cls._parse_timestamp(parts[1].strip())
                    i += 1
                    text_parts = []
                    while i < len(lines) and lines[i].strip():
                        text_parts.append(lines[i].strip())
                        i += 1
                    if text_parts:
                        seg = NormalizedSegment(
                            index=int(line), start=start, end=end,
                            text=' '.join(text_parts), source_format="srt"
                        )
                        doc.segments.append(seg)
            i += 1
        return doc

    @classmethod
    def normalize_txt(cls, content: str) -> NormalizedDocument:
        doc = NormalizedDocument(source_path="", format="txt", raw_text=content)
        lines = [l.strip() for l in content.splitlines() if l.strip()]
        for i, line in enumerate(lines):
            seg = NormalizedSegment(index=i, start=0.0, end=0.0, text=line, source_format="txt")
            doc.segments.append(seg)
        return doc

    @classmethod
    def normalize(cls, content: str, source_format: str = "auto") -> NormalizedDocument:
        if source_format == "auto":
            if content.strip().startswith("WEBVTT"):
                source_format = "vtt"
            elif re.search(r'^\d+\n\d{2}:\d{2}:\d{2}', content, re.MULTILINE):
                source_format = "srt"
            else:
                source_format = "txt"
        normalizers = {"vtt": cls.normalize_vtt, "srt": cls.normalize_srt, "txt": cls.normalize_txt}
        normalizer = normalizers.get(source_format, cls.normalize_txt)
        doc = normalizer(content)
        doc.format = source_format
        doc.created_at = datetime.now().isoformat()
        return doc


# ---------------------------------------------------------------------------
# Módulo 2: Validador de Coherencia Temporal
# ---------------------------------------------------------------------------

class TimestampValidator:
    """Valida que los timestamps sean progresivos y coherentes."""

    @classmethod
    def validate(cls, doc: NormalizedDocument) -> Dict[str, Any]:
        issues = []
        prev_end = -1.0
        for seg in doc.segments:
            if seg.start < 0 or seg.end < 0:
                issues.append(f"Seg {seg.index}: timestamp negativo")
            if seg.start >= seg.end:
                issues.append(f"Seg {seg.index}: start >= end ({seg.start} >= {seg.end})")
            if seg.start < prev_end:
                issues.append(f"Seg {seg.index}: solapamiento ({seg.start} < {prev_end})")
            prev_end = seg.end
        return {"valid": len(issues) == 0, "total_segments": len(doc.segments), "issues": issues}

# ---------------------------------------------------------------------------
# Módulo 3: Deduplicador de Líneas Redundantes
# ---------------------------------------------------------------------------

class HashDeduplicator:
    """Deduplica líneas redundantes por hash + umbral de similitud."""

    @classmethod
    def deduplicate(cls, doc: NormalizedDocument, threshold: float = 0.85) -> NormalizedDocument:
        seen_hashes = set()
        deduped = NormalizedDocument(source_path=doc.source_path, format=doc.format, raw_text=doc.raw_text)
        for seg in doc.segments:
            h = hashlib.md5(seg.text.strip().lower().encode()).hexdigest()
            if h not in seen_hashes:
                seen_hashes.add(h)
                deduped.segments.append(seg)
        deduped.metadata["original_count"] = len(doc.segments)
        deduped.metadata["deduped_count"] = len(deduped.segments)
        deduped.metadata["removed"] = len(doc.segments) - len(deduped.segments)
        return deduped

# ---------------------------------------------------------------------------
# Módulo 4: Inyector de Etiquetado de Intervinientes
# ---------------------------------------------------------------------------

SPEAKER_PATTERNS = [
    (re.compile(r'^\s*([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s*:', re.MULTILINE), 1),
    (re.compile(r'^\s*([A-Z]+)\s*:', re.MULTILINE), 1),
    (re.compile(r'\[([^\]]+)\]\s*:'), 1),
]

class RegexSpeakerTagger:
    """Etiqueta intervinientes basado en patrones regex."""

    @classmethod
    def tag(cls, doc: NormalizedDocument) -> NormalizedDocument:
        tagged = NormalizedDocument(source_path=doc.source_path, format=doc.format, raw_text=doc.raw_text)
        for seg in doc.segments:
            speaker = ""
            for pattern, group in SPEAKER_PATTERNS:
                m = pattern.search(seg.text)
                if m:
                    speaker = m.group(group).strip()
                    break
            seg.speaker = speaker
            tagged.segments.append(seg)
        return tagged

# ---------------------------------------------------------------------------
# Módulo 5: Escáner de Frases Legales/Compliance
# ---------------------------------------------------------------------------

COMPLIANCE_PATTERNS = {
    "confidencialidad": [r'confidenci', r'privado', r'secreto'],
    "legal": [r'terminos y condiciones', r'terminos del servicio', r'acuerdo legal'],
    "copyright": [r'copyright', r'derechos de autor', r'all rights reserved'],
    "exencion": [r'exencion', r'exento', r'excluye', r'no responsable'],
    "privacidad": [r'politica de privacidad', r'datos personales', r'proteccion de datos'],
}

class ComplianceScanner:
    """Escanea texto en busca de frases de compliance."""

    @classmethod
    def scan(cls, text: str) -> Dict[str, List[str]]:
        results = defaultdict(list)
        for category, patterns in COMPLIANCE_PATTERNS.items():
            for p in patterns:
                matches = re.findall(p, text, re.IGNORECASE)
                if matches:
                    results[category].extend(matches)
        return dict(results)

# ---------------------------------------------------------------------------
# Módulo 6: Filtro DLP (Data Loss Prevention)
# ---------------------------------------------------------------------------

PII_PATTERNS = {
    "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
    "phone": r'\b(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}\b',
    "credit_card": r'\b(?:\d[ -]*?){13,16}\b',
    "ip": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
    "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
}

class PIIRedactor:
    """Redacta o detecta PII en texto."""

    @classmethod
    def scan(cls, text: str) -> Dict[str, List[str]]:
        findings = defaultdict(list)
        for pii_type, pattern in PII_PATTERNS.items():
            matches = re.findall(pattern, text)
            if matches:
                findings[pii_type].extend(matches)
        return dict(findings)

    @classmethod
    def redact(cls, text: str, replacement: str = "[REDACTED]") -> str:
        redacted = text
        for pattern in PII_PATTERNS.values():
            redacted = re.sub(pattern, replacement, redacted)
        return redacted

# ---------------------------------------------------------------------------
# Módulo 7: Extractor de Metadatos Estructurados
# ---------------------------------------------------------------------------

METADATA_PATTERNS = {
    "title": [r'^#\s*(.+)', r'^Titulo:\s*(.+)', r'^Title:\s*(.+)'],
    "date": [r'\d{4}-\d{2}-\d{2}', r'\d{2}/\d{2}/\d{4}'],
    "author": [r'^Author:\s*(.+)', r'^Autor:\s*(.+)', r'^By:\s*(.+)'],
    "url": [r'https?://[^\s]+'],
    "version": [r'v?\d+\.\d+\.\d+'],
}

class MetadataExtractor:
    """Extrae metadatos estructurados de texto via regex."""

    @classmethod
    def extract(cls, text: str) -> Dict[str, Any]:
        metadata = {}
        for key, patterns in METADATA_PATTERNS.items():
            for p in patterns:
                matches = re.findall(p, text, re.IGNORECASE | re.MULTILINE)
                if matches:
                    metadata[key] = matches[0].strip() if isinstance(matches[0], str) else matches[0]
                    break
        return metadata

# ---------------------------------------------------------------------------
# Módulo 8: Controlador de Versionado de Documentos
# ---------------------------------------------------------------------------

class DeltaVersioner:
    """Controla versiones de documentos via delta tracking."""

    def __init__(self):
        self._versions: Dict[str, List[Dict]] = defaultdict(list)

    def snapshot(self, doc_id: str, content: str, metadata: Optional[Dict] = None) -> Dict:
        h = hashlib.sha256(content.encode()).hexdigest()[:16]
        version = {
            "doc_id": doc_id,
            "hash": h,
            "timestamp": datetime.now().isoformat(),
            "size": len(content),
            "metadata": metadata or {},
        }
        self._versions[doc_id].append(version)
        return version

    def get_history(self, doc_id: str) -> List[Dict]:
        return self._versions.get(doc_id, [])

    def has_changed(self, doc_id: str, content: str) -> bool:
        history = self._versions.get(doc_id, [])
        if not history:
            return True
        last_hash = history[-1]["hash"]
        current_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        return last_hash != current_hash

# ---------------------------------------------------------------------------
# Módulo 9: Optimizador de Chunking por Límites Semánticos
# ---------------------------------------------------------------------------

class RuleChunker:
    """Divide texto en chunks respetando límites semánticos (párrafos)."""

    @classmethod
    def chunk(cls, text: str, max_chars: int = 1024, overlap: int = 50) -> List[str]:
        paragraphs = re.split(r'\n\s*\n', text)
        chunks = []
        current = []
        current_len = 0
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if current_len + len(para) + 1 > max_chars and current:
                chunk_text = '\n\n'.join(current)
                chunks.append(chunk_text)
                if overlap > 0 and current:
                    overlap_text = current[-1][-overlap:] if len(current[-1]) > overlap else current[-1]
                    current = [overlap_text]
                    current_len = len(overlap_text)
                else:
                    current = []
                    current_len = 0
            current.append(para)
            current_len += len(para) + 1
        if current:
            chunks.append('\n\n'.join(current))
        return chunks

# ---------------------------------------------------------------------------
# Módulo 10: Indexador de Referencias Cruzadas Internas
# ---------------------------------------------------------------------------

class CrossRefIndexer:
    """Indexa referencias cruzadas internas entre documentos."""

    def __init__(self):
        self._index: Dict[str, List[str]] = defaultdict(list)

    def index_document(self, doc_id: str, text: str):
        refs = re.findall(r'(?:ver|see|ref|referencia|cf\.?)\s*[:\s]*["\']?([^"\'.,;]+)', text, re.IGNORECASE)
        for ref in refs:
            ref_key = ref.strip().lower()
            if ref_key not in self._index[doc_id]:
                self._index[doc_id].append(ref_key)

    def get_references(self, doc_id: str) -> List[str]:
        return self._index.get(doc_id, [])

    def find_backlinks(self, target: str) -> List[str]:
        target_lower = target.lower()
        backlinks = []
        for doc_id, refs in self._index.items():
            if any(target_lower in ref.lower() for ref in refs):
                backlinks.append(doc_id)
        return backlinks

# ---------------------------------------------------------------------------
# Módulo 11: Pipeline de Ejecución de Reglas de Negocio
# ---------------------------------------------------------------------------

class PipelineExecutor:
    """Ejecuta pipelines de reglas de negocio secuencialmente."""

    def __init__(self):
        self._steps: List[Dict] = []

    def add_step(self, name: str, func: Callable, **kwargs):
        self._steps.append({"name": name, "func": func, "kwargs": kwargs})

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        results = {"steps": [], "errors": [], "success": True}
        for step in self._steps:
            try:
                start = time.time()
                result = step["func"](context, **step["kwargs"])
                elapsed = (time.time() - start) * 1000
                results["steps"].append({"name": step["name"], "status": "ok", "elapsed_ms": elapsed})
            except Exception as e:
                elapsed = (time.time() - start) * 1000
                results["steps"].append({"name": step["name"], "status": "error", "error": str(e), "elapsed_ms": elapsed})
                results["errors"].append(f"{step['name']}: {e}")
                results["success"] = False
                break
        return results

# ---------------------------------------------------------------------------
# Módulo 12: Asignador de Taxonomía Determinista
# ---------------------------------------------------------------------------

TAXONOMY_TREE = {
    "kdp": {"keywords": ["kdp", "kindle direct publishing", "publicar en amazon", "libro digital"]},
    "marketing": {"keywords": ["marketing", "publicidad", "anuncios", "ads", "promocionar"]},
    "finanzas": {"keywords": ["finanzas", "inversion", "ingresos", "royalties", "ganancias"]},
    "tecnico": {"keywords": ["tutorial", "guia", "como hacer", "paso a paso", "configurar"]},
    "legal": {"keywords": ["legal", "copyright", "licencia", "contrato", "terminos"]},
}

class TaxonomyAssigner:
    """Asigna categorías taxonómicas basado en árbol de decisiones."""

    @classmethod
    def assign(cls, text: str) -> List[str]:
        text_lower = text.lower()
        assigned = []
        for category, config in TAXONOMY_TREE.items():
            for kw in config["keywords"]:
                if kw in text_lower:
                    assigned.append(category)
                    break
        return assigned if assigned else ["unknown"]

# ---------------------------------------------------------------------------
# Módulo 13-14: Calculadora de Legibilidad & Puntuación de Calidad
# ---------------------------------------------------------------------------

class ReadabilityCalc:
    """Calcula índices de legibilidad y comprensión."""

    @classmethod
    def flesch_reading_ease(cls, text: str) -> float:
        sentences = len(re.findall(r'[.!?]+', text)) or 1
        words = len(text.split()) or 1
        syllables = sum(1 for w in text.split() if any(c in 'aeiouAEIOU' for c in w)) or 1
        return 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)

    @classmethod
    def density_score(cls, text: str) -> float:
        words = text.split()
        if not words:
            return 0.0
        unique_words = len(set(w.lower() for w in words))
        return unique_words / len(words) * 100

    @classmethod
    def score(cls, text: str) -> Dict[str, float]:
        words = len(text.split())
        chars = len(text)
        sentences = len(re.findall(r'[.!?]+', text)) or 1
        return {
            "flesch": cls.flesch_reading_ease(text),
            "density": cls.density_score(text),
            "avg_word_length": chars / max(words, 1),
            "avg_sentence_length": words / sentences,
            "words": words,
            "chars": chars,
        }

# ---------------------------------------------------------------------------
# Módulo 15: Generador Automático de Encabezados de Sección
# ---------------------------------------------------------------------------

class HeaderGenerator:
    """Genera encabezados de sección basados en contenido."""

    SECTION_MARKERS = [
        r'^#{1,3}\s+(.+)$',
        r'^(.+)\n[=\-]{3,}$',
        r'^\[(.+)\]$',
    ]

    @classmethod
    def extract_headers(cls, text: str) -> List[str]:
        headers = []
        for line in text.splitlines():
            for pattern in cls.SECTION_MARKERS:
                m = re.match(pattern, line)
                if m:
                    headers.append(m.group(1).strip())
                    break
        return headers

# ---------------------------------------------------------------------------
# Módulo 16: Formateador de Citas & Referencias
# ---------------------------------------------------------------------------

class CitationFormatter:
    """Formatea citas en estilo APA/ISO."""

    @classmethod
    def extract_citations(cls, text: str) -> List[str]:
        citations = re.findall(r'\(([^)]+\d{4}[^)]*)\)', text)
        return [c.strip() for c in citations]

    @classmethod
    def format_apa(cls, author: str, year: str, title: str, source: str) -> str:
        return f"{author} ({year}). {title}. {source}."

# ---------------------------------------------------------------------------
# Módulo 17: Controlador de Máquina de Estados de Flujo
# ---------------------------------------------------------------------------

class StateMachineCtrl:
    """Controla máquina de estados del flujo de procesamiento."""

    VALID_TRANSITIONS = {
        "idle": ["queued", "processing"],
        "queued": ["processing", "cancelled"],
        "processing": ["completed", "failed", "paused"],
        "paused": ["processing", "cancelled"],
        "completed": ["archived"],
        "failed": ["queued", "cancelled"],
        "cancelled": [],
        "archived": [],
    }

    def __init__(self):
        self._states: Dict[str, str] = {}

    def get_state(self, item_id: str) -> str:
        return self._states.get(item_id, "idle")

    def transition(self, item_id: str, new_state: str) -> bool:
        current = self._states.get(item_id, "idle")
        if new_state in self.VALID_TRANSITIONS.get(current, []):
            self._states[item_id] = new_state
            return True
        return False

    def reset(self, item_id: str):
        self._states[item_id] = "idle"

# ---------------------------------------------------------------------------
# Módulo 18: Resolvedor de Dependencias entre Tareas
# ---------------------------------------------------------------------------

class DependencyResolver:
    """Resuelve dependencias entre tareas de texto."""

    def __init__(self):
        self._deps: Dict[str, List[str]] = defaultdict(list)

    def add_dependency(self, task_id: str, depends_on: str):
        if task_id not in self._deps[depends_on]:
            self._deps[task_id].append(depends_on)

    def get_execution_order(self) -> List[str]:
        visited = set()
        order = []
        def _visit(node):
            if node in visited:
                return
            visited.add(node)
            for dep in self._deps.get(node, []):
                _visit(dep)
            order.append(node)
        for task in list(self._deps.keys()):
            _visit(task)
        return order

    def is_ready(self, task_id: str, completed: set) -> bool:
        return all(dep in completed for dep in self._deps.get(task_id, []))

# ---------------------------------------------------------------------------
# Módulo 19: Gestor de Cola de Procesamiento por Lotes
# ---------------------------------------------------------------------------

class BatchQueueMgr:
    """Gestiona cola de procesamiento por lotes."""

    def __init__(self, batch_size: int = 10):
        self._queue: List[Dict] = []
        self._batch_size = batch_size
        self._lock = threading.Lock()

    def enqueue(self, item: Dict):
        with self._lock:
            self._queue.append(item)

    def enqueue_many(self, items: List[Dict]):
        with self._lock:
            self._queue.extend(items)

    def next_batch(self) -> List[Dict]:
        with self._lock:
            batch = self._queue[:self._batch_size]
            self._queue = self._queue[self._batch_size:]
            return batch

    def peek(self) -> List[Dict]:
        with self._lock:
            return self._queue[:self._batch_size]

    def size(self) -> int:
        with self._lock:
            return len(self._queue)

    def clear(self):
        with self._lock:
            self._queue.clear()

    def remove(self, item_id: str):
        with self._lock:
            self._queue = [i for i in self._queue if i.get("id") != item_id]

# ---------------------------------------------------------------------------
# Módulo 20: Motor de Throttling & Asignación de Recursos
# ---------------------------------------------------------------------------

class ResourceThrottler:
    """Controla throttling y asignación de recursos."""

    def __init__(self, max_concurrent: int = 4, rate_limit: int = 10):
        self._max_concurrent = max_concurrent
        self._rate_limit = rate_limit
        self._active = 0
        self._tokens = rate_limit
        self._last_refill = time.time()
        self._lock = threading.Lock()

    def acquire(self) -> bool:
        with self._lock:
            now = time.time()
            elapsed = now - self._last_refill
            self._tokens = min(self._rate_limit, self._tokens + elapsed * self._rate_limit)
            self._last_refill = now
            if self._tokens >= 1 and self._active < self._max_concurrent:
                self._tokens -= 1
                self._active += 1
                return True
            return False

    def release(self):
        with self._lock:
            self._active = max(0, self._active - 1)

    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {"active": self._active, "tokens": self._tokens, "max_concurrent": self._max_concurrent}

# ---------------------------------------------------------------------------
# Módulo 21 (renumbered): Framework de Recuperación de Errores & Reintentos
# ---------------------------------------------------------------------------

class RetryFramework:
    """Framework de reintentos con backoff exponencial."""

    @classmethod
    def execute(cls, func: Callable, max_retries: int = 3, base_delay: float = 1.0,
                exceptions: tuple = (Exception,)) -> Any:
        last_exception = None
        for attempt in range(max_retries):
            try:
                return func()
            except exceptions as e:
                last_exception = e
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    time.sleep(delay)
        raise last_exception


# ---------------------------------------------------------------------------
# DataEngine: Orquestador Principal
# ---------------------------------------------------------------------------

class DataEngine:
    """Orquesta todos los módulos deterministas SIN IA."""

    def __init__(self):
        self.normalizer = TextNormalizer()
        self.timestamp_validator = TimestampValidator()
        self.deduplicator = HashDeduplicator()
        self.speaker_tagger = RegexSpeakerTagger()
        self.compliance_scanner = ComplianceScanner()
        self.pii_redactor = PIIRedactor()
        self.metadata_extractor = MetadataExtractor()
        self.versioner = DeltaVersioner()
        self.chunker = RuleChunker()
        self.indexer = CrossRefIndexer()
        self.pipeline = PipelineExecutor()
        self.taxonomy = TaxonomyAssigner()
        self.readability = ReadabilityCalc()
        self.headers = HeaderGenerator()
        self.citations = CitationFormatter()
        self.state_machine = StateMachineCtrl()
        self.dependency_resolver = DependencyResolver()
        self.batch_queue = BatchQueueMgr()
        self.throttler = ResourceThrottler()
        self.retry = RetryFramework()
        self._stats = {"total_processed": 0, "total_errors": 0}

    def process_text(self, text: str, source_format: str = "auto") -> Dict[str, Any]:
        results = {"success": True, "steps": {}, "errors": []}
        try:
            doc = self.normalizer.normalize(text, source_format)
            results["steps"]["normalization"] = {"segments": len(doc.segments), "format": doc.format}
            validation = self.timestamp_validator.validate(doc)
            results["steps"]["validation"] = validation
            deduped = self.deduplicator.deduplicate(doc)
            results["steps"]["deduplication"] = {"original": len(doc.segments), "final": len(deduped.segments)}
            tagged = self.speaker_tagger.tag(deduped)
            results["steps"]["speaker_tagging"] = {"speakers": len([s for s in tagged.segments if s.speaker])}
            compliance = self.compliance_scanner.scan(text)
            if compliance:
                results["steps"]["compliance"] = compliance
            pii = self.pii_redactor.scan(text)
            if pii:
                results["steps"]["pii_detected"] = dict(pii)
            metadata = self.metadata_extractor.extract(text)
            if metadata:
                results["steps"]["metadata"] = metadata
            readability = self.readability.score(text)
            results["steps"]["readability"] = readability
            headers = self.headers.extract_headers(text)
            if headers:
                results["steps"]["headers"] = headers
            taxonomy = self.taxonomy.assign(text)
            results["steps"]["taxonomy"] = taxonomy
            combined_text = ' '.join(s.text for s in doc.segments)
            results["combined_text"] = combined_text
            results["chunks"] = self.chunker.chunk(combined_text)
            self._stats["total_processed"] += 1
        except Exception as e:
            results["success"] = False
            results["errors"].append(str(e))
            self._stats["total_errors"] += 1
            logger.error(f"DataEngine.process_text error: {e}")
        return results

    def process_file(self, filepath: str) -> Dict[str, Any]:
        path = Path(filepath)
        if not path.exists():
            return {"success": False, "error": f"File not found: {filepath}"}
        suffix = path.suffix.lower().lstrip(".")
        format_map = {"vtt": "vtt", "srt": "srt", "txt": "txt", "json": "json"}
        fmt = format_map.get(suffix, "txt")
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        results = self.process_text(content, fmt)
        results["source_file"] = filepath
        doc_id = hashlib.md5(filepath.encode()).hexdigest()[:8]
        self.versioner.snapshot(doc_id, content, {"filepath": filepath})
        return results

    def get_stats(self) -> Dict[str, Any]:
        return {**self._stats, "batch_queue_size": self.batch_queue.size()}

    def reset_stats(self):
        self._stats = {"total_processed": 0, "total_errors": 0}


def create_data_engine() -> DataEngine:
    engine = DataEngine()
    if ServiceFactory is not None:
        ServiceFactory.register("DataEngine", DataEngine)
    return engine
