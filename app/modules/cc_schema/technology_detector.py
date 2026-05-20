"""
Technology Stack Detector - Módulo 46 de URL Intelligence
=====================================================
Detecta tecnologías utilizadas en sitios web analizando headers, HTML, y JavaScript.
"https://ejemplo.com" → {"cms": "WordPress", "framework": "Laravel", "language": "PHP", "web_server": "Nginx"}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
import json
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class TechnologyCategory(Enum):
    """Categorías de tecnología."""
    WEB_SERVER = "web_server"
    CMS = "cms"
    FRAMEWORK = "framework"
    PROGRAMMING_LANGUAGE = "programming_language"
    DATABASE = "database"
    CDN = "cdn"
    JAVASCRIPT_LIBRARY = "javascript_library"
    WEB_SERVER_SECURITY = "web_server_security"


@dataclass
class TechnologyInfo:
    """Información sobre una tecnología detectada."""
    name: str
    category: TechnologyCategory
    version: Optional[str] = None
    confidence: float = 0.0  # 0.0 to 1.0
    evidence: List[str] = field(default_factory=list)  # Qué se usó para detectarla


@dataclass
class TechnologyStackResult:
    """Resultado de la detección de pila de tecnologías."""
    url: str
    technologies: List[TechnologyInfo] = field(default_factory=list)
    web_server: Optional[TechnologyInfo] = None
    cms: Optional[TechnologyInfo] = None
    framework: Optional[TechnologyInfo] = None
    programming_language: Optional[TechnologyInfo] = None
    database: Optional[TechnologyInfo] = None
    cdn: Optional[TechnologyInfo] = None
    javascript_libraries: List[TechnologyInfo] = field(default_factory=list)
    confidence_overall: float = 0.0  # Confianza promedio de todas las detecciones
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class TechnologyStackDetector:
    """
    Detector de pila de tecnologías.
    Identifica las tecnologías utilizadas en un sitio web analizando
    headers HTML, JavaScript y otras señales.
    """

    def __init__(self):
        # Patrones para detectar tecnologías en diferentes fuentes
        self.detection_patterns = {
            # Web Servers
            'nginx': {
                'category': TechnologyCategory.WEB_SERVER,
                'headers': {
                    'server': r'nginx/(\d+\.\d+\.\d+)',
                    'via': r'nginx'
                },
                'html': [],
                'confidence': 0.9
            },
            'apache': {
                'category': TechnologyCategory.WEB_SERVER,
                'headers': {
                    'server': r'Apache/(\d+\.\d+\.\d+)',
                },
                'html': [],
                'confidence': 0.9
            },
            'iis': {
                'category': TechnologyCategory.WEB_SERVER,
                'headers': {
                    'server': r'Microsoft-IIS/(\d+\.\d+)',
                },
                'html': [],
                'confidence': 0.9
            },
            'cloudflare': {
                'category': TechnologyCategory.WEB_SERVER_SECURITY,
                'headers': {
                    'server': r'cloudflare',
                    'cf-ray': r'.+',
                    'cf-cache-status': r'.+'
                },
                'html': [],
                'confidence': 0.8
            },
            
            # CMS
            'wordpress': {
                'category': TechnologyCategory.CMS,
                'headers': {
                    'x-powered-by': r'PHP/.+',
                    'x-generator': r'WordPress/(\d+\.\d+\.\d+)'
                },
                'html': [
                    r'wp-content/',
                    r'wp-includes/',
                    r'wordpress',
                    r'wp-json/'
                ],
                'confidence': 0.85
            },
            'joomla': {
                'category': TechnologyCategory.CMS,
                'headers': {
                    'x-generator': r'Joomla!/(\d+\.\d+\.\d+)'
                },
                'html': [
                    r'joomla',
                    r'/components/',
                    r'/modules/',
                    r'/templates/'
                ],
                'confidence': 0.8
            },
            'drupal': {
                'category': TechnologyCategory.CMS,
                'headers': {
                    'x-generator': r'Drupal/(\d+\.\d+\.\d+)'
                },
                'html': [
                    r'drupal',
                    r'/sites/default/',
                    r'/misc/drupal.js',
                    r'X-Generator: Drupal'
                ],
                'confidence': 0.8
            },
            
            # Frameworks
            'laravel': {
                'category': TechnologyCategory.FRAMEWORK,
                'headers': {
                    'x-powered-by': r'PHP/.+',
                    'set-cookie': r'laravel_session|laravel_token'
                },
                'html': [
                    r'laravel',
                    r'/vendor/laravel/',
                    r'csrf-token'
                ],
                'confidence': 0.8
            },
            'django': {
                'category': TechnologyCategory.FRAMEWORK,
                'headers': {
                    'x-framework': r'Django',
                    'set-cookie': r'csrftoken|sessionid'
                },
                'html': [
                    r'csrfmiddlewaretoken',
                    r'/static/admin/',
                    r'django'
                ],
                'confidence': 0.8
            },
            'express': {
                'category': TechnologyCategory.FRAMEWORK,
                'headers': {
                    'x-powered-by': r'Express',
                },
                'html': [
                    r'express',
                    r'/socket.io/'
                ],
                'confidence': 0.7
            },
            
            # Programming Languages
            'php': {
                'category': TechnologyCategory.PROGRAMMING_LANGUAGE,
                'headers': {
                    'x-powered-by': r'PHP/(\d+\.\d+\.\d+)',
                },
                'html': [
                    r'\.php',
                    r'php/',
                    r'<?php'
                ],
                'confidence': 0.85
            },
            'ruby': {
                'category': TechnologyCategory.PROGRAMMING_LANGUAGE,
                'headers': {
                    'x-powered-by': r'PHP/.+',  # Sometimes misreported
                },
                'html': [
                    r'/assets/',
                    r'turbo-track',
                    r'data-turbo-track'
                ],
                'confidence': 0.6
            },
            'nodejs': {
                'category': TechnologyCategory.PROGRAMMING_LANGUAGE,
                'headers': {
                    'x-powered-by': r'Express',
                },
                'html': [],
                'confidence': 0.6
            },
            
            # JavaScript Libraries (detectadas en HTML)
            'jquery': {
                'category': TechnologyCategory.JAVASCRIPT_LIBRARY,
                'headers': {},
                'html': [
                    r'jquery[_-](\d+\.\d+\.\d+)\.js',
                    r'jquery\.min\.js',
                    r'jQuery'
                ],
                'confidence': 0.9
            },
            'bootstrap': {
                'category': TechnologyCategory.JAVASCRIPT_LIBRARY,
                'headers': {},
                'html': [
                    r'bootstrap[_-](\d+\.\d+\.\d+)\.js',
                    r'bootstrap\.min\.js',
                    r'bootstrap'
                ],
                'confidence': 0.9
            },
            'react': {
                'category': TechnologyCategory.JAVASCRIPT_LIBRARY,
                'headers': {},
                'html': [
                    r'react[.-](\d+\.\d+\.\d+)\.js',
                    r'react-dom',
                    r'data-reactroot',
                    r'__REACT_DEVTOOLS_GLOBAL_HOOK__'
                ],
                'confidence': 0.8
            },
            'vue': {
                'category': TechnologyCategory.JAVASCRIPT_LIBRARY,
                'headers': {},
                'html': [
                    r'vue[.-](\d+\.\d+\.\d+)\.js',
                    r'v-bind:',
                    r'v-model',
                    r'__VUE__'
                ],
                'confidence': 0.8
            },
            'angular': {
                'category': TechnologyCategory.JAVASCRIPT_LIBRARY,
                'headers': {},
                'html': [
                    r'angular[.-](\d+\.\d+\.\d+)\.js',
                    r'ng-version',
                    r'ng-app',
                    r'ng-controller'
                ],
                'confidence': 0.8
            },
            
            # CDNs
            'cloudflare_cdn': {
                'category': TechnologyCategory.CDN,
                'headers': {
                    'cf-cache-status': r'.+',
                    'cf-ray': r'.+'
                },
                'html': [
                    r'cdnjs\.cloudflare\.com',
                    r'ajax\.cloudflare\.com'
                ],
                'confidence': 0.8
            },
            'google_cdn': {
                'category': TechnologyCategory.CDN,
                'headers': {},
                'html': [
                    r'ajax\.googleapis\.com',
                    r'fonts\.googleapis\.com',
                    r'www\.googletagmanager\.com'
                ],
                'confidence': 0.8
            },
            'jsdelivr': {
                'category': TechnologyCategory.CDN,
                'headers': {},
                'html': [
                    r'cdn\.jsdelivr\.net'
                ],
                'confidence': 0.9
            }
        }

    def detect_technology_stack(self, headers: dict, html_content: str = "", url: str = "") -> TechnologyStackResult:
        """
        Detecta la pila de tecnologías utilizada en un sitio web.

        Args:
            headers: Diccionario de encabezados HTTP
            html_content: Contenido HTML de la página (opcional)
            url: URL original (para contexto)

        Returns:
            TechnologyStackResult con las tecnologías detectadas
        """
        # Normalizar claves de encabezados a minúsculas para búsqueda
        normalized_headers = {k.lower(): v for k, v in headers.items()}
        
        detected_technologies = []
        
        # Detectar tecnologías basadas en headers
        for tech_name, patterns in self.detection_patterns.items():
            confidence = self._detect_from_headers(tech_name, patterns, normalized_headers)
            if confidence > 0:
                # Extraer versión si está disponible
                version = self._extract_version_from_headers(tech_name, patterns, normalized_headers)
                evidence = [f"Header: {k}={v}" for k, v in normalized_headers.items() 
                           if any(pattern in k for pattern in patterns.get('headers', {}).keys())]
                
                tech_info = TechnologyInfo(
                    name=tech_name,
                    category=patterns['category'],
                    version=version,
                    confidence=confidence,
                    evidence=evidence
                )
                detected_technologies.append(tech_info)
        
        # Detectar tecnologías basadas en HTML (si se proporciona)
        if html_content:
            for tech_name, patterns in self.detection_patterns.items():
                # Evitar duplicados si ya fue detectada por headers
                if any(tech.name == tech_name for tech in detected_technologies):
                    continue
                    
                confidence = self._detect_from_html(tech_name, patterns, html_content)
                if confidence > 0:
                    # Extraer versión si está disponible
                    version = self._extract_version_from_html(tech_name, patterns, html_content)
                    evidence = [f"HTML pattern match"]
                    
                    tech_info = TechnologyInfo(
                        name=tech_name,
                        category=patterns['category'],
                        version=version,
                        confidence=confidence,
                        evidence=evidence
                    )
                    detected_technologies.append(tech_info)
        
        # Organizar tecnologías por categoría
        organized = self._organize_technologies_by_category(detected_technologies)
        
        # Calcular confianza overall
        confidence_overall = sum(t.confidence for t in detected_technologies) / len(detected_technologies) if detected_technologies else 0.0
        
        # Generar issues y recommendations
        issues, recommendations = self._generate_feedback(detected_technologies, organized)
        
        return TechnologyStackResult(
            url=url,
            technologies=detected_technologies,
            web_server=organized.get('web_server'),
            cms=organized.get('cms'),
            framework=organized.get('framework'),
            programming_language=organized.get('programming_language'),
            database=organized.get('database'),
            cdn=organized.get('cdn'),
            javascript_libraries=organized.get('javascript_libraries', []),
            confidence_overall=confidence_overall,
            issues=issues,
            recommendations=recommendations
        )

    def _detect_from_headers(self, tech_name: str, patterns: Dict[str, Any], headers: dict) -> float:
        """
        Detecta una tecnología basada en headers HTTP.

        Args:
            tech_name: Nombre de la tecnología
            patterns: Patrones de detección para esta tecnología
            headers: Diccionario de encabezados normalizados

        Returns:
            Nivel de confianza (0.0 a 1.0)
        """
        base_confidence = patterns.get('confidence', 0.5)
        header_patterns = patterns.get('headers', {})
        
        if not header_patterns:
            return 0.0
            
        matches = 0
        total_patterns = len(header_patterns)
        
        for header_name, pattern in header_patterns.items():
            if header_name in headers:
                header_value = headers[header_name]
                if re.search(pattern, header_value, re.IGNORECASE):
                    matches += 1
        
        # Confianza basada en proporción de patrones coincidentes
        if total_patterns == 0:
            return 0.0
            
        ratio = matches / total_patterns
        return base_confidence * ratio

    def _extract_version_from_headers(self, tech_name: str, patterns: Dict[str, Any], headers: dict) -> Optional[str]:
        """
        Extrae el número de versión de los headers si está disponible.

        Args:
            tech_name: Nombre de la tecnología
            patterns: Patrones de detección para esta tecnología
            headers: Diccionario de encabezados normalizados

        Returns:
            Versión extraída o None
        """
        header_patterns = patterns.get('headers', {})
        
        for header_name, pattern in header_patterns.items():
            if header_name in headers:
                header_value = headers[header_name]
                # Buscar patrones de versión como (\d+\.\d+\.\d+)
                version_match = re.search(r'(\d+\.\d+\.\d+)', pattern)
                if version_match:
                    # Extraer la versión del valor real del header
                    actual_version_match = re.search(r'(\d+\.\d+\.\d+)', header_value)
                    if actual_version_match:
                        return actual_version_match.group(1)
                else:
                    # Si el patrón no tiene grupo de captura de versión, buscar cualquier versión
                    version_match = re.search(r'(\d+\.\d+\.\d+)', header_value)
                    if version_match:
                        return version_match.group(1)
        
        return None

    def _detect_from_html(self, tech_name: str, patterns: Dict[str, Any], html_content: str) -> float:
        """
        Detecta una tecnología basada en contenido HTML.

        Args:
            tech_name: Nombre de la tecnología
            patterns: Patrones de detección para esta tecnología
            html_content: Contenido HTML de la página

        Returns:
            Nivel de confianza (0.0 a 1.0)
        """
        base_confidence = patterns.get('confidence', 0.5)
        html_patterns = patterns.get('html', [])
        
        if not html_patterns:
            return 0.0
            
        matches = 0
        total_patterns = len(html_patterns)
        
        for pattern in html_patterns:
            if re.search(pattern, html_content, re.IGNORECASE):
                matches += 1
        
        # Confianza basada en proporción de patrones coincidentes
        if total_patterns == 0:
            return 0.0
            
        ratio = matches / total_patterns
        return base_confidence * ratio

    def _extract_version_from_html(self, tech_name: str, patterns: Dict[str, Any], html_content: str) -> Optional[str]:
        """
        Extrae el número de versión del HTML si está disponible.

        Args:
            tech_name: Nombre de la tecnología
            patterns: Patrones de detección para esta tecnología
            html_content: Contenido HTML de la página

        Returns:
            Versión extraída o None
        """
        html_patterns = patterns.get('html', [])
        
        for pattern in html_patterns:
            # Buscar patrones que incluyan grupos de captura de versión
            version_patterns = [
                r'jquery[_-](\d+\.\d+\.\d+)\.js',
                r'bootstrap[_-](\d+\.\d+\.\d+)\.js',
                r'react[.-](\d+\.\d+\.\d+)\.js',
                r'vue[.-](\d+\.\d+\.\d+)\.js',
                r'angular[.-](\d+\.\d+\.\d+)\.js',
                r'wordpress/(\d+\.\d+\.\d+)',
                r'joomla!/(\d+\.\d+\.\d+)',
                r'drupal/(\d+\.\d+\.\d+)',
                r'laravel',
                r'django'
            ]
            
            for version_pattern in version_patterns:
                if pattern == version_pattern:
                    match = re.search(version_pattern, html_content, re.IGNORECASE)
                    if match:
                        return match.group(1)
        
        # Si no encontramos una versión específica, retornar None
        return None

    def _organize_technologies_by_category(self, technologies: List[TechnologyInfo]) -> Dict[str, Any]:
        """
        Organiza las tecnologías detectadas por categoría.

        Args:
            technologies: Lista de tecnologías detectadas

        Returns:
            Diccionario con tecnologías organizadas por categoría
        """
        organized = {
            'web_server': None,
            'cms': None,
            'framework': None,
            'programming_language': None,
            'database': None,
            'cdn': None,
            'javascript_libraries': []
        }
        
        for tech in technologies:
            # Para cada categoría, mantener la tecnología con mayor confianza
            if tech.category == TechnologyCategory.WEB_SERVER:
                if organized['web_server'] is None or tech.confidence > organized['web_server'].confidence:
                    organized['web_server'] = tech
            elif tech.category == TechnologyCategory.CMS:
                if organized['cms'] is None or tech.confidence > organized['cms'].confidence:
                    organized['cms'] = tech
            elif tech.category == TechnologyCategory.FRAMEWORK:
                if organized['framework'] is None or tech.confidence > organized['framework'].confidence:
                    organized['framework'] = tech
            elif tech.category == TechnologyCategory.PROGRAMMING_LANGUAGE:
                if organized['programming_language'] is None or tech.confidence > organized['programming_language'].confidence:
                    organized['programming_language'] = tech
            elif tech.category == TechnologyCategory.CDN:
                if organized['cdn'] is None or tech.confidence > organized['cdn'].confidence:
                    organized['cdn'] = tech
            elif tech.category == TechnologyCategory.JAVASCRIPT_LIBRARY:
                organized['javascript_libraries'].append(tech)
                # Ordenar por confianza (descendente)
                organized['javascript_libraries'].sort(key=lambda x: x.confidence, reverse=True)
        
        return organized

    def _generate_feedback(self, technologies: List[TechnologyInfo], organized: Dict[str, Any]) -> tuple[List[str], List[str]]:
        """
        Genera issues y recommendations basados en la detección de tecnologías.

        Args:
            technologies: Lista de tecnologías detectadas
            organized: Tecnologías organizadas por categoría

        Returns:
            Tupla de (issues, recommendations)
        """
        issues = []
        recommendations = []
        
        if not technologies:
            issues.append("No se pudieron detectar tecnologías específicas")
            recommendations.append("Considerar implementar encabezados más informativos o mejorar la señal HTML")
            return issues, recommendations
        
        # Issues sobre información divulgada
        detailed_techs = [t for t in technologies if t.version is not None]
        if detailed_techs:
            version_info = [f"{t.name} {t.version}" for t in detailed_techs]
            issues.append(f"Se detectaron versiones específicas de tecnologías: {', '.join(version_info)}")
            issues.append("La divulgación de versiones puede facilitar ataques dirigidos contra versiones vulnerables")
        
        # Recommendations basadas en lo detectado
        web_server = organized.get('web_server')
        cms = organized.get('cms')
        framework = organized.get('framework')
        lang = organized.get('programming_language')
        
        if web_server:
            recommendations.append(f"Servidor web detectado: {web_server.name}")
            if web_server.version:
                recommendations.append(f"Mantener actualizado {web_server.name} a la última versión estable")
        
        if cms:
            recommendations.append(f"CMS detectado: {cms.name}")
            if cms.version:
                recommendations.append(f"Mantener actualizado {cms.name} y sus plugins/extensiones")
        
        if framework:
            recommendations.append(f"Framework detectado: {framework.name}")
        
        if lang:
            recommendations.append(f"Lenguaje de programación detectado: {lang.name}")
            if lang.version:
                recommendations.append(f"Mantener actualizado {lang.name} a versiones soportadas")
        
        js_libs = organized.get('javascript_libraries', [])
        if js_libs:
            lib_names = [lib.name for lib in js_libs[:3]]  # Top 3
            recommendations.append(f"Bibliotecas JavaScript detectadas: {', '.join(lib_names)}")
            if len(js_libs) > 3:
                recommendations.append(f"Y {len(js_libs) - 3} más bibliotecas JavaScript")
        
        # Recommendations generales de seguridad
        recommendations.extend([
            "Considerar ocultar o minimizar la divulgación de versiones en headers de servidor",
            "Implementar un WAF (Web Application Firewall) para protección adicional",
            "Mantener todas las tecnologías actualizadas a sus últimas versiones de seguridad",
            "Realizar escaneos de vulnerabilidad periódicos"
        ])
        
        # Limitar recommendations a las más relevantes
        if len(recommendations) > 8:
            recommendations = recommendations[:8]
        
        return issues, recommendations


def create_technology_stack_detector() -> TechnologyStackDetector:
    """Factory function."""
    return TechnologyStackDetector()