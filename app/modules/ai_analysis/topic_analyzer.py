"""
Módulos IA P1-3: Clasificación Temática Automática
Asigna etiqueta: Tutorial, Noticias, Opinión.
"""
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TopicClassification:
    """Clasificación de tema."""
    topic: str
    subtopic: str
    confidence: float
    tags: List[str]


class TopicClassifier:
    """Clasificador de temas de videos."""

    TOPIC_PATTERNS = {
        'tutorial': ['tutorial', 'how to', 'cómo hacer', 'guía', 'enseñar', 'aprender', 'curso', 'clase'],
        'noticia': ['news', 'noticia', 'actualización', 'update', 'anuncio', 'breaking'],
        'opinion': ['opinión', 'opinion', 'review', 'reseña', 'analisis', 'analysis', 'pensamiento'],
        'entrevista': ['interview', 'entrevista', 'conversación', 'charla', 'talk show'],
        'noticias_tech': ['lanzamiento', 'launch', 'new feature', 'nueva función', 'versión'],
        'caso_exito': ['caso de éxito', 'success story', 'historia', 'logro', 'resultado']
    }

    def __init__(self):
        self._classification_count = 0

    def classify(
        self,
        title: str,
        description: str = ""
    ) -> TopicClassification:
        """
        P1-3: Clasifica el tema del video.
        Args:
            title: Título del video
            description: Descripción del video
        Returns:
            TopicClassification
        """
        self._classification_count += 1

        content = f"{title.lower()} {description.lower()}"

        scores = {}
        for topic, keywords in self.TOPIC_PATTERNS.items():
            score = sum(1 for kw in keywords if kw in content)
            if score > 0:
                scores[topic] = score

        if not scores:
            return TopicClassification(
                topic='general',
                subtopic='',
                confidence=0.3,
                tags=[]
            )

        main_topic = max(scores, key=scores.get)
        confidence = min(scores[main_topic] * 0.2, 1.0)

        tags = [kw for kw in self.TOPIC_PATTERNS[main_topic] if kw in content][:3]

        return TopicClassification(
            topic=main_topic,
            subtopic='',
            confidence=round(confidence, 2),
            tags=tags
        )

    def batch_classify(self, videos: List[Dict]) -> List[TopicClassification]:
        """Clasifica una lista de videos."""
        return [
            self.classify(v.get('title', ''), v.get('description', ''))
            for v in videos
        ]

    def filter_by_topic(
        self,
        videos: List[Dict],
        target_topic: str
    ) -> List[Dict]:
        """Filtra videos por tema."""
        filtered = []
        for v in videos:
            classification = self.classify(v.get('title', ''), v.get('description', ''))
            if classification.topic == target_topic:
                filtered.append(v)
        return filtered


def create_topic_classifier() -> TopicClassifier:
    return TopicClassifier()


_global_classifier: Optional[TopicClassifier] = None


def get_topic_classifier() -> TopicClassifier:
    global _global_classifier
    if _global_classifier is None:
        _global_classifier = create_topic_classifier()
    return _global_classifier