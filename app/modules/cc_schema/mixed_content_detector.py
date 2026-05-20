"""
Mixed Content Detector - Módulo 44 de URL Intelligence
=====================================================
Detecta contenido mixto (HTTP en HTTPS) en páginas web que puede comprometer
la seguridad y generar advertencias en navegadores.
"https://ejemplo.com con recursos http://" → {"mixed_content_found": true, "count": 5}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class MixedContentType(Enum):
    """Tipos de contenido mixto."""
    NONE = "none"                     # No hay contenido mixto
    PASSIVE = "passive"               # Contenido mixto pasivo (imágenes, audio, video)
    ACTIVE = "active"                 # Contenido mixto activo (scripts, iframes, AJAX)
    BOTH = "both"                     # Ambos tipos presentes


@dataclass
class MixedContentItem:
    """Elemento individual de contenido mixto encontrado."""
    url: str
    resource_type: str  # script, iframe, img, audio, video, link, etc.
    original_url: str   # URL tal como se encontró en el HTML
    secure_url: str     # Versión HTTPS si se puede convertir
    line_number: Optional[int] = None  # Número de línea en el HTML (si está disponible)


@dataclass
class MixedContentResult:
    """Resultado de la detección de contenido mixto."""
    url: str                           # URL de la página analizada
    page_is_secure: bool               # Si la página principal se carga por HTTPS
    mixed_content_type: MixedContentType
    mixed_content_found: bool
    count: int                         # Número total de recursos mixtos encontrados
    passive_count: int                 # Número de recursos mixtos pasivos
    active_count: int                  # Número de recursos mixtos activos
    items: List[MixedContentItem] = field(default_factory=list)
    security_score: int = 100          # Puntuación de seguridad (0-100, mayor es mejor)
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    can_be_upgraded: bool = False      # Si todos los recursos pueden actualizarse a HTTPS
    upgradable_count: int = 0          # Número de recursos que pueden actualizarse


class MixedContentDetector:
    """
    Detector de contenido mixto (HTTP en HTTPS).
    Identifica recursos inseguros cargados en páginas seguras que pueden
    comprometer la seguridad y la experiencia del usuario.
    """

    def __init__(self):
        # Tipos de recursos que se consideran activos (pueden modificar el DOM)
        self.active_resource_types = {
            'script', 'iframe', 'frame', 'embed', 'object', 'video', 'audio',
            'source', 'track', 'websocket', 'xslt'
        }
        
        # Tipos de recursos que se consideran pasivos (solo se muestran)
        self.passive_resource_types = {
            'img', 'image', 'picture', 'audio', 'video', 'source', 'track',
            'link', 'stylesheet', 'font', 'foreground', 'background'
        }

    def detect_mixed_content(self, html_content: str, page_url: str = "") -> MixedContentResult:
        """
        Detecta contenido mixto en contenido HTML.

        Args:
            html_content: Contenido HTML de la página
            page_url: URL de la página (para determinar si es HTTPS)

        Returns:
            MixedContentResult con el análisis de contenido mixto
        """
        # Determinar si la página es segura
        page_is_secure = page_url.lower().startswith('https://')
        
        # Si la página no es segura, no puede haber contenido mixto (por definición)
        if not page_is_secure:
            return MixedContentResult(
                url=page_url,
                page_is_secure=False,
                mixed_content_type=MixedContentType.NONE,
                mixed_content_found=False,
                count=0,
                passive_count=0,
                active_count=0,
                security_score=100,  # No aplicable pero damos puntuación alta
                issues=["La página no se carga por HTTPS, por lo que el concepto de contenido mixto no aplica"],
                recommendations=[
                    "Primero asegúrese de que la página se cargue por HTTPS",
                    "Luego verifique nuevamente la presencia de contenido mixto"
                ]
            )
        
        # Buscar recursos en el HTML
        items = self._extract_resources_from_html(html_content)
        
        # Clasificar los recursos encontrados
        mixed_items = []
        passive_items = []
        active_items = []
        upgradable_items = []
        
        for item in items:
            if self._is_mixed_content_resource(item.url):
                mixed_items.append(item)
                
                # Clasificar por tipo
                if item.resource_type in self.active_resource_types:
                    active_items.append(item)
                elif item.resource_type in self.passive_resource_types:
                    passive_items.append(item)
                
                # Verificar si se puede actualizar a HTTPS
                if self._can_be_upgraded_to_https(item.url):
                    upgradable_items.append(item)
        
        # Calcular puntuación de seguridad
        security_score = self._calculate_security_score(
            len(mixed_items), len(active_items), len(passive_items)
        )
        
        # Determinar tipo de contenido mixto
        mixed_content_type = self._determine_mixed_content_type(
            len(active_items), len(passive_items)
        )
        
        # Generar issues y recommendations
        issues, recommendations = self._generate_feedback(
            len(mixed_items), len(active_items), len(passive_items), 
            len(upgradable_items), len(items)
        )
        
        return MixedContentResult(
            url=page_url,
            page_is_secure=True,
            mixed_content_type=mixed_content_type,
            mixed_content_found=len(mixed_items) > 0,
            count=len(mixed_items),
            passive_count=len(passive_items),
            active_count=len(active_items),
            items=mixed_items,
            security_score=security_score,
            issues=issues,
            recommendations=recommendations,
            can_be_upgraded=len(upgradable_items) == len(mixed_items) and len(mixed_items) > 0,
            upgradable_count=len(upgradable_items)
        )

    def _extract_resources_from_html(self, html_content: str) -> List[MixedContentItem]:
        """
        Extrae URLs de recursos del contenido HTML.

        Args:
            html_content: Contenido HTML de la página

        Returns:
            Lista de MixedContentItem encontrados
        """
        items = []
        
        # Patrones para encontrar recursos HTML
        patterns = [
            # <script src="http://...">
            (r'<script[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'script'),
            # <iframe src="http://...">
            (r'<iframe[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'iframe'),
            # <frame src="http://...">
            (r'<frame[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'frame'),
            # <embed src="http://...">
            (r'<embed[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'embed'),
            # <object data="http://...">
            (r'<object[^>]*\bdata\s*=\s*["\']([^"\']*)["\'][^>]*>', 'object'),
            # <video src="http://...">
            (r'<video[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'video'),
            # <audio src="http://...">
            (r'<audio[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'audio'),
            # <source src="http://...">
            (r'<source[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'source'),
            # <track src="http://...">
            (r'<track[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'track'),
            # <img src="http://...">
            (r'<img[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'img'),
            # <image src="http://...">
            (r'<image[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'image'),
            # <picture src="http://...">
            (r'<picture[^>]*\bsrc\s*=\s*["\']([^"\']*)["\'][^>]*>', 'picture'),
            # <link href="http://..." rel="stylesheet">
            (r'<link[^>]*\bhref\s*=\s*["\']([^"\']*)["\'][^>]*\brel\s*=\s*["\']stylesheet["\'][^>]*>', 'link'),
            # <link href="http://..." as="font">
            (r'<link[^>]*\bhref\s*=\s*["\']([^"\']*)["\'][^>]*\bas\s*=\s*["\']font["\'][^>]*>', 'font'),
            # <link href="http://..." rel="preload" as="script">
            (r'<link[^>]*\bhref\s*=\s*["\']([^"\']*)["\'][^>]*\brel\s*=\s*["\']preload["\'][^>]*\bas\s*=\s*["\']script["\'][^>]*>', 'link-preload-script'),
        ]
        
        for pattern, resource_type in patterns:
            matches = re.finditer(pattern, html_content, re.IGNORECASE)
            for match in matches:
                url = match.group(1)
                # Intentar obtener número de línea (aproximado)
                line_number = html_content[:match.start()].count('\n') + 1
                
                items.append(MixedContentItem(
                    url=url,
                    resource_type=resource_type,
                    original_url=url,
                    secure_url=self._convert_to_https(url) if url.startswith('http://') else url,
                    line_number=line_number
                ))
        
        # También buscar en atributos style con url()
        style_pattern = r'url\s*\(\s*["\']?([^"\')\s]+)["\']?\s*\)'
        style_matches = re.finditer(style_pattern, html_content, re.IGNORECASE)
        for match in style_matches:
            url = match.group(1)
            # Esto es más complejo de atribuir a un elemento específico, así que lo marcamos como estilo generico
            line_number = html_content[:match.start()].count('\n') + 1
            
            items.append(MixedContentItem(
                url=url,
                resource_type='background',
                original_url=url,
                secure_url=self._convert_to_https(url) if url.startswith('http://') else url,
                line_number=line_number
            ))
        
        return items

    def _is_mixed_content_resource(self, url: str) -> bool:
        """
        Determina si un URL representa contenido mixto (HTTP en página HTTPS).

        Args:
            url: URL del recurso

        Returns:
            True si es contenido mixto (HTTP en contexto HTTPS)
        """
        return url.lower().startswith('http://')

    def _can_be_upgraded_to_https(self, url: str) -> bool:
        """
        Determina si un recurso HTTP puede actualizarse a HTTPS simplemente
        cambiando el esquema.

        Args:
            url: URL del recurso (debe comenzar con http://)

        Returns:
            True si se puede actualizar a HTTPS cambiando solo el esquema
        """
        if not url.lower().startswith('http://'):
            return False
            
        # Para ser actualizable, el dominio debe ser el mismo y el recurso debe existir en HTTPS
        # Como no podemos hacer la petición real aquí, asumimos que si es un dominio común
        # o parece legítimo, podría estar disponible en HTTPS
        https_url = self._convert_to_https(url)
        
        # Dominios que típicamente soportan HTTPS
        common_https_domains = {
            'youtube.com', 'www.youtube.com', 'google.com', 'www.google.com',
            'facebook.com', 'www.facebook.com', 'twitter.com', 'www.twitter.com',
            'instagram.com', 'www.instagram.com', 'amazon.com', 'www.amazon.com',
            'wikipedia.org', 'www.wikipedia.org', 'github.com', 'www.github.com',
            'stackoverflow.com', 'www.stackoverflow.com', 'cdn.jsdelivr.net',
            'cdnjs.cloudflare.com', 'ajax.googleapis.com', 'maxcdn.bootstrapcdn.com'
        }
        
        # Extraer dominio de la URL
        try:
            from urllib.parse import urlparse
            parsed = urlparse(https_url)
            domain = parsed.netloc.lower()
            
            # Quitar www. para comparación
            if domain.startswith('www.'):
                domain = domain[4:]
                
            # Si es un dominio conocido que soporta HTTPS, asumimos que se puede actualizar
            if domain in common_https_domains:
                return True
                
            # Para otros dominios, ser conservadores y asumir que podría funcionar
            # En una implementación real, se haría una prueba real
            return True  # Asumir que se puede actualizar (optimista pero práctico)
        except Exception:
            return False

    def _convert_to_https(self, url: str) -> str:
        """
        Convierte una URL HTTP a HTTPS simplemente cambiando el esquema.

        Args:
            url: URL original (debe comenzar con http://)

        Returns:
            URL con https:// en lugar de http://
        """
        if url.lower().startswith('http://'):
            return 'https://' + url[7:]
        return url

    def _calculate_security_score(self, mixed_count: int, active_count: int, passive_count: int) -> int:
        """
        Calcula una puntuación de seguridad basada en el contenido mixto encontrado.

        Args:
            mixed_count: Número total de recursos mixtos
            active_count: Número de recursos mixtos activos
            passive_count: Número de recursos mixtos pasivos

        Returns:
            Puntuación de seguridad (0-100, mayor es mejor)
        """
        if mixed_count == 0:
            return 100
        
        # Puntuación base
        score = 100
        
        # Penalizaciones más severas por contenido activo (más peligroso)
        score -= active_count * 15  # -15 por cada recurso activo
        score -= passive_count * 5   # -5 por cada recurso pasivo
        
        # Penalización adicional si hay muchos recursos mixtos
        if mixed_count > 10:
            score -= 10
        elif mixed_count > 5:
            score -= 5
            
        # Asegurar que la puntuación esté en rango válido
        return max(0, score)

    def _determine_mixed_content_type(self, active_count: int, passive_count: int) -> MixedContentType:
        """
        Determina el tipo de contenido mixto basado en los conteos.

        Args:
            active_count: Número de recursos activos
            passive_count: Número de recursos pasivos

        Returns:
            Tipo de contenido mixto
        """
        if active_count > 0 and passive_count > 0:
            return MixedContentType.BOTH
        elif active_count > 0:
            return MixedContentType.ACTIVE
        elif passive_count > 0:
            return MixedContentType.PASSIVE
        else:
            return MixedContentType.NONE

    def _generate_feedback(self, mixed_count: int, active_count: int, passive_count: int,
                          upgradable_count: int, total_resources: int) -> tuple[List[str], List[str]]:
        """
        Genera issues y recommendations basados en el análisis.

        Args:
            mixed_count: Número total de recursos mixtos
            active_count: Número de recursos mixtos activos
            passive_count: Número de recursos mixtos pasivos
            upgradable_count: Número de recursos que pueden actualizarse
            total_resources: Número total de recursos encontrados

        Returns:
            Tupla de (issues, recommendations)
        """
        issues = []
        recommendations = []
        
        if mixed_count == 0:
            issues.append("No se detectó contenido mixto")
            recommendations.append("La página está libre de contenido mixto HTTP en contexto HTTPS")
            return issues, recommendations
        
        # Issues basado en el conteo
        if mixed_count > 0:
            issues.append(f"Se encontraron {mixed_count} recursos mixtos (HTTP en página HTTPS)")
            
        if active_count > 0:
            issues.append(f"{active_count} recursos son activos (pueden modificar el DOM y representar riesgo de seguridad significativo)")
            
        if passive_count > 0:
            issues.append(f"{passive_count} recursos son pasivos (solo se muestran, como imágenes o fuentes)")
        
        # Recommendations
        if upgradable_count == mixed_count and mixed_count > 0:
            recommendations.append(f"Todos los {mixed_count} recursos mixtos pueden actualizarse a HTTPS simplemente cambiando http:// a https://")
        elif upgradable_count > 0:
            recommendations.append(f"{upgradable_count} de los {mixed_count} recursos mixtos pueden actualizarse a HTTPS")
            recommendations.append(f"Los restantes {mixed_count - upgradable_count} podrían requerir revisión manual o hospedaje alternativo")
        else:
            recommendations.append("Ninguno de los recursos mixtos parece poder actualizarse fácilmente a HTTPS")
            recommendations.append("Considerar alojar estos recursos en su propio dominio con soporte HTTPS")
        
        # Recommendations específicas por tipo
        if active_count > 0:
            recommendations.append("Priorizar la corrección de recursos activos (scripts, iframes, etc.) ya que representan el mayor riesgo de seguridad")
            
        if passive_count > 0:
            recommendations.append("Los recursos pasivos (imágenes, fuentes) también deben corregirse para evitar advertencias de navegador y mantener la confianza del usuario")
        
        # Recommendations generales
        if mixed_count > 0:
            recommendations.append("Implementar Política de Seguridad de Contenido (CSP) con directiva upgrade-insecure-requests como medida temporal")
            recommendations.append("Realizar esta corrección como parte del proceso de despliegue para evitar regressions")
            recommendations.append("Considerar usar herramientas automatizadas para detectar contenido mixto en el proceso de desarrollo")
        
        return issues, recommendations


def create_mixed_content_detector() -> MixedContentDetector:
    """Factory function."""
    return MixedContentDetector()