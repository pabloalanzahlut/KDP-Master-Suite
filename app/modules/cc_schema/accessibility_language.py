"""
Accessibility & Language Checker Module
========================================
Valida accesibilidad web y detección de idioma/región.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum


class AccessibilityLevel(Enum):
    """Nivel de accesibilidad."""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    FAIL = "fail"


class LanguageCode(Enum):
    """Códigos de idioma soportados (ISO 639-1)."""
    EN = "en"
    ES = "es"
    FR = "fr"
    DE = "de"
    IT = "it"
    PT = "pt"
    RU = "ru"
    ZH = "zh"
    JA = "ja"
    KO = "ko"
    AR = "ar"
    HI = "hi"
    NL = "nl"
    PL = "pl"
    TR = "tr"
    VI = "vi"
    TH = "th"
    UNKNOWN = "unknown"


@dataclass
class A11yIssue:
    """Problema de accesibilidad encontrado."""
    code: str
    element: str
    message: str
    wcag_criterion: str
    severity: str
    suggestion: Optional[str] = None
    line: Optional[int] = None


@dataclass
class A11yResult:
    """Resultado del análisis de accesibilidad."""
    url: str
    score: float
    level: AccessibilityLevel
    issues: List[A11yIssue] = field(default_factory=list)
    passed_checks: int = 0
    total_checks: int = 0
    elements_with_issues: int = 0
    critical_issues: int = 0
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    analyzed_at: Optional[str] = None


@dataclass
class LanguageInfo:
    """Información de idioma detectada."""
    primary_language: LanguageCode
    confidence: float
    detected_languages: List[Tuple[LanguageCode, float]] = field(default_factory=list)
    region: Optional[str] = None
    locale: Optional[str] = None
    html_lang_attribute: Optional[str] = None
    content_language: Optional[str] = None


@dataclass
class A11yLanguageResult:
    """Resultado combinado de accesibilidad y lenguaje."""
    accessibility: A11yResult
    language: LanguageInfo
    overall_score: float
    is_accessible: bool
    matches_preferences: bool
    detected_issues: List[str] = field(default_factory=list)


class AccessibilityLanguageChecker:
    """
    Validador de accesibilidad web y detector de idioma/región.
    
    Analiza:
    - Accesibilidad WCAG 2.1 (A, AA, AAA)
    - Detección de idioma de contenido
    - Atributos lang y dir
    - Contraste de colores
    - Estructura semántica
    - Navegación por teclado
    """
    
    # Patrones comunes de elementos problemáticos
    IMG_WITHOUT_ALT = re.compile(r'<img(?![^>]*\balt=)([^>]*)>', re.IGNORECASE)
    LINK_WITHOUT_TEXT = re.compile(r'<a(?![^>]*>(?:\s|\S)*</a>)[^>]*href=["\'][^"\']+["\'][^>]*>', re.IGNORECASE)
    BUTTON_WITHOUT_TEXT = re.compile(r'<button(?![^>]*>[^<]*</button>)[^>]*>', re.IGNORECASE)
    INPUT_WITHOUT_LABEL = re.compile(r'<input(?![^>]*\b(?:aria-label|id)=(?:["\'][^"\']+["\']|[^>\s]+))(?!.*>)[^>]*>', re.IGNORECASE)
    HEADING_SKIP = re.compile(r'<h([2-6])(?![^>]*id=)[^>]*>', re.IGNORECASE)
    DUPLICATE_ID = re.compile(r'\sid=["\']([^"\']+)["\']', re.IGNORECASE)
    
    # Contraste mínimo (WCAG AA)
    MIN_CONTRAST_RATIO = 4.5
    LARGE_TEXT_CONTRAST = 3.0
    
    def __init__(
        self,
        wcag_level: str = "AA",
        check_language: bool = True,
        check_contrast: bool = True,
        languages_preferred: Optional[List[LanguageCode]] = None
    ):
        self.wcag_level = wcag_level.upper()
        self.check_language = check_language
        self.check_contrast = check_contrast
        self.languages_preferred = languages_preferred or [LanguageCode.EN]
    
    def analyze(self, html_content: str, url: str) -> A11yLanguageResult:
        """
        Análisis completo de accesibilidad y lenguaje.
        
        Args:
            html_content: Contenido HTML a analizar
            url: URL de origen
            
        Returns:
            A11yLanguageResult con análisis combinado
        """
        accessibility = self._check_accessibility(html_content, url)
        language = self._detect_language(html_content)
        
        issues = []
        matches_preferences = self._check_language_preference(language, issues)
        
        overall_score = (accessibility.score * 0.7 + language.confidence * 30)
        is_accessible = accessibility.level.value in ['excellent', 'good', 'fair']
        
        return A11yLanguageResult(
            accessibility=accessibility,
            language=language,
            overall_score=overall_score,
            is_accessible=is_accessible,
            matches_preferences=matches_preferences,
            detected_issues=issues
        )
    
    def _check_accessibility(self, html: str, url: str) -> A11yResult:
        """Realiza el análisis de accesibilidad."""
        result = A11yResult(url=url, score=0.0, level=AccessibilityLevel.FAIL)
        result.analyzed_at = self._get_timestamp()
        
        if not html:
            result.warnings.append("HTML content is empty")
            return result
        
        checks = [
            ('images_alt', self._check_images_alt),
            ('headings_structure', self._check_headings),
            ('links_text', self._check_links_text),
            ('form_labels', self._check_form_labels),
            ('html_lang', self._check_html_lang),
            ('color_contrast', self._check_color_contrast),
            ('semantic_structure', self._check_semantic_structure),
            ('aria_attributes', self._check_aria),
        ]
        
        result.total_checks = len(checks)
        
        for check_name, check_func in checks:
            check_result = check_func(html)
            if check_result['passed']:
                result.passed_checks += 1
            else:
                result.issues.extend(check_result['issues'])
        
        result.elements_with_issues = len(set(issue.code for issue in result.issues))
        result.critical_issues = sum(1 for issue in result.issues if issue.severity == 'critical')
        
        result.score = self._calculate_a11y_score(result)
        result.level = self._determine_a11y_level(result.score)
        result.recommendations = self._generate_a11y_recommendations(result.issues)
        
        return result
    
    def _check_images_alt(self, html: str) -> Dict:
        """Verifica que todas las imágenes tengan atributo alt."""
        issues = []
        passed = True
        
        for match in self.IMG_WITHOUT_ALT.finditer(html):
            img_tag = match.group(0)
            
            if 'alt=""' not in img_tag.lower() and 'alt=' not in img_tag.lower():
                issues.append(A11yIssue(
                    code="IMG_MISSING_ALT",
                    element="img",
                    message="Image missing alt attribute",
                    wcag_criterion="1.1.1 Non-text Content",
                    severity="critical",
                    suggestion="Add alt attribute: alt='description' or alt='' for decorative images",
                    line=html[:match.start()].count('\n') + 1
                ))
                passed = False
        
        return {'passed': passed, 'issues': issues}
    
    def _check_headings(self, html: str) -> Dict:
        """Verifica estructura de encabezados."""
        issues = []
        passed = True
        
        headings = re.findall(r'<h([1-6])([^>]*)>', html, re.IGNORECASE)
        
        if headings:
            prev_level = 0
            for level, attrs in headings:
                level = int(level)
                
                if level > prev_level + 1:
                    issues.append(A11yIssue(
                        code="HEADING_SKIP",
                        element=f"h{level}",
                        message=f"Skipped heading level from h{prev_level} to h{level}",
                        wcag_criterion="1.3.1 Info and Relationships",
                        severity="warning",
                        suggestion=f"Use h{prev_level + 1} instead of h{level}"
                    ))
                
                if level > 1 and 'id=' not in attrs.lower() and 'class=' not in attrs.lower():
                    pass
                
                prev_level = level
        else:
            issues.append(A11yIssue(
                code="HEADING_NONE",
                element="heading",
                message="No headings found in document",
                wcag_criterion="SC 2.4.6",
                severity="warning",
                suggestion="Add descriptive headings to improve document structure"
            ))
        
        return {'passed': passed, 'issues': issues}
    
    def _check_links_text(self, html: str) -> Dict:
        """Verifica que los enlaces tengan texto descriptivo."""
        issues = []
        passed = True
        
        link_pattern = re.compile(r'<a([^>]*)>([^<]*)</a>', re.IGNORECASE)
        
        for match in link_pattern.finditer(html):
            link_text = match.group(2).strip()
            attrs = match.group(1)
            
            has_text = len(link_text) > 0 and link_text not in ['', ' ', '\n']
            has_aria = 'aria-label' in attrs.lower() or 'aria-labelledby' in attrs.lower()
            
            if not has_text and not has_aria:
                issues.append(A11yIssue(
                    code="LINK_EMPTY_TEXT",
                    element="a",
                    message="Link has no text or aria-label",
                    wcag_criterion="2.4.4 Link Purpose",
                    severity="warning",
                    suggestion="Add descriptive link text or aria-label"
                ))
                passed = False
        
        return {'passed': passed, 'issues': issues}
    
    def _check_form_labels(self, html: str) -> Dict:
        """Verifica que los campos de formulario tengan labels."""
        issues = []
        passed = True
        
        inputs = re.findall(r'<input([^>]*)>', html, re.IGNORECASE)
        input_types_excluded = {'hidden', 'submit', 'button', 'reset', 'image'}
        
        for input_tag in inputs:
            input_type = re.search(r'type=["\']([^"\']+)["\']', input_tag, re.IGNORECASE)
            input_type = input_type.group(1) if input_type else 'text'
            
            if input_type.lower() in input_types_excluded:
                continue
            
            has_label = (
                'id=' in input_tag.lower() or
                'aria-label' in input_tag.lower() or
                'aria-labelledby' in input_tag.lower()
            )
            
            if not has_label:
                issues.append(A11yIssue(
                    code="INPUT_MISSING_LABEL",
                    element="input",
                    message=f"Input field missing label or aria-label (type={input_type})",
                    wcag_criterion="1.3.1 Info and Relationships",
                    severity="critical",
                    suggestion="Add id attribute and associate with <label for='id'> or use aria-label"
                ))
                passed = False
        
        return {'passed': passed, 'issues': issues}
    
    def _check_html_lang(self, html: str) -> Dict:
        """Verifica atributo lang en HTML."""
        issues = []
        passed = True
        
        html_tag = re.search(r'<html[^>]*>', html, re.IGNORECASE)
        
        if not html_tag:
            issues.append(A11yIssue(
                code="HTML_MISSING",
                element="html",
                message="No <html> tag found",
                wcag_criterion="3.1.1 Language of Page",
                severity="critical",
                suggestion="Add <html lang='en'> with appropriate language code"
            ))
            passed = False
        else:
            lang_attr = re.search(r'lang=["\']([^"\']+)["\']', html_tag.group(0), re.IGNORECASE)
            
            if not lang_attr:
                issues.append(A11yIssue(
                    code="HTML_LANG_MISSING",
                    element="html",
                    message="Missing lang attribute on html element",
                    wcag_criterion="3.1.1 Language of Page",
                    severity="critical",
                    suggestion="Add lang attribute: <html lang='en'>"
                ))
                passed = False
        
        return {'passed': passed, 'issues': issues}
    
    def _check_color_contrast(self, html: str) -> Dict:
        """Analiza contraste de colores (simplificado)."""
        issues = []
        passed = True
        
        if self.wcag_level in ['AA', 'AAA']:
            style_blocks = re.findall(r'<style[^>]*>([^<]+)</style>', html, re.IGNORECASE | re.DOTALL)
            
            contrast_pattern = re.compile(r'color:\s*(#[0-9a-fA-F]{3,6}|rgb\([^)]+\))', re.IGNORECASE)
            bg_pattern = re.compile(r'background(?:-color)?:\s*(#[0-9a-fA-F]{3,6}|rgb\([^)]+\)|transparent)', re.IGNORECASE)
            
            for block in style_blocks:
                if 'color:' in block:
                    has_color_issue = True
            
            issues.append(A11yIssue(
                code="CONTRAST_REQUIRES_MANUAL",
                element="styles",
                message="Automatic color contrast check requires full CSS analysis",
                wcag_criterion="1.4.3 Contrast (Minimum)",
                severity="info",
                suggestion="Use browser DevTools or online contrast checker to verify color combinations"
            ))
        
        return {'passed': passed, 'issues': issues}
    
    def _check_semantic_structure(self, html: str) -> Dict:
        """Verifica estructura semántica correcta."""
        issues = []
        passed = True
        
        has_header = '<header' in html.lower()
        has_nav = '<nav' in html.lower()
        has_main = '<main' in html.lower() or '<article' in html.lower()
        has_footer = '<footer' in html.lower()
        
        if not has_header:
            issues.append(A11yIssue(
                code="SEMANTIC_HEADER_MISSING",
                element="header",
                message="No <header> element found",
                wcag_criterion="1.3.1 Info and Relationships",
                severity="info",
                suggestion="Use semantic <header> element for page header"
            ))
        
        if not has_nav:
            issues.append(A11yIssue(
                code="SEMANTIC_NAV_MISSING",
                element="nav",
                message="No <nav> element found",
                wcag_criterion="1.3.1 Info and Relationships",
                severity="info",
                suggestion="Use <nav> element for navigation sections"
            ))
        
        if not has_main:
            issues.append(A11yIssue(
                code="SEMANTIC_MAIN_MISSING",
                element="main",
                message="No <main> or <article> element found",
                wcag_criterion="1.3.1 Info and Relationships",
                severity="info",
                suggestion="Use <main> element for main content"
            ))
        
        return {'passed': passed, 'issues': issues}
    
    def _check_aria(self, html: str) -> Dict:
        """Verifica uso correcto de ARIA."""
        issues = []
        passed = True
        
        aria_live = re.findall(r'aria-live=["\']([^"\']+)["\']', html, re.IGNORECASE)
        
        for live_region in aria_live:
            if live_region.lower() not in ['polite', 'assertive']:
                issues.append(A11yIssue(
                    code="ARIA_INVALID_LIVE",
                    element="aria-live",
                    message=f"Invalid aria-live value: {live_region}",
                    wcag_criterion="4.1.3 Status Messages",
                    severity="warning",
                    suggestion="Use 'polite' or 'assertive' for aria-live"
                ))
                passed = False
        
        return {'passed': passed, 'issues': issues}
    
    def _detect_language(self, html: str) -> LanguageInfo:
        """Detecta el idioma del contenido."""
        lang_info = LanguageInfo(
            primary_language=LanguageCode.UNKNOWN,
            confidence=0.0
        )
        
        html_tag = re.search(r'<html[^>]*lang=["\']([^"\']+)["\']', html, re.IGNORECASE)
        if html_tag:
            lang_info.html_lang_attribute = html_tag.group(1)
            lang_info.primary_language = self._parse_language_code(html_tag.group(1))
        
        meta_lang = re.search(
            r'<meta\s+http-equiv=["\']content-language["\']\s+content=["\']([^"\']+)["\']',
            html, re.IGNORECASE
        )
        if meta_lang:
            lang_info.content_language = meta_lang.group(1)
        
        text_content = self._extract_text_content(html)
        detected = self._analyze_text_language(text_content)
        
        if detected:
            lang_info.detected_languages = detected
            if detected:
                lang_info.primary_language = detected[0][0]
                lang_info.confidence = detected[0][1]
        
        if lang_info.html_lang_attribute:
            parts = lang_info.html_lang_attribute.split('-')
            if len(parts) > 1:
                lang_info.region = parts[1].upper()
            lang_info.locale = lang_info.html_lang_attribute.replace('-', '_')
        
        return lang_info
    
    def _extract_text_content(self, html: str) -> str:
        """Extrae texto del HTML."""
        text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r'<[^>]+>', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _analyze_text_language(self, text: str) -> List[Tuple[LanguageCode, float]]:
        """Analiza el idioma del texto usando patrones."""
        if not text or len(text) < 50:
            return []
        
        patterns = {
            LanguageCode.EN: [
                r'the|and|is|are|in|to|of|for|that|with|as|on|be|this|have|it|not|or|but|by',
                r'ing|ed|ly|tion|ment|ness|able|ible'
            ],
            LanguageCode.ES: [
                r'el|la|los|las|un|una|de|en|que|es|por|con|para|como|pero|porque|cuando|donde',
                r'ción|dad|idad|mente|able|ible'
            ],
            LanguageCode.FR: [
                r'le|la|les|un|une|de|du|des|en|que|qui|est|avec|pour|dans|sur|pas|plus',
                r'tion|ment|age|ure|ité'
            ],
            LanguageCode.DE: [
                r'der|die|das|ein|eine|und|ist|von|mit|für|auf|im|zu|als|nicht|auch|bei|an',
                r'ung|heit|keit|nis|lich'
            ],
            LanguageCode.PT: [
                r'o|a|os|as|um|uma|de|em|que|é|com|para|por|mais|como|mas|ou|porque',
                r'ção|dade|idade|mente|ável|ível'
            ],
        }
        
        results = []
        for lang, (common_words, suffixes) in patterns.items():
            word_matches = 0
            for pattern in common_words:
                word_matches += len(re.findall(pattern, text.lower()))
            
            if word_matches > 5:
                confidence = min(word_matches / 50, 1.0)
                results.append((lang, confidence))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:3]
    
    def _parse_language_code(self, code: str) -> LanguageCode:
        """Convierte código ISO a LanguageCode enum."""
        code = code.split('-')[0].lower()
        
        try:
            return LanguageCode(code)
        except ValueError:
            return LanguageCode.UNKNOWN
    
    def _check_language_preference(self, lang_info: LanguageInfo, issues: List[str]) -> bool:
        """Verifica si el idioma coincide con preferencias."""
        if lang_info.primary_language in self.languages_preferred:
            return True
        
        if lang_info.primary_language == LanguageCode.UNKNOWN:
            issues.append("Could not determine content language")
            return False
        
        issues.append(
            f"Content language ({lang_info.primary_language.value}) does not match "
            f"preferred languages: {[l.value for l in self.languages_preferred]}"
        )
        return False
    
    def _calculate_a11y_score(self, result: A11yResult) -> float:
        """Calcula puntuación de accesibilidad."""
        if result.total_checks == 0:
            return 0.0
        
        check_score = (result.passed_checks / result.total_checks) * 60
        
        issue_penalty = sum(
            10 if issue.severity == 'critical' else 5 if issue.severity == 'warning' else 2
            for issue in result.issues
        )
        
        score = max(0, check_score + 40 - min(issue_penalty, 40))
        return round(score, 2)
    
    def _determine_a11y_level(self, score: float) -> AccessibilityLevel:
        """Determina nivel de accesibilidad según puntuación."""
        if score >= 90:
            return AccessibilityLevel.EXCELLENT
        elif score >= 75:
            return AccessibilityLevel.GOOD
        elif score >= 50:
            return AccessibilityLevel.FAIR
        elif score >= 25:
            return AccessibilityLevel.POOR
        else:
            return AccessibilityLevel.FAIL
    
    def _generate_a11y_recommendations(self, issues: List[A11yIssue]) -> List[str]:
        """Genera recomendaciones basadas en issues."""
        recommendations = []
        
        critical_codes = set(issue.code for issue in issues if issue.severity == 'critical')
        
        if 'IMG_MISSING_ALT' in critical_codes:
            recommendations.append("Add alt attributes to all images")
        if 'INPUT_MISSING_LABEL' in critical_codes:
            recommendations.append("Add labels or aria-labels to all form inputs")
        if 'HTML_LANG_MISSING' in critical_codes:
            recommendations.append("Add lang attribute to html element")
        
        for issue in issues:
            if issue.suggestion and issue.severity != 'info':
                recommendations.append(f"{issue.element}: {issue.suggestion}")
        
        return list(dict.fromkeys(recommendations))[:10]
    
    def _get_timestamp(self) -> str:
        """Obtiene timestamp actual ISO."""
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()
    
    def quick_check(self, html_content: str) -> Dict:
        """Verificación rápida de accesibilidad."""
        result = self._check_accessibility(html_content, "")
        return {
            'score': result.score,
            'level': result.level.value,
            'critical_issues': result.critical_issues,
            'total_issues': len(result.issues)
        }


def create_a11y_checker(
    wcag_level: str = "AA",
    languages_preferred: Optional[List[LanguageCode]] = None
) -> AccessibilityLanguageChecker:
    """Factory function para crear instancias del checker."""
    return AccessibilityLanguageChecker(
        wcag_level=wcag_level,
        languages_preferred=languages_preferred
    )