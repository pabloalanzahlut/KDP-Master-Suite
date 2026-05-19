"""
Módulo 46: Topic Extractor
==========================
Extrae 3-5 temas principales del contenido.
Usa Ollama para inferencia cuando está disponible, con fallback local por análisis de frecuencia.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class TopicResult:
    topics: List[str]
    topic_scores: List[float]
    primary_topic: str
    topic_count: int
    is_ai_generated: bool = False


class TopicExtractor:
    STOP_WORDS = {
        'español': {'el', 'la', 'los', 'las', 'un', 'una', 'de', 'del', 'en', 'con', 'por', 'para', 'que', 'es', 'son', 'los', 'las', 'este', 'esta', 'estos', 'estas', 'mi', 'tu', 'su', 'y', 'o', 'pero', 'si', 'no', 'como', 'más', 'muy', 'todo', 'sobre', 'sin', 'hast', 'se', 'le', 'lo', 'mas', 'ya', 'yo', 'tu', 'te', 'ti', 'me', 'mi', 'nos', 'su', 'les', 'cada', 'cuando', 'donde', 'quien', 'cual', 'pero', 'porque', 'aunque', 'mientras', 'así', 'ahora', 'aquí', 'allí', 'entonces', 'después', 'antes', 'siempre', 'nunca', 'también', 'tampoco', 'solo', 'solamente', 'tan', 'tanto', 'mucho', 'poco', 'menos', 'mayor', 'mejor', 'peor', 'nuevo', 'viejo', 'grande', 'pequeño', 'largo', 'corto', 'alto', 'bajo', 'ancho', 'estrecho', 'grueso', 'delgado', 'blanco', 'negro', 'rojo', 'azul', 'verde', 'amarillo', 'primero', 'último', 'otro', 'mismo', 'diferente', 'posible', 'imposible', 'necesario', 'importante', 'útil', 'bueno', 'malo', 'mejor', 'peor', 'fácil', 'difícil', 'rápido', 'lento', 'claro', 'oscuro', 'fuerte', 'débil'},
        'ingles': {'the', 'a', 'an', 'of', 'in', 'to', 'for', 'on', 'with', 'at', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'and', 'or', 'but', 'if', 'then', 'so', 'as', 'it', 'its', 'i', 'you', 'he', 'she', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'our', 'their', 'what', 'which', 'who', 'whom', 'when', 'where', 'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'than', 'too', 'very', 'just', 'also', 'now', 'here', 'there', 'then', 'once', 'always', 'never', 'often', 'sometimes', 'usually', 'actually', 'really', 'probably', 'perhaps', 'maybe', 'certainly', 'definitely'}
    }

    DOMAIN_WORDS = {
        'kdp': ['kdp', 'kindle', 'amazon', 'publishing', 'ebook', 'ebook', 'book', 'author', 'writer', 'royalty', ' royalties', 'publish', 'published', 'self-publishing', 'indie'],
        'marketing': ['marketing', 'ads', 'advertising', 'promotion', 'promote', 'sales', 'sell', 'convert', 'conversion', 'traffic', 'audience', 'target', 'niche'],
        'seo': ['seo', 'keyword', 'keywords', 'search', 'ranking', 'rank', 'visibility', 'algorithm', 'backend', 'metadata', 'category', 'categories'],
        'content': ['content', 'writing', 'write', 'written', 'text', 'chapter', 'story', 'plot', 'character', 'narrative', 'creative'],
        'design': ['design', 'cover', 'portada', 'template', 'format', 'formatting', 'layout', 'interior', 'image', 'graphic']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str, max_topics: int = 5) -> TopicResult:
        self._extraction_count += 1

        text_clean = re.sub(r'[^\w\s]', ' ', text.lower())
        words = text_clean.split()

        stop_words = self.STOP_WORDS['español'] | self.STOP_WORDS['ingles']
        filtered = [w for w in words if len(w) >= 3 and w not in stop_words]

        word_counts = Counter(filtered)

        domain_scores = {}
        for domain, domain_words in self.DOMAIN_WORDS.items():
            score = sum(word_counts.get(dw, 0) for dw in domain_words)
            domain_scores[domain] = score

        top_words = word_counts.most_common(20)
        topics = []
        scores = []

        for word, count in top_words[:max_topics]:
            if count >= 2:
                topics.append(word)
                score = min(count / 10, 1.0)
                scores.append(score)

        if not topics:
            for domain, score in sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)[:max_topics]:
                if score > 0:
                    topics.append(domain)
                    scores.append(min(score / 10, 1.0))

        primary = topics[0] if topics else "general"

        return TopicResult(
            topics=topics[:max_topics],
            topic_scores=scores[:max_topics],
            primary_topic=primary,
            topic_count=len(topics),
            is_ai_generated=False
        )

    def extract_with_ai(self, text: str, max_topics: int = 5) -> TopicResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text, max_topics)

        prompt = f"""Eres un extractor de temas principales. Analiza el siguiente texto e identifica 
los {max_topics} temas principales que trata.

Responde SOLO con JSON: {{"topics": ["...", "...", "..."], "primary_topic": "..."}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                topics = data.get('topics', [])
                return TopicResult(
                    topics=topics[:max_topics],
                    topic_scores=[0.8] * len(topics),
                    primary_topic=data.get('primary_topic', topics[0] if topics else "general"),
                    topic_count=len(topics),
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI topic extraction failed, using fallback: {e}")

        return self.extract(text, max_topics)

    def get_statistics(self) -> Dict:
        return {
            "total_extractions": self._extraction_count,
            "model": "TopicExtractor v1.0"
        }


def create_topic_extractor(ai_client=None) -> TopicExtractor:
    return TopicExtractor(ai_client=ai_client)


_global_extractor: Optional[TopicExtractor] = None


def get_topic_extractor() -> TopicExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_topic_extractor()
    return _global_extractor