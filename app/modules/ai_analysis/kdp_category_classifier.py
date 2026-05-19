"""
Módulo 45: KDP Category Classifier
===================================
Clasifica automáticamente contenido en una de las 18 categorías maestras KDP.
Usa Ollama para inferencia cuando está disponible, con fallback local por regex.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class KDPCategoryResult:
    category: str
    subcategories: List[str]
    confidence: float
    keywords_matched: List[str]
    is_ai_generated: bool = False


class KDPCategoryClassifier:
    CATEGORIES = {
        'amazon_ads': {
            'keywords': ['amazon ads', 'publicidad amazon', 'Sponsored Products', 'PPC amazon', 'amazon advertising', 'ads manager'],
            'subcategories': ['Sponsored Products', 'Display Ads', 'Brand Registry', 'A+ Content']
        },
        'keyword_research': {
            'keywords': ['keyword', 'keywords', 'busqueda palabras', 'search terms', 'backend keywords', 'seven strip'],
            'subcategories': ['Keyword Research', 'Keyword Tools', 'Search Volume', 'Competition Analysis']
        },
        'book_marketing': {
            'keywords': ['marketing', 'promocion', 'book marketing', 'promote book', 'sell book', 'book launch'],
            'subcategories': ['Book Launch', 'Pre-orders', 'Newsletter Marketing', 'Social Media']
        },
        'ebook_creation': {
            'keywords': ['ebook', 'e-book', 'create ebook', 'design ebook', 'format ebook', 'kindle create'],
            'subcategories': ['Formatting', 'Cover Design', 'Interior Design', 'Publishing']
        },
        'book_cover_design': {
            'keywords': ['cover', 'portada', 'book cover', 'cover design', '3D mockup', 'book design'],
            'subcategories': ['3D Covers', '2D Covers', 'Templates', 'DIY Design']
        },
        'pricing_strategy': {
            'keywords': ['pricing', 'precio', 'price', 'royalty', 'royalties', 'pricing strategy', 'set price'],
            'subcategories': ['Royalty Options', 'Promotional Pricing', 'Market Pricing', 'Free Promos']
        },
        'kdp_select': {
            'keywords': ['kdp select', 'kindle unlimited', 'KU', 'select program', 'exclusive'],
            'subcategories': ['Kindle Unlimited', 'Countdown Deals', 'Free Days', 'Exclusivity']
        },
        'amazon_seo': {
            'keywords': ['amazon seo', 'search terms', 'book visibility', 'browse categories', 'amazon algorithm'],
            'subcategories': ['Backend Keywords', 'Category Selection', 'BISAC Codes', 'Algorithm Optimization']
        },
        'reviews_management': {
            'keywords': ['review', 'reviews', 'calificaciones', 'star rating', 'review strategy', 'solicitar reviews'],
            'subcategories': ['Review Generation', 'Review Management', 'ARC Reviews', 'Review Clubs']
        },
        'paperback_creation': {
            'keywords': ['paperback', 'tapa blanda', 'print on demand', 'pod', 'interior print', 'paperback create'],
            'subcategories': ['Interior Formatting', 'Trim Sizes', 'Paper Quality', 'ISBN']
        },
        'writing_tips': {
            'keywords': ['writing', 'escribir', 'escritura', 'write book', 'writing tips', 'improve writing'],
            'subcategories': ['Writing Craft', 'Character Development', 'Plot Structure', 'Dialogue']
        },
        'niche_research': {
            'keywords': ['niche', 'nichos', 'market research', 'audience', 'niche research', 'buscar nicho'],
            'subcategories': ['Market Analysis', 'Competition Analysis', 'Audience Research', 'Trend Analysis']
        },
        'indie_publishing': {
            'keywords': ['indie', 'independent', 'self publish', 'autoedicion', 'auto-publicar'],
            'subcategories': ['Self-Publishing', 'Author Platform', 'Branding', 'Distribution']
        },
        'book_series': {
            'keywords': ['series', 'saga', 'libro serie', 'book series', 'trilogia', 'multi-book'],
            'subcategories': ['Series Planning', 'Series Branding', 'Series Marketing', 'Series Launch']
        },
        'children_books': {
            'keywords': ['children', 'kids', 'infantil', 'juvenil', 'picture book', 'children book'],
            'subcategories': ['Picture Books', 'Chapter Books', 'Illustrations', 'Age Groups']
        },
        'non_fiction': {
            'keywords': ['non-fiction', 'no ficcion', 'nonfiction', 'guide', 'how-to', 'self-help'],
            'subcategories': ['Self-Help', 'Business', 'Health', 'Education']
        },
        'fiction_writing': {
            'keywords': ['fiction', 'ficcion', 'novel', 'novela', 'storytelling', 'creative writing'],
            'subcategories': ['Novel Writing', 'Short Stories', 'Genre Fiction', 'Publishing']
        },
        'legal_copyright': {
            'keywords': ['legal', 'copyright', 'derechos', 'trademark', 'business register', 'legal requirements'],
            'subcategories': ['Copyright', 'Trademarks', 'Business Setup', 'Taxes']
        }
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str, title: str = "") -> KDPCategoryResult:
        self._classification_count += 1
        text_lower = (title + " " + text).lower()
        matched_keywords = []
        category_scores = {}

        for category, info in self.CATEGORIES.items():
            score = 0
            matched = []
            for keyword in info['keywords']:
                if keyword in text_lower:
                    score += 1
                    matched.append(keyword)
            if score > 0:
                category_scores[category] = score
                matched_keywords.extend(matched)

        if category_scores:
            best_category = max(category_scores, key=category_scores.get)
            max_score = category_scores[best_category]
            confidence = min(max_score / 3, 1.0)
            subcategories = self.CATEGORIES[best_category]['subcategories'][:2]

            return KDPCategoryResult(
                category=best_category,
                subcategories=subcategories,
                confidence=confidence,
                keywords_matched=matched_keywords[:5],
                is_ai_generated=False
            )

        return KDPCategoryResult(
            category='uncategorized',
            subcategories=[],
            confidence=0.1,
            keywords_matched=[],
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str, title: str = "") -> KDPCategoryResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text, title)

        prompt = f"""Eres un clasificador de contenido KDP. Analiza el siguiente texto y determina 
cuál de estas 18 categorías aplica: amazon_ads, keyword_research, book_marketing, ebook_creation, 
book_cover_design, pricing_strategy, kdp_select, amazon_seo, reviews_management, paperback_creation, 
writing_tips, niche_research, indie_publishing, book_series, children_books, non_fiction, fiction_writing, legal_copyright.

Responde SOLO con JSON: {{"category": "...", "confidence": 0.0-1.0, "subcategories": ["...", "..."]}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return KDPCategoryResult(
                    category=data.get('category', 'uncategorized'),
                    subcategories=data.get('subcategories', [])[:2],
                    confidence=data.get('confidence', 0.5),
                    keywords_matched=[],
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI classification failed, using fallback: {e}")

        return self.classify(text, title)

    def get_statistics(self) -> Dict:
        return {
            "total_classifications": self._classification_count,
            "categories_count": len(self.CATEGORIES),
            "model": "KDPCategoryClassifier v1.0"
        }


def create_kdp_category_classifier(ai_client=None) -> KDPCategoryClassifier:
    return KDPCategoryClassifier(ai_client=ai_client)


_global_classifier: Optional[KDPCategoryClassifier] = None


def get_kdp_category_classifier() -> KDPCategoryClassifier:
    global _global_classifier
    if _global_classifier is None:
        _global_classifier = create_kdp_category_classifier()
    return _global_classifier