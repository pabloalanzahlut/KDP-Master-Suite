"""
Page Title Extractor - Módulo 47 de URL Intelligence
==================================================
Extrae y analiza el título de página (title tag) de documentos HTML.
"https://ejemplo.com" → {"title": "Ejemplo de Página", "length": 22, "has_keywords": true}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class TitleStatus(Enum):
    """Estados del título de página."""
    EXCELLENT = "excellent"     # Título óptimo para SEO y UX
    GOOD = "good"               # Título bueno pero mejorable
    FAIR = "fair"               # Título aceptable pero con problemas
    POOR = "poor"               # Título problemático
    MISSING = "missing"         # Título ausente
    EMPTY = "empty"             # Título vacío pero presente


@dataclass
class TitleAnalysisResult:
    """Resultado del análisis del título de página."""
    url: str
    title: Optional[str]
    status: TitleStatus
    length: int  # Número de caracteres
    word_count: int  # Número de palabras
    has_keywords: bool  # Si contiene palabras clave significativas
    is_brand_prefix: bool  # Si termina con nombre de marca
    is_brand_suffix: bool  # Si comienza con nombre de marca
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)  # Sugerencias de mejora
    pixel_width_estimate: int = 0  # Estimación de ancho en píxeles (para SERP)


class PageTitleExtractor:
    """
    Extractor y analizador de título de página.
    Extrae el elemento <title> de HTML y evalúa su calidad para SEO y experiencia de usuario.
    """

    def __init__(self):
        # Palabras comunes que no añaden mucho valor (stop words básicas)
        self.stop_words = {
            'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'y', 'o', 'pero',
            'porque', 'para', 'con', 'sin', 'sobre', 'under', 'between', 'through',
            'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down',
            'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then',
            'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any',
            'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no',
            'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'can',
            'will', 'just', 'don', 'should', 'now', 'd', 'll', 'm', 'o', 're', 've',
            'wen', 'ain', 'aren', 'couldn', 'didn', 'doesn', 'hadn', 'hasn', 'haven',
            'isn', 'ma', 'mightn', 'mustn', 'needn', 'shan', 'shouldn', 'wasn',
            'weren', 'won', 'wouldn', 'the', 'a', 'an', 'and', 'or', 'but', 'because',
            'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against',
            'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below',
            'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under',
            'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why',
            'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some',
            'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too',
            'very', 's', 't', 'can', 'will', 'just', 'don', 'should', 'now'
        }
        
        # Marcas comunes para detección de branding en títulos
        self.common_brands = {
            'youtube', 'google', 'facebook', 'twitter', 'instagram', 'linkedin',
            'amazon', 'netflix', 'spotify', 'apple', 'microsoft', 'adobe', 'github',
            'stackoverflow', 'reddit', 'pinterest', 'tumblr', 'flickr', 'vimeo',
            'dribbble', 'behance', 'medium', 'wordpress', 'blogger', 'wix', 'squarespace'
        }

    def extract_and_analyze_title(self, html_content: str, url: str = "") -> TitleAnalysisResult:
        """
        Extrae y analiza el título de página desde contenido HTML.

        Args:
            html_content: Contenido HTML de la página
            url: URL original (para contexto)

        Returns:
            TitleAnalysisResult con el análisis completo
        """
        # Extraer el título del HTML
        title = self._extract_title_from_html(html_content)
        
        # Analizar el título extraído
        return self._analyze_title(title, url)

    def _extract_title_from_html(self, html_content: str) -> Optional[str]:
        """
        Extrae el contenido del elemento <title> de HTML.

        Args:
            html_content: Contenido HTML de la página

        Returns:
            Contenido del título o None si no se encuentra
        """
        # Buscar patrón <title>...</title> (case insensitive)
        title_match = re.search(r'<title[^>]*>\s*(.*?)\s*</title>', html_content, re.IGNORECASE | re.DOTALL)
        
        if title_match:
            title = title_match.group(1).strip()
            # Limpiar entidades HTML básicas
            title = self._decode_html_entities(title)
            return title if title else None
        
        return None

    def _decode_html_entities(self, text: str) -> str:
        """
        Decodifica entidades HTML básicas.

        Args:
            text: Texto con entidades HTML

        Returns:
            Texto con entidades decodificadas
        """
        # Entidades HTML comunes
        html_entities = {
            '&amp;': '&',
            '&lt;': '<',
            '&gt;': '>',
            '&quot;': '"',
            '&#39;': "'",
            '&nbsp;': ' ',
            '&agrave;': 'à', '&aacute;': 'á', '&acirc;': 'â', '&atilde;': 'ã', '&auml;': 'ä', '&aring;': 'å',
            '&egrave;': 'è', '&eacute;': 'é', '&ecirc;': 'ê', '&euml;': 'ë',
            '&igrave;': 'ì', '&iacute;': 'í', '&icirc;': 'î', '&iuml;': 'ï',
            '&ograve;': 'ò', '&oacute;': 'ó', '&ocirc;': 'ô', '&otilde;': 'õ', '&ouml;': 'ö',
            '&ugrave;': 'ù', '&uacute;': 'ú', '&ucirc;': 'û', '&uuml;': 'ü',
            '&ccedil;': 'ç',
            '&ntilde;': 'ñ',
            '&iquest;': '¿',
            '&iexcl;': '¡'
        }
        
        result = text
        for entity, char in html_entities.items():
            result = result.replace(entity, char)
        
        return result

    def _analyze_title(self, title: Optional[str], url: str = "") -> TitleAnalysisResult:
        """
        Analiza un título de página extraído.

        Args:
            title: Título extraído (puede ser None)
            url: URL original (para contexto)

        Returns:
            TitleAnalysisResult con el análisis
        """
        if title is None:
            return TitleAnalysisResult(
                url=url,
                title=None,
                status=TitleStatus.MISSING,
                length=0,
                word_count=0,
                has_keywords=False,
                is_brand_prefix=False,
                is_brand_suffix=False,
                issues=["No se encontró elemento <title> en el HTML"],
                recommendations=[
                    "Agregar un elemento <title> descriptivo a la página",
                    "El título debe ser único y descriptivo del contenido de la página"
                ],
                suggestions=["Título descriptivo de la página"]
            )
        
        if not title.strip():
            return TitleAnalysisResult(
                url=url,
                title="",
                status=TitleStatus.EMPTY,
                length=0,
                word_count=0,
                has_keywords=False,
                is_brand_prefix=False,
                is_brand_suffix=False,
                issues=["Elemento <title> encontrado pero está vacío"],
                recommendations=[
                    "Proporcionar un título descriptivo dentro del elemento <title>",
                    "Evitar títulos vacíos o solo con espacios en blanco"
                ],
                suggestions=["Título descriptivo de la página"]
            )
        
        # Análisis del título no vacío
        clean_title = title.strip()
        length = len(clean_title)
        words = re.findall(r'\b\w+\b', clean_title.lower())
        word_count = len(words)
        
        # Filtrar stop words para análisis de palabras clave
        meaningful_words = [w for w in words if w not in self.stop_words and len(w) > 2]
        has_keywords = len(meaningful_words) > 0
        
        # Detectar branding
        title_lower = clean_title.lower()
        is_brand_prefix = any(title_lower.startswith(brand) for brand in self.common_brands)
        is_brand_suffix = any(title_lower.endswith(brand) for brand in self.common_brands)
        
        # Estimar ancho en píxeles (aproximación para SERP de Google)
        # Cada letra aproximadamente 7.5px, pero varía mucho por fuente
        pixel_width_estimate = int(length * 7.5)
        
        # Determinar estado basado en mejores prácticas de SEO y UX
        status, issues, recommendations, suggestions = self._evaluate_title_quality(
            length, word_count, has_keywords, is_brand_prefix, is_brand_suffix, clean_title
        )
        
        return TitleAnalysisResult(
            url=url,
            title=clean_title,
            status=status,
            length=length,
            word_count=word_count,
            has_keywords=has_keywords,
            is_brand_prefix=is_brand_prefix,
            is_brand_suffix=is_brand_suffix,
            issues=issues,
            recommendations=recommendations,
            suggestions=suggestions,
            pixel_width_estimate=pixel_width_estimate
        )

    def _evaluate_title_quality(self, length: int, word_count: int, has_keywords: bool,
                               is_brand_prefix: bool, is_brand_suffix: bool, title: str) -> tuple[TitleStatus, List[str], List[str], List[str]]:
        """
        Evalúa la calidad del título basado en mejores prácticas de SEO y UX.

        Args:
            length: Longitud en caracteres
            word_count: Número de palabras
            has_keywords: Si contiene palabras clave significativas
            is_brand_prefix: Si comienza con marca
            is_brand_suffix: Si termina con marca
            title: Título completo

        Returns:
            Tupla de (status, issues, recommendations, suggestions)
        """
        issues = []
        recommendations = []
        suggestions = []
        
        # Evaluar longitud (recomendaciones de Google: ~50-60 caracteres para evitar truncamiento en SERP)
        if length == 0:
            status = TitleStatus.EMPTY
        elif length < 10:
            status = TitleStatus.POOR
            issues.append(f"Título demasiado corto ({length} caracteres)")
            recommendations.append("Agregar más información descriptiva al título")
            suggestions.append("Título más descriptivo y detallado")
        elif length > 60:
            status = TitleStatus.POOR if length > 70 else TitleStatus.FAIR
            issues.append(f"Título demasiado largo ({length} caracteres) - puede truncarse en resultados de búsqueda")
            recommendations.append("Acortar el título a menos de 60 caracteres para evitar truncamiento en SERP")
            if length > 70:
                suggestions.append("Título conciso bajo 60 caracteres")
            else:
                suggestions.append("Título ligeramente más corto sería ideal")
        elif 10 <= length <= 60:
            # Longitud buena, evaluar otros factores
            if word_count >= 3 and has_keywords:
                status = TitleStatus.EXCELLENT
                if length > 50:
                    suggestions.append("Considerar acortar ligeramente para mejor visualización en SERP")
            elif word_count >= 2:
                status = TitleStatus.GOOD
                if not has_keywords:
                    issues.append("Título carece de palabras clave significativas")
                    recommendations.append("Incluir palabras clave relevantes al contenido")
                    suggestions.append("Título con palabras clave específicas del tema")
            else:
                status = TitleStatus.FAIR
                issues.append("Título muy breve o falta de contenido descriptivo")
                recommendations.append("Agregar más información descriptiva y palabras clave")
                suggestions.append("Título más descriptivo con contexto")
        else:
            # Esto no debería ocurrir dada la lógica anterior, pero por seguridad
            status = TitleStatus.FAIR
        
        # Evaluaciones adicionales independientes de la longitud
        
        # Verificar uso de separadores
        if ' - ' in title or ' | ' in title or ' : ' in title:
            # Bueno, está usando separadores comunes
            pass
        elif '-' in title or '|' in title or ':' in title:
            # Está usando separadores pero sin espacios
            recommendations.append("Considerar agregar espacios alrededor de separadores para mejor legibilidad")
        
        # Verificar branding
        if is_brand_prefix and is_brand_suffix:
            # Marca tanto al principio como al final - redundante
            recommendations.append("Evitar repetir la marca tanto al principio como al final del título")
        elif is_brand_prefix or is_brand_suffix:
            # Marca en una posición - aceptable
            if length > 50:
                recommendations.append("Considerar colocar la marca al final para priorizar el contenido principal")
        # Si no hay marca detectada, no es necesariamente un problema
        
        # Verificar mayúsculas excesivas
        if title.isupper() and length > 10:
            issues.append("Título en mayúsculas excesivas reduce legibilidad")
            recommendations.append("Usar mayúsculas y minúsculas normales (title case) para mejor legibilidad")
            suggestions.append("Título en formato de título (Title Case)")
        
        # Verificar signos de puntuación al final
        if title.endswith(('.', '!', '?')):
            # Esto es generalmente bueno
            pass
        
        # Verificar repetitividad
        words_lower = [w.lower() for w in re.findall(r'\b\w+\b', title)]
        if len(words_lower) != len(set(words_lower)) and len(words_lower) > 3:
            # Hay palabras repetidas
            repeated = [w for w in set(words_lower) if words_lower.count(w) > 1]
            if len(repeated) > 0:
                issues.append(f"Título contiene palabras repetidas: {', '.join(repeated)}")
                recommendations.append("Eliminar palabras repetidas para mejorar concisión")
        
        # Sugerir título mejorado si hay varios issues
        if len(issues) >= 2 and status in [TitleStatus.POOR, TitleStatus.FAIR]:
            # Generar una sugerencia basada en el título original
            suggestions = self._generate_improved_title_suggestion(title, word_count, has_keywords)
        
        return status, issues, recommendations, suggestions

    def _generate_improved_title_suggestion(self, original_title: str, word_count: int, has_keywords: bool) -> List[str]:
        """
        Genera sugerencias de título mejorado basado en el análisis.

        Args:
            original_title: Título original
            word_count: Número de palabras
            has_keywords: Si contiene palabras clave significativas

        Returns:
            Lista de sugerencias de título mejorado
        """
        suggestions = []
        
        # Sugerencia básica: hacer más descriptivo
        if word_count < 3:
            suggestions.append("Título más descriptivo con contexto específico")
        elif not has_keywords:
            suggestions.append("Título con palabras clave relevantes del contenido")
        else:
            suggestions.append("Título conciso y descriptivo bajo 60 caracteres")
        
        # Sugerir formato común
        suggestions.append("Formato: [Contenido Principal] - [Marca o Sección]")
        suggestions.append("Ejemplo: 'Guía de YouTube para Principiantes - Canal Educativo'")
        
        return suggestions[:3]  # Limitar a 3 sugerencias


def create_page_title_extractor() -> PageTitleExtractor:
    """Factory function."""
    return PageTitleExtractor()