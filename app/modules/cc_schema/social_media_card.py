"""
Social Media Card Validator Module
===================================
Valida y optimiza Open Graph / Twitter Cards para preview social.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class CardType(Enum):
    """Tipos de Twitter Cards."""
    SUMMARY = "summary"
    SUMMARY_LARGE_IMAGE = "summary_large_image"
    APP = "app"
    PLAYER = "player"
    UNKNOWN = "unknown"


class Platform(Enum):
    """Plataformas sociales soportadas."""
    FACEBOOK = "facebook"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    DISCORD = "discord"
    TELEGRAM = "telegram"
    GENERIC = "generic"


class ValidationSeverity(Enum):
    """Severidad de validación."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    SUCCESS = "success"


@dataclass
class CardSpec:
    """Especificaciones de una tarjeta social."""
    name: str
    platform: Platform
    min_width: int
    min_height: int
    max_width: int
    max_height: int
    aspect_ratio: Optional[str] = None
    max_size_kb: int = 5000
    formats: List[str] = field(default_factory=lambda: ['jpg', 'png', 'webp'])


@dataclass
class ValidationIssue:
    """Problema de validación encontrado."""
    field: str
    message: str
    severity: ValidationSeverity
    suggestion: Optional[str] = None
    code: Optional[str] = None


@dataclass
class SocialCardResult:
    """Resultado de validación de tarjetas sociales."""
    url: str
    platform: Platform
    is_valid: bool
    card_type: CardType = CardType.UNKNOWN
    title: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    site_name: Optional[str] = None
    locale: Optional[str] = None
    og_tags: Dict[str, str] = field(default_factory=dict)
    twitter_tags: Dict[str, str] = field(default_factory=dict)
    issues: List[ValidationIssue] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    preview_data: Dict = field(default_factory=dict)
    validated_at: Optional[str] = None


class SocialMediaCardValidator:
    """
    Validador de tarjetas sociales Open Graph y Twitter Cards.
    
    Valida:
    - Open Graph tags para Facebook/LinkedIn
    - Twitter Cards para Twitter
    - Especificaciones de imagen (dimensiones, formato, tamaño)
    - Completitud y optimización
    """
    
    # Especificaciones por plataforma
    CARD_SPECS: Dict[Platform, Dict[CardType, CardSpec]] = {
        Platform.FACEBOOK: {
            CardType.SUMMARY: CardSpec(
                name="Facebook Summary",
                platform=Platform.FACEBOOK,
                min_width=200,
                min_height=200,
                max_width=1200,
                max_height=1200,
                aspect_ratio="1.91:1",
                max_size_kb=5000
            ),
            CardType.SUMMARY_LARGE_IMAGE: CardSpec(
                name="Facebook Large Image",
                platform=Platform.FACEBOOK,
                min_width=600,
                min_height=315,
                max_width=1200,
                max_height=630,
                aspect_ratio="1.91:1",
                max_size_kb=5000
            ),
        },
        Platform.TWITTER: {
            CardType.SUMMARY: CardSpec(
                name="Twitter Summary",
                platform=Platform.TWITTER,
                min_width=120,
                min_height=120,
                max_width=1200,
                max_height=1200,
                aspect_ratio=None,
                max_size_kb=5000
            ),
            CardType.SUMMARY_LARGE_IMAGE: CardSpec(
                name="Twitter Summary Large Image",
                platform=Platform.TWITTER,
                min_width=300,
                min_height=157,
                max_width=1200,
                max_height=675,
                aspect_ratio="2:1",
                max_size_kb=5000
            ),
        },
        Platform.LINKEDIN: {
            CardType.SUMMARY: CardSpec(
                name="LinkedIn Preview",
                platform=Platform.LINKEDIN,
                min_width=300,
                min_height=157,
                max_width=1200,
                max_height=627,
                aspect_ratio="1.91:1",
                max_size_kb=5000
            ),
        },
    }
    
    # Límites de caracteres por plataforma
    TITLE_LIMITS: Dict[Platform, int] = {
        Platform.FACEBOOK: 60,
        Platform.TWITTER: 70,
        Platform.LINKEDIN: 60,
        Platform.DISCORD: 256,
        Platform.TELEGRAM: 255,
        Platform.GENERIC: 70,
    }
    
    DESCRIPTION_LIMITS: Dict[Platform, int] = {
        Platform.FACEBOOK: 200,
        Platform.TWITTER: 200,
        Platform.LINKEDIN: 200,
        Platform.DISCORD: 2048,
        Platform.TELEGRAM: 1024,
        Platform.GENERIC: 160,
    }
    
    def __init__(
        self,
        platform: Platform = Platform.GENERIC,
        strict_mode: bool = False,
        validate_images: bool = True,
        require_og_tags: bool = True
    ):
        self.platform = platform
        self.strict_mode = strict_mode
        self.validate_images = validate_images
        self.require_og_tags = require_og_tags
    
    def validate(self, html_content: str, url: str, target_platform: Optional[Platform] = None) -> SocialCardResult:
        """
        Valida las tarjetas sociales en el contenido HTML.
        
        Args:
            html_content: Contenido HTML de la página
            url: URL de origen
            target_platform: Plataforma específica a validar (None = todas)
            
        Returns:
            SocialCardResult con el resultado de validación
        """
        platform = target_platform or self.platform
        result = SocialCardResult(
            url=url,
            platform=platform,
            is_valid=True,
            validated_at=self._get_timestamp()
        )
        
        if not html_content:
            result.is_valid = False
            result.issues.append(ValidationIssue(
                field="html_content",
                message="HTML content is empty",
                severity=ValidationSeverity.ERROR,
                code="EMPTY_CONTENT"
            ))
            return result
        
        og_tags = self._extract_og_tags(html_content)
        twitter_tags = self._extract_twitter_tags(html_content)
        
        result.og_tags = og_tags
        result.twitter_tags = twitter_tags
        result.card_type = self._detect_card_type(twitter_tags, og_tags)
        
        result.title = og_tags.get('og:title') or self._extract_title(html_content)
        result.description = og_tags.get('og:description') or self._extract_meta_description(html_content)
        result.image_url = og_tags.get('og:image') or twitter_tags.get('twitter:image')
        result.image_width = self._parse_int(og_tags.get('og:image:width'))
        result.image_height = self._parse_int(og_tags.get('og:image:height'))
        result.site_name = og_tags.get('og:site_name')
        result.locale = og_tags.get('og:locale')
        
        self._validate_title(result)
        self._validate_description(result)
        self._validate_image(result)
        self._validate_required_tags(result, og_tags, twitter_tags)
        self._validate_platform_specific(result, og_tags, twitter_tags)
        
        if self.strict_mode and result.issues:
            result.is_valid = False
        
        result.recommendations = self._generate_recommendations(result, og_tags, twitter_tags)
        result.preview_data = self._build_preview_data(result)
        
        return result
    
    def _extract_og_tags(self, html: str) -> Dict[str, str]:
        """Extrae todos los Open Graph tags."""
        og_tags = {}
        pattern = re.compile(
            r'<meta\s+property=["\'](og:[^"\']+)["\']\s+content=["\']([^"\']+)["\']',
            re.IGNORECASE
        )
        
        for match in pattern.finditer(html):
            og_tags[match.group(1).lower()] = match.group(2)
        
        return og_tags
    
    def _extract_twitter_tags(self, html: str) -> Dict[str, str]:
        """Extrae todos los Twitter Card tags."""
        twitter_tags = {}
        pattern = re.compile(
            r'<meta\s+name=["\'](twitter:[^"\']+)["\']\s+content=["\']([^"\']+)["\']',
            re.IGNORECASE
        )
        
        for match in pattern.finditer(html):
            twitter_tags[match.group(1).lower()] = match.group(2)
        
        return twitter_tags
    
    def _extract_title(self, html: str) -> Optional[str]:
        """Extrae el título de la página."""
        match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
        return match.group(1).strip() if match else None
    
    def _extract_meta_description(self, html: str) -> Optional[str]:
        """Extrae la meta description."""
        patterns = [
            re.compile(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']', re.IGNORECASE),
            re.compile(r'<meta\s+content=["\']([^"\']+)["\']\s+name=["\']description["\']', re.IGNORECASE),
        ]
        
        for pattern in patterns:
            match = pattern.search(html)
            if match:
                return match.group(1)
        
        return None
    
    def _detect_card_type(self, twitter_tags: Dict, og_tags: Dict) -> CardType:
        """Detecta el tipo de tarjeta social."""
        twitter_card = twitter_tags.get('twitter:card', '')
        
        if twitter_card == 'summary_large_image':
            return CardType.SUMMARY_LARGE_IMAGE
        elif twitter_card == 'summary':
            return CardType.SUMMARY
        elif twitter_card in ['app', 'player']:
            return CardType.UNKNOWN
        elif og_tags.get('og:image'):
            return CardType.SUMMARY_LARGE_IMAGE
        elif og_tags.get('og:type') == 'article':
            return CardType.SUMMARY
        
        return CardType.SUMMARY
    
    def _parse_int(self, value: Optional[str]) -> Optional[int]:
        """Convierte string a entero de forma segura."""
        if value:
            try:
                return int(value)
            except (ValueError, TypeError):
                pass
        return None
    
    def _validate_title(self, result: SocialCardResult):
        """Valida el título según límites de la plataforma."""
        if not result.title:
            result.issues.append(ValidationIssue(
                field="title",
                message="Missing og:title tag",
                severity=ValidationSeverity.WARNING,
                suggestion="Add <meta property='og:title' content='Your Title'>",
                code="MISSING_TITLE"
            ))
            return
        
        limit = self.TITLE_LIMITS.get(result.platform, 60)
        if len(result.title) > limit:
            result.issues.append(ValidationIssue(
                field="title",
                message=f"Title exceeds {limit} characters ({len(result.title)})",
                severity=ValidationSeverity.WARNING,
                suggestion=f"Truncate title to {limit} characters for better display",
                code="TITLE_TOO_LONG"
            ))
    
    def _validate_description(self, result: SocialCardResult):
        """Valida la descripción según límites de la plataforma."""
        if not result.description:
            result.issues.append(ValidationIssue(
                field="description",
                message="Missing og:description tag",
                severity=ValidationSeverity.WARNING,
                suggestion="Add <meta property='og:description' content='Your description'>",
                code="MISSING_DESCRIPTION"
            ))
            return
        
        limit = self.DESCRIPTION_LIMITS.get(result.platform, 160)
        if len(result.description) > limit:
            result.issues.append(ValidationIssue(
                field="description",
                message=f"Description exceeds {limit} characters ({len(result.description)})",
                severity=ValidationSeverity.WARNING,
                suggestion=f"Truncate description to {limit} characters to avoid truncation in previews",
                code="DESCRIPTION_TOO_LONG"
            ))
    
    def _validate_image(self, result: SocialCardResult):
        """Valida la imagen según especificaciones de la plataforma."""
        if not result.image_url:
            result.issues.append(ValidationIssue(
                field="image",
                message="Missing og:image tag",
                severity=ValidationSeverity.ERROR,
                suggestion="Add <meta property='og:image' content='https://example.com/image.jpg'>",
                code="MISSING_IMAGE"
            ))
            return
        
        ext = result.image_url.lower().split('?')[0]
        allowed_formats = ['jpg', 'jpeg', 'png', 'gif', 'webp']
        is_allowed = any(ext.endswith(f'.{fmt}') for fmt in allowed_formats)
        
        if not is_allowed:
            result.issues.append(ValidationIssue(
                field="image",
                message=f"Image format may not be supported",
                severity=ValidationSeverity.WARNING,
                suggestion="Use JPG, PNG, GIF, or WebP format",
                code="UNSUPPORTED_IMAGE_FORMAT"
            ))
        
        if self.validate_images:
            if result.image_width and result.image_height:
                if result.image_width < 200 or result.image_height < 200:
                    result.issues.append(ValidationIssue(
                        field="image",
                        message=f"Image dimensions ({result.image_width}x{result.image_height}) are too small",
                        severity=ValidationSeverity.WARNING,
                        suggestion="Use images at least 300x300 for optimal display",
                        code="IMAGE_TOO_SMALL"
                    ))
            elif not result.image_width or not result.image_height:
                result.issues.append(ValidationIssue(
                    field="image",
                    message="Image dimensions not specified",
                    severity=ValidationSeverity.INFO,
                    suggestion="Add og:image:width and og:image:height for better rendering",
                    code="MISSING_IMAGE_DIMENSIONS"
                ))
    
    def _validate_required_tags(self, result: SocialCardResult, og_tags: Dict, twitter_tags: Dict):
        """Valida que estén presentes los tags requeridos."""
        required_og = ['og:title', 'og:type', 'og:image', 'og:url']
        missing_og = [tag for tag in required_og if tag not in og_tags]
        
        if missing_og and self.require_og_tags:
            result.issues.append(ValidationIssue(
                field="og_tags",
                message=f"Missing required Open Graph tags: {', '.join(missing_og)}",
                severity=ValidationSeverity.ERROR,
                suggestion=f"Add missing tags: {', '.join(missing_og)}",
                code="MISSING_REQUIRED_OG"
            ))
            result.is_valid = False
        
        if not twitter_tags.get('twitter:card'):
            result.issues.append(ValidationIssue(
                field="twitter:card",
                message="Missing twitter:card tag",
                severity=ValidationSeverity.WARNING,
                suggestion="Add <meta name='twitter:card' content='summary_large_image'>",
                code="MISSING_TWITTER_CARD"
            ))
        
        if twitter_tags and not twitter_tags.get('twitter:site'):
            result.issues.append(ValidationIssue(
                field="twitter:site",
                message="Missing twitter:site tag",
                severity=ValidationSeverity.INFO,
                suggestion="Add <meta name='twitter:site' content='@YourUsername'>",
                code="MISSING_TWITTER_SITE"
            ))
    
    def _validate_platform_specific(self, result: SocialCardResult, og_tags: Dict, twitter_tags: Dict):
        """Valida requisitos específicos de cada plataforma."""
        if result.platform == Platform.TWITTER:
            if result.card_type == CardType.SUMMARY_LARGE_IMAGE:
                if not result.image_url:
                    result.issues.append(ValidationIssue(
                        field="image",
                        message="Large image card requires og:image",
                        severity=ValidationSeverity.ERROR,
                        suggestion="Add og:image for summary_large_image card",
                        code="LARGE_IMAGE_REQUIRES_IMAGE"
                    ))
        
        elif result.platform == Platform.FACEBOOK:
            if not og_tags.get('fb:app_id'):
                result.issues.append(ValidationIssue(
                    field="fb:app_id",
                    message="Missing Facebook App ID",
                    severity=ValidationSeverity.INFO,
                    suggestion="Add <meta property='fb:app_id' content='YOUR_APP_ID'> for analytics",
                    code="MISSING_FB_APP_ID"
                ))
    
    def _generate_recommendations(self, result: SocialCardResult, og_tags: Dict, twitter_tags: Dict) -> List[str]:
        """Genera recomendaciones para mejorar las tarjetas sociales."""
        recommendations = []
        
        if not og_tags.get('og:title'):
            recommendations.append("Add og:title for better social sharing")
        
        if not og_tags.get('og:description'):
            recommendations.append("Add og:description to improve click-through rate")
        
        if og_tags.get('og:image') and not og_tags.get('og:image:alt'):
            recommendations.append("Add og:image:alt for accessibility")
        
        if not twitter_tags.get('twitter:card'):
            recommendations.append("Add twitter:card meta tag for Twitter sharing")
        
        if not og_tags.get('og:locale'):
            recommendations.append("Add og:locale to specify content language")
        
        if not og_tags.get('og:site_name'):
            recommendations.append("Add og:site_name for brand consistency")
        
        if result.image_url and not (result.image_width and result.image_height):
            recommendations.append("Specify og:image:width and og:image:height for optimal rendering")
        
        if result.title and len(result.title) > self.TITLE_LIMITS.get(result.platform, 60):
            recommendations.append(f"Truncate title to {self.TITLE_LIMITS.get(result.platform, 60)} chars")
        
        if result.description and len(result.description) > self.DESCRIPTION_LIMITS.get(result.platform, 160):
            recommendations.append(f"Truncate description to {self.DESCRIPTION_LIMITS.get(result.platform, 160)} chars")
        
        if twitter_tags and not twitter_tags.get('twitter:creator'):
            recommendations.append("Add twitter:creator for content attribution")
        
        return recommendations
    
    def _build_preview_data(self, result: SocialCardResult) -> Dict:
        """Construye datos de preview optimizados."""
        return {
            'title': result.title or "Untitled",
            'description': result.description or "",
            'image': {
                'url': result.image_url,
                'width': result.image_width,
                'height': result.image_height,
                'alt': result.preview_data.get('image', {}).get('alt', '')
            },
            'site_name': result.site_name or "",
            'url': result.url,
            'card_type': result.card_type.value,
            'platform': result.platform.value,
            'locale': result.locale or 'en_US',
            'validation_passed': result.is_valid,
            'issue_count': len(result.issues),
            'recommendation_count': len(result.recommendations)
        }
    
    def _get_timestamp(self) -> str:
        """Obtiene timestamp actual ISO."""
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()
    
    def validate_for_all_platforms(self, html_content: str, url: str) -> Dict[Platform, SocialCardResult]:
        """Valida tarjetas sociales para todas las plataformas."""
        results = {}
        
        for platform in Platform:
            if platform != Platform.GENERIC:
                results[platform] = self.validate(html_content, url, platform)
        
        return results


def create_social_card_validator(
    platform: Platform = Platform.GENERIC,
    strict_mode: bool = False,
    validate_images: bool = True
) -> SocialMediaCardValidator:
    """Factory function para crear instancias del validador."""
    return SocialMediaCardValidator(
        platform=platform,
        strict_mode=strict_mode,
        validate_images=validate_images
    )