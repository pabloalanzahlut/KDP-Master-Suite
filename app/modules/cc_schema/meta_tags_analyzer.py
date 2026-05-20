"""
Meta Tags Analyzer Module
=========================
Analiza meta tags de páginas para extracción de metadatos SEO y Open Graph.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class MetaTagType(Enum):
    """Tipos de meta tags soportados."""
    TITLE = "title"
    DESCRIPTION = "description"
    KEYWORDS = "keywords"
    OG_TITLE = "og:title"
    OG_DESCRIPTION = "og:description"
    OG_IMAGE = "og:image"
    OG_URL = "og:url"
    OG_TYPE = "og:type"
    OG_SITE_NAME = "og:site_name"
    TWITTER_CARD = "twitter:card"
    TWITTER_TITLE = "twitter:title"
    TWITTER_DESCRIPTION = "twitter:description"
    TWITTER_IMAGE = "twitter:image"
    ROBOTS = "robots"
    CANONICAL = "canonical"
    SCHEMA_ORG = "schema.org"
    CUSTOM = "custom"


class ContentQuality(Enum):
    """Calidad del contenido basada en meta tags."""
    EXCELLENT = "excellent"
    GOOD = "good"
    AVERAGE = "average"
    POOR = "poor"
    UNKNOWN = "unknown"


@dataclass
class MetaTag:
    """Representa un meta tag individual."""
    name: str
    content: Optional[str]
    tag_type: MetaTagType
    attributes: Dict[str, str] = field(default_factory=dict)
    order: int = 0


@dataclass
class MetaAnalysisResult:
    """Resultado del análisis de meta tags."""
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    og_tags: Dict[str, str] = field(default_factory=dict)
    twitter_tags: Dict[str, str] = field(default_factory=dict)
    canonical_url: Optional[str] = None
    robots_directive: Optional[str] = None
    schema_data: List[Dict] = field(default_factory=list)
    all_tags: List[MetaTag] = field(default_factory=list)
    content_quality: ContentQuality = ContentQuality.UNKNOWN
    quality_score: float = 0.0
    recommendations: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    analyzed_at: Optional[str] = None


class MetaTagsAnalyzer:
    """
    Analizador de meta tags para validación de URLs.
    
    Extrae y valida:
    - Meta tags básicos (title, description, keywords)
    - Open Graph tags para redes sociales
    - Twitter Card tags
    - Schema.org markup
    - Directivas robots y canonical
    """
    
    # Expresiones regulares para extracción
    TITLE_PATTERN = re.compile(r'<title[^>]*>([^<]+)</title>', re.IGNORECASE)
    META_PATTERN = re.compile(
        r'<meta\s+(?:name|property|itemprop)=["\']([^"\']+)["\']\s+content=["\']([^"\']+)["\']',
        re.IGNORECASE
    )
    META_CONTENT_ATTR = re.compile(
        r'<meta\s+content=["\']([^"\']+)["\']\s+(?:name|property|itemprop)=["\']([^"\']+)["\']',
        re.IGNORECASE
    )
    CANONICAL_PATTERN = re.compile(
        r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)["\']',
        re.IGNORECASE
    )
    SCHEMA_PATTERN = re.compile(
        r'<script\s+type=["\']application/ld\+json["\'][^>]*>([^<]+)</script>',
        re.IGNORECASE | re.DOTALL
    )
    
    # Configuración de longitud óptima
    TITLE_MIN_LENGTH = 30
    TITLE_MAX_LENGTH = 60
    DESCRIPTION_MIN_LENGTH = 120
    DESCRIPTION_MAX_LENGTH = 160
    
    def __init__(
        self,
        strict_mode: bool = False,
        validate_schema: bool = True,
        analyze_quality: bool = True
    ):
        self.strict_mode = strict_mode
        self.validate_schema = validate_schema
        self.analyze_quality = analyze_quality
        self._og_prefix = "og:"
        self._twitter_prefix = "twitter:"
    
    def analyze(self, html_content: str, url: str) -> MetaAnalysisResult:
        """
        Analiza el contenido HTML y extrae todos los meta tags.
        
        Args:
            html_content: Contenido HTML de la página
            url: URL de origen para referencia
            
        Returns:
            MetaAnalysisResult con todos los meta tags extraídos y análisis de calidad
        """
        result = MetaAnalysisResult(url=url)
        result.analyzed_at = self._get_timestamp()
        
        if not html_content or not html_content.strip():
            result.errors.append("HTML content is empty or None")
            return result
        
        try:
            result.title = self._extract_title(html_content)
            result.description = self._extract_meta_content(html_content, "description")
            result.keywords = self._extract_keywords(html_content)
            result.og_tags = self._extract_og_tags(html_content)
            result.twitter_tags = self._extract_twitter_tags(html_content)
            result.canonical_url = self._extract_canonical(html_content)
            result.robots_directive = self._extract_robots(html_content)
            result.schema_data = self._extract_schema_data(html_content)
            result.all_tags = self._extract_all_meta_tags(html_content)
            
            if self.analyze_quality:
                quality_analysis = self._analyze_content_quality(result)
                result.content_quality = quality_analysis['quality']
                result.quality_score = quality_analysis['score']
                result.recommendations = quality_analysis['recommendations']
            
            self._validate_meta_tags(result)
            
        except Exception as e:
            result.errors.append(f"Analysis error: {str(e)}")
        
        return result
    
    def _extract_title(self, html: str) -> Optional[str]:
        """Extrae el título de la página."""
        match = self.TITLE_PATTERN.search(html)
        if match:
            return self._clean_text(match.group(1).strip())
        return None
    
    def _extract_meta_content(self, html: str, name: str) -> Optional[str]:
        """Extrae contenido de un meta tag específico."""
        patterns = [
            re.compile(rf'<meta\s+name=["\']({name})["\']\s+content=["\']([^"\']+)["\']', re.IGNORECASE),
            re.compile(rf'<meta\s+content=["\']([^"\']+)["\']\s+name=["\']({name})["\']', re.IGNORECASE),
        ]
        
        for pattern in patterns:
            match = pattern.search(html)
            if match:
                groups = match.groups()
                if name.lower() in [g.lower() for g in groups]:
                    content_idx = 1 if groups[0].lower() == name.lower() else 0
                    return self._clean_text(groups[content_idx])
                elif len(groups) > 1:
                    return self._clean_text(groups[1])
        
        return None
    
    def _extract_keywords(self, html: str) -> List[str]:
        """Extrae keywords del meta tag."""
        keywords_str = self._extract_meta_content(html, "keywords")
        if keywords_str:
            keywords = [k.strip() for k in keywords_str.split(',')]
            return [k for k in keywords if k]
        return []
    
    def _extract_og_tags(self, html: str) -> Dict[str, str]:
        """Extrae todos los Open Graph tags."""
        og_tags = {}
        pattern = re.compile(
            r'<meta\s+property=["\'](og:[^"\']+)["\']\s+content=["\']([^"\']+)["\']',
            re.IGNORECASE
        )
        
        for match in pattern.finditer(html):
            tag_name = match.group(1)
            content = self._clean_text(match.group(2))
            og_tags[tag_name] = content
        
        return og_tags
    
    def _extract_twitter_tags(self, html: str) -> Dict[str, str]:
        """Extrae todos los Twitter Card tags."""
        twitter_tags = {}
        pattern = re.compile(
            r'<meta\s+name=["\'](twitter:[^"\']+)["\']\s+content=["\']([^"\']+)["\']',
            re.IGNORECASE
        )
        
        for match in pattern.finditer(html):
            tag_name = match.group(1)
            content = self._clean_text(match.group(2))
            twitter_tags[tag_name] = content
        
        return twitter_tags
    
    def _extract_canonical(self, html: str) -> Optional[str]:
        """Extrae la URL canónica."""
        match = self.CANONICAL_PATTERN.search(html)
        if match:
            return match.group(1).strip()
        return None
    
    def _extract_robots(self, html: str) -> Optional[str]:
        """Extrae directivas de robots."""
        return self._extract_meta_content(html, "robots")
    
    def _extract_schema_data(self, html: str) -> List[Dict]:
        """Extrae datos de Schema.org JSON-LD."""
        schema_data = []
        import json
        
        for match in self.SCHEMA_PATTERN.finditer(html):
            try:
                data = json.loads(match.group(1))
                if isinstance(data, dict):
                    schema_data.append(data)
                elif isinstance(data, list):
                    schema_data.extend(data)
            except (json.JSONDecodeError, Exception):
                continue
        
        return schema_data
    
    def _extract_all_meta_tags(self, html: str) -> List[MetaTag]:
        """Extrae todos los meta tags en orden de aparición."""
        all_tags = []
        order = 0
        
        for match in self.META_PATTERN.finditer(html):
            tag_type = self._classify_meta_tag(match.group(1))
            tag = MetaTag(
                name=match.group(1),
                content=match.group(2),
                tag_type=tag_type,
                order=order
            )
            all_tags.append(tag)
            order += 1
        
        for match in self.META_CONTENT_ATTR.finditer(html):
            tag_name = match.group(2)
            if not any(t.name == tag_name for t in all_tags):
                tag_type = self._classify_meta_tag(tag_name)
                tag = MetaTag(
                    name=tag_name,
                    content=match.group(1),
                    tag_type=tag_type,
                    order=order
                )
                all_tags.append(tag)
                order += 1
        
        return all_tags
    
    def _classify_meta_tag(self, name: str) -> MetaTagType:
        """Clasifica el tipo de meta tag."""
        name_lower = name.lower()
        
        if name_lower == "title":
            return MetaTagType.TITLE
        elif name_lower == "description":
            return MetaTagType.DESCRIPTION
        elif name_lower == "keywords":
            return MetaTagType.KEYWORDS
        elif name_lower.startswith(self._og_prefix):
            return MetaTagType.OG_TITLE if name_lower == "og:title" else MetaTagType.OG_DESCRIPTION
        elif name_lower.startswith(self._twitter_prefix):
            return MetaTagType.TWITTER_CARD
        elif name_lower == "robots":
            return MetaTagType.ROBOTS
        elif name_lower == "canonical":
            return MetaTagType.CANONICAL
        else:
            return MetaTagType.CUSTOM
    
    def _clean_text(self, text: str) -> str:
        """Limpia el texto de espacios y caracteres especiales."""
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text)
        text = text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
        text = text.replace('&quot;', '"').replace('&#39;', "'")
        return text.strip()
    
    def _analyze_content_quality(self, result: MetaAnalysisResult) -> Dict:
        """Analiza la calidad del contenido basado en meta tags."""
        score = 0.0
        recommendations = []
        quality = ContentQuality.UNKNOWN
        
        title_score = self._score_title(result.title)
        desc_score = self._score_description(result.description)
        og_score = len(result.og_tags) / 4
        twitter_score = len(result.twitter_tags) / 4
        
        score = (title_score * 30 + desc_score * 30 + og_score * 25 + twitter_score * 15)
        
        if result.title:
            if len(result.title) < self.TITLE_MIN_LENGTH:
                recommendations.append(
                    f"Title is too short ({len(result.title)} chars). "
                    f"Recommended: {self.TITLE_MIN_LENGTH}-{self.TITLE_MAX_LENGTH} chars."
                )
            elif len(result.title) > self.TITLE_MAX_LENGTH:
                recommendations.append(
                    f"Title is too long ({len(result.title)} chars). "
                    f"Recommended: {self.TITLE_MIN_LENGTH}-{self.TITLE_MAX_LENGTH} chars."
                )
        
        if result.description:
            if len(result.description) < self.DESCRIPTION_MIN_LENGTH:
                recommendations.append(
                    f"Description is too short ({len(result.description)} chars). "
                    f"Recommended: {self.DESCRIPTION_MIN_LENGTH}-{self.DESCRIPTION_MAX_LENGTH} chars."
                )
            elif len(result.description) > self.DESCRIPTION_MAX_LENGTH:
                recommendations.append(
                    f"Description may be truncated in search results "
                    f"({len(result.description)} chars)."
                )
        else:
            recommendations.append("Missing meta description tag.")
        
        if not result.og_tags:
            recommendations.append("Missing Open Graph tags for social sharing.")
        elif 'og:title' not in result.og_tags:
            recommendations.append("Missing og:title tag.")
        elif 'og:description' not in result.og_tags:
            recommendations.append("Missing og:description tag.")
        elif 'og:image' not in result.og_tags:
            recommendations.append("Missing og:image tag.")
        
        if not result.twitter_tags:
            recommendations.append("Missing Twitter Card tags.")
        
        if not result.canonical_url:
            recommendations.append("Missing canonical URL tag.")
        
        if score >= 85:
            quality = ContentQuality.EXCELLENT
        elif score >= 70:
            quality = ContentQuality.GOOD
        elif score >= 50:
            quality = ContentQuality.AVERAGE
        else:
            quality = ContentQuality.POOR
        
        if self.strict_mode and recommendations:
            result.warnings.extend(recommendations)
        
        return {
            'score': score,
            'quality': quality,
            'recommendations': recommendations
        }
    
    def _score_title(self, title: Optional[str]) -> float:
        """Calcula score para el título."""
        if not title:
            return 0.0
        
        score = 50.0
        
        length = len(title)
        if self.TITLE_MIN_LENGTH <= length <= self.TITLE_MAX_LENGTH:
            score += 30
        elif length < self.TITLE_MIN_LENGTH:
            score += length / self.TITLE_MIN_LENGTH * 20
        else:
            score += 30 - (length - self.TITLE_MAX_LENGTH) * 0.5
        
        words = len(title.split())
        if 3 <= words <= 9:
            score += 20
        else:
            score += words / 9 * 20 if words <= 9 else 20
        
        return min(score, 100.0)
    
    def _score_description(self, description: Optional[str]) -> float:
        """Calcula score para la descripción."""
        if not description:
            return 0.0
        
        score = 50.0
        
        length = len(description)
        if self.DESCRIPTION_MIN_LENGTH <= length <= self.DESCRIPTION_MAX_LENGTH:
            score += 30
        elif length < self.DESCRIPTION_MIN_LENGTH:
            score += length / self.DESCRIPTION_MIN_LENGTH * 20
        else:
            score += 30 - (length - self.DESCRIPTION_MAX_LENGTH) * 0.1
        
        sentences = description.count('.') + 1
        score += min(sentences * 5, 20)
        
        return min(score, 100.0)
    
    def _validate_meta_tags(self, result: MetaAnalysisResult):
        """Valida los meta tags y genera advertencias."""
        if result.title and len(result.title) > 70:
            result.warnings.append(
                f"Title may be truncated in search results (70+ chars)."
            )
        
        if result.description and result.description.count('\n') > 2:
            result.warnings.append(
                "Description contains multiple newlines. Consider consolidating."
            )
        
        duplicate_og = [
            k for k in ['og:title', 'og:description']
            if result.og_tags.get(k) == (result.title if 'og:title' in k else result.description)
        ]
        if duplicate_og:
            result.warnings.append(
                f"OG tags ({', '.join(duplicate_og)}) are identical to title/description. "
                "Consider using optimized versions for social sharing."
            )
        
        if result.og_tags.get('og:image') and not result.og_tags.get('og:image:width'):
            result.warnings.append(
                "og:image lacks width specification. Add og:image:width for better rendering."
            )
    
    def _get_timestamp(self) -> str:
        """Obtiene timestamp actual ISO."""
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()
    
    def extract_for_seo(self, html_content: str, url: str) -> Dict[str, str]:
        """Método conveniente para extraer datos SEO principales."""
        result = self.analyze(html_content, url)
        return {
            'title': result.title or "",
            'description': result.description or "",
            'canonical': result.canonical_url or "",
            'og_title': result.og_tags.get('og:title', ''),
            'og_description': result.og_tags.get('og:description', ''),
            'og_image': result.og_tags.get('og:image', ''),
            'twitter_card': result.twitter_tags.get('twitter:card', ''),
            'quality_score': result.quality_score
        }
    
    def get_social_preview_data(self, html_content: str, url: str) -> Dict:
        """Obtiene datos optimizados para preview en redes sociales."""
        result = self.analyze(html_content, url)
        
        return {
            'title': result.og_tags.get('og:title') or result.title or "Untitled",
            'description': result.og_tags.get('og:description') or result.description or "",
            'image': result.og_tags.get('og:image') or result.twitter_tags.get('twitter:image', ''),
            'url': result.og_tags.get('og:url') or result.canonical_url or url,
            'site_name': result.og_tags.get('og:site_name', ''),
            'twitter_card_type': result.twitter_tags.get('twitter:card', 'summary'),
            'platform': self._detect_platform(result)
        }
    
    def _detect_platform(self, result: MetaAnalysisResult) -> str:
        """Detecta la plataforma objetivo basada en los tags."""
        if result.twitter_tags.get('twitter:card'):
            return "twitter"
        elif result.og_tags:
            return "facebook"
        return "generic"


def create_meta_tags_analyzer(
    strict_mode: bool = False,
    validate_schema: bool = True,
    analyze_quality: bool = True
) -> MetaTagsAnalyzer:
    """Factory function para crear instancias del analizador."""
    return MetaTagsAnalyzer(
        strict_mode=strict_mode,
        validate_schema=validate_schema,
        analyze_quality=analyze_quality
    )