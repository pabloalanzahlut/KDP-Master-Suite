"""
Server Header Analyzer - Módulo 45 de URL Intelligence
===================================================
Analiza los encabezados de servidor para identificar tecnologías y versiones
que podrían revelar información sensible para atacantes.
"https://ejemplo.com" → {"server": "Apache/2.4.41", "powered_by": "PHP/7.4.3", "security_risk": "medium"}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ServerRiskLevel(Enum):
    """Niveles de riesgo basados en información revelada por encabezados de servidor."""
    LOW = "low"           # Información mínima o genérica
    MEDIUM = "medium"     # Información estándar que podría ser aprovechada
    HIGH = "high"         # Información detallada que facilita ataques específicos
    CRITICAL = "critical" # Información muy detallada incluyendo versiones vulnerables


@dataclass
class ServerHeaderInfo:
    """Información extraída de encabezados de servidor."""
    server: Optional[str] = None
    powered_by: Optional[str] = None
    x_generator: Optional[str] = None
    via: Optional[str] = None
    x_frame_options: Optional[str] = None
    x_xss_protection: Optional[str] = None
    content_security_policy: Optional[str] = None
    strict_transport_security: Optional[str] = None


@dataclass
class ServerAnalysisResult:
    """Resultado del análisis de encabezados de servidor."""
    url: str
    headers_analyzed: Dict[str, str]
    server_info: ServerHeaderInfo
    risk_level: ServerRiskLevel
    security_score: int  # 0-100, mayor es mejor
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    technology_detected: List[str] = field(default_factory=list)
    version_disclosure: List[str] = field(default_factory=list)


class ServerHeaderAnalyzer:
    """
    Analizador de encabezados de servidor.
    Identifica tecnologías, versiones y configuraciones que podrían
    revelar información sensible a posibles atacantes.
    """

    def __init__(self):
        # Patrones para detectar tecnologías y versiones en headers
        self.tech_patterns = {
            # Servidores web
            'apache': r'Apache/(\d+\.\d+\.\d+)',
            'nginx': r'nginx/(\d+\.\d+\.\d+)',
            'iis': r'Microsoft-IIS/(\d+\.\d+)',
            'cloudflare': r'cloudflare',
            
            # Lenguajes de programación
            'php': r'PHP/(\d+\.\d+\.\d+)',
            'asp.net': r'ASP\.NET',
            'express': r'Express',
            'laravel': r'Laravel',
            'django': r'Django',
            'rails': r'Rails',
            
            # Frameworks y CMS
            'wordpress': r'WordPress/(\d+\.\d+\.\d+)',
            'joomla': r'Joomla!/(\d+\.\d+\.\d+)',
            'drupal': r'Drupal/(\d+\.\d+\.\d+)',
            
            # Otros headers informativos
            'powered_by': r'PHP/(\d+\.\d+\.\d+)|ASP\.NET|Express|Laravel|Django|Rails',
            'generator': r'WordPress/(\d+\.\d+\.\d+)|Joomla!/(\d+\.\d+\.\d+)|Drupal/(\d+\.\d+\.\d+)'
        }
        
        # Versiones conocidas como vulnerables (simplificado para ejemplo)
        self.vulnerable_versions = {
            'apache': ['2.2.0', '2.2.1', '2.2.2', '2.4.0', '2.4.1', '2.4.2', '2.4.3', '2.4.6', '2.4.7', '2.4.8', '2.4.9'],
            'nginx': ['1.0.0', '1.0.1', '1.0.2', '1.0.3', '1.0.4', '1.0.5', '1.0.6', '1.1.0', '1.1.1', '1.1.2', '1.1.3', '1.1.4', '1.1.5', '1.1.6', '1.1.7', '1.1.8', '1.1.9', '1.2.0'],
            'php': ['5.0.0', '5.0.1', '5.0.2', '5.0.3', '5.0.4', '5.0.5', '5.1.0', '5.1.1', '5.1.2', '5.1.3', '5.1.4', '5.1.5', '5.2.0', '5.2.1', '5.2.2', '5.2.3', '5.2.4', '5.2.5', '5.2.6', '5.2.7', '5.2.8', '5.2.9', '5.3.0', '5.3.1', '5.3.2', '5.3.3', '5.3.4', '5.3.5', '5.3.6', '5.3.7', '5.3.8', '5.3.9', '5.4.0', '5.4.1', '5.4.2', '5.4.3', '5.4.4', '5.4.5', '5.4.6', '5.4.7', '5.4.8', '5.4.9', '5.5.0', '5.5.1', '5.5.2', '5.5.3', '5.5.4', '5.5.5', '5.5.6', '5.5.7', '5.5.8', '5.5.9', '5.6.0', '5.6.1', '5.6.2', '5.6.3']
        }

    def analyze_server_headers(self, headers: dict, url: str = "") -> ServerAnalysisResult:
        """
        Analiza los encabezados de servidor para detectar tecnologías y evaluar riesgos.

        Args:
            headers: Diccionario de encabezados HTTP
            url: URL original (para contexto)

        Returns:
            ServerAnalysisResult con el análisis completo
        """
        # Normalizar claves de encabezados a minúsculas para búsqueda
        normalized_headers = {k.lower(): v for k, v in headers.items()}
        
        # Extraer información de headers relevantes
        server_info = ServerHeaderInfo(
            server=normalized_headers.get('server'),
            powered_by=normalized_headers.get('x-powered-by'),
            x_generator=normalized_headers.get('x-generator'),
            via=normalized_headers.get('via'),
            x_frame_options=normalized_headers.get('x-frame-options'),
            x_xss_protection=normalized_headers.get('x-xss-protection'),
            content_security_policy=normalized_headers.get('content-security-policy'),
            strict_transport_security=normalized_headers.get('strict-transport-security')
        )
        
        # Analizar para detectar tecnologías y versiones
        technology_detected = []
        version_disclosure = []
        issues = []
        recommendations = []
        
        # Analizar header Server
        if server_info.server:
            tech_version = self._analyze_server_header(server_info.server)
            if tech_version:
                technology_detected.extend(tech_version['technologies'])
                version_disclosure.extend(tech_version['versions'])
                
                # Verificar si hay versiones vulnerables
                vulns = self._check_vulnerable_versions(tech_version)
                if vulns:
                    issues.extend(vulns)
        
        # Analizar header X-Powered-By
        if server_info.powered_by:
            tech_version = self._analyze_powered_by_header(server_info.powered_by)
            if tech_version:
                technology_detected.extend(tech_version['technologies'])
                version_disclosure.extend(tech_version['versions'])
                
                # Verificar si hay versiones vulnerables
                vulns = self._check_vulnerable_versions(tech_version)
                if vulns:
                    issues.extend(vulns)
        
        # Analizar header X-Generator
        if server_info.x_generator:
            tech_version = self._analyze_generator_header(server_info.x_generator)
            if tech_version:
                technology_detected.extend(tech_version['technologies'])
                version_disclosure.extend(tech_version['versions'])
        
        # Analizar headers de seguridad
        security_headers_analysis = self._analyze_security_headers(server_info)
        issues.extend(security_headers_analysis['issues'])
        recommendations.extend(security_headers_analysis['recommendations'])
        
        # Calcular nivel de riesgo y puntuación de seguridad
        risk_level, security_score = self._calculate_risk_score(
            technology_detected, version_disclosure, issues, server_info
        )
        
        # Generar recomendaciones generales si no hay issues específicos
        if not issues and not recommendations:
            recommendations = self._generate_general_recommendations(server_info)
        
        return ServerAnalysisResult(
            url=url,
            headers_analyzed=normalized_headers,
            server_info=server_info,
            risk_level=risk_level,
            security_score=security_score,
            issues=issues,
            recommendations=recommendations,
            technology_detected=list(set(technology_detected)),  # Eliminar duplicados
            version_disclosure=list(set(version_disclosure))   # Eliminar duplicados
        )

    def _analyze_server_header(self, server_value: str) -> Optional[Dict[str, List[str]]]:
        """
        Analiza el header Server para detectar tecnologías y versiones.

        Args:
            server_value: Valor del header Server

        Returns:
            Diccionario con tecnologías y versiones encontradas
        """
        result = {'technologies': [], 'versions': []}
        
        server_lower = server_value.lower()
        
        # Apache
        apache_match = re.search(r'apache/(\d+\.\d+\.\d+)', server_lower)
        if apache_match:
            result['technologies'].append('Apache')
            result['versions'].append(f"Apache {apache_match.group(1)}")
        
        # Nginx
        nginx_match = re.search(r'nginx/(\d+\.\d+\.\d+)', server_lower)
        if nginx_match:
            result['technologies'].append('Nginx')
            result['versions'].append(f"Nginx {nginx_match.group(1)}")
        
        # IIS
        iis_match = re.search(r'microsoft-iis/(\d+\.\d+)', server_lower)
        if iis_match:
            result['technologies'].append('Microsoft IIS')
            result['versions'].append(f"IIS {iis_match.group(1)}")
        
        # Cloudflare (generalmente no revela versión específica)
        if 'cloudflare' in server_lower:
            result['technologies'].append('Cloudflare')
            
        return result if result['technologies'] else None

    def _analyze_powered_by_header(self, powered_by_value: str) -> Optional[Dict[str, List[str]]]:
        """
        Analiza el header X-Powered-By para detectar tecnologías y versiones.

        Args:
            powered_by_value: Valor del header X-Powered-By

        Returns:
            Diccionario con tecnologías y versiones encontradas
        """
        result = {'technologies': [], 'versions': []}
        
        powered_by_lower = powered_by_value.lower()
        
        # PHP
        php_match = re.search(r'php/(\d+\.\d+\.\d+)', powered_by_lower)
        if php_match:
            result['technologies'].append('PHP')
            result['versions'].append(f"PHP {php_match.group(1)}")
        
        # ASP.NET
        if 'asp.net' in powered_by_lower:
            result['technologies'].append('ASP.NET')
            # Intentar extraer versión si está presente
            version_match = re.search(r'asp\.net/(\d+\.\d+)', powered_by_lower)
            if version_match:
                result['versions'].append(f"ASP.NET {version_match.group(1)}")
            else:
                result['versions'].append("ASP.NET (versión no especificada)")
        
        return result if result['technologies'] else None

    def _analyze_generator_header(self, generator_value: str) -> Optional[Dict[str, List[str]]]:
        """
        Analiza el header X-Generator para detectar tecnologías y versiones.

        Args:
            generator_value: Valor del header X-Generator

        Returns:
            Diccionario con tecnologías y versiones encontradas
        """
        result = {'technologies': [], 'versions': []}
        
        generator_lower = generator_value.lower()
        
        # WordPress
        wp_match = re.search(r'wordpress/(\d+\.\d+\.\d+)', generator_lower)
        if wp_match:
            result['technologies'].append('WordPress')
            result['versions'].append(f"WordPress {wp_match.group(1)}")
        
        # Joomla
        joomla_match = re.search(r'joomla!/(\d+\.\d+\.\d+)', generator_lower)
        if joomla_match:
            result['technologies'].append('Joomla')
            result['versions'].append(f"Joomla {joomla_match.group(1)}")
        
        # Drupal
        drupal_match = re.search(r'drupal/(\d+\.\d+\.\d+)', generator_lower)
        if drupal_match:
            result['technologies'].append('Drupal')
            result['versions'].append(f"Drupal {drupal_match.group(1)}")
        
        return result if result['technologies'] else None

    def _check_vulnerable_versions(self, tech_info: Dict[str, List[str]]) -> List[str]:
        """
        Verifica si alguna de las versiones detectadas es conocida como vulnerable.

        Args:
            tech_info: Diccionario con tecnologías y versiones

        Returns:
            Lista de mensajes de advertencia sobre versiones vulnerables
        """
        issues = []
        versions = tech_info.get('versions', [])
        technologies = tech_info.get('technologies', [])
        
        # Para simplificar, asociamos versiones con tecnologías por posición
        # En una implementación real, esto sería más sofisticado
        for i, version_str in enumerate(versions):
            if i < len(technologies):
                tech_name = technologies[i].lower()
                
                # Normalizar nombre de tecnología para búsqueda
                tech_key = None
                if 'apache' in tech_name:
                    tech_key = 'apache'
                elif 'nginx' in tech_name:
                    tech_key = 'nginx'
                elif 'php' in tech_name or 'php/' in tech_name:
                    tech_key = 'php'
                
                if tech_key and tech_key in self.vulnerable_versions:
                    # Extraer número de versión para comparación
                    version_match = re.search(r'(\d+\.\d+\.\d+)', version_str)
                    if version_match:
                        version_num = version_match.group(1)
                        if version_num in self.vulnerable_versions[tech_key]:
                            issues.append(f"Versión potencialmente vulnerable detectada: {version_str}")
        
        return issues

    def _analyze_security_headers(self, server_info: ServerHeaderInfo) -> Dict[str, List[str]]:
        """
        Analiza los encabezados de seguridad relacionados.

        Args:
            server_info: Información extraída de headers de servidor

        Returns:
            Diccionario con issues y recommendations
        """
        issues = []
        recommendations = []
        
        # X-Frame-Options
        if not server_info.x_frame_options:
            issues.append("Header X-Frame-Options ausente - vulnerable a clickjacking")
            recommendations.append("Implementar X-Frame-Options: DENY o SAMEORIGIN")
        elif server_info.x_frame_options.upper() not in ['DENY', 'SAMEORIGIN']:
            issues.append(f"Valor de X-Frame-Options no recomendado: {server_info.x_frame_options}")
            recommendations.append("Considerar cambiar X-Frame-Options a DENY o SAMEORIGIN")
        
        # X-XSS-Protection
        if not server_info.x_xss_protection:
            issues.append("Header X-XSS-Protection ausente - protección XSS limitada en navegadores antiguos")
            recommendations.append("Implementar X-XSS-Protection: 1; mode=block")
        elif server_info.x_xss_protection != '1; mode=block':
            issues.append(f"Valor de X-XSS-Protection no óptimo: {server_info.x_xss_protection}")
            recommendations.append("Considerar cambiar X-XSS-Protection a 1; mode=block")
        
        return {
            'issues': issues,
            'recommendations': recommendations
        }

    def _calculate_risk_score(self, technologies: List[str], versions: List[str], 
                             issues: List[str], server_info: ServerHeaderInfo) -> tuple[ServerRiskLevel, int]:
        """
        Calcula el nivel de riesgo y puntuación de seguridad.

        Args:
            technologies: Lista de tecnologías detectadas
            versions: Lista de versiones divulgadas
            issues: Lista de problemas encontrados
            server_info: Información de headers de servidor

        Returns:
            Tupla de (ServerRiskLevel, score)
        """
        score = 100  # Comenzar con puntuación perfecta
        
        # Penalizaciones por divulgación de información
        score -= len(technologies) * 5   # -5 por cada tecnología detectada
        score -= len(versions) * 10      # -10 por cada versión divulgada
        
        # Penalizaciones por issues de seguridad
        score -= len(issues) * 15        # -15 por cada issue de seguridad
        
        # Bonificaciones por headers de seguridad presentes
        security_headers = [
            server_info.x_frame_options,
            server_info.x_xss_protection,
            server_info.content_security_policy,
            server_info.strict_transport_security
        ]
        present_security_headers = sum(1 for h in security_headers if h is not None)
        score += present_security_headers * 5  # +5 por cada header de seguridad presente
        
        # Asegurar que la puntuación esté en rango válido
        score = max(0, min(100, score))
        
        # Determinar nivel de riesgo basado en puntuación
        if score >= 90:
            risk_level = ServerRiskLevel.LOW
        elif score >= 70:
            risk_level = ServerRiskLevel.MEDIUM
        elif score >= 50:
            risk_level = ServerRiskLevel.HIGH
        else:
            risk_level = ServerRiskLevel.CRITICAL
        
        # Ajustes especiales para información muy detallada
        detailed_version_patterns = [
            r'\d+\.\d+\.\d+',  # Versiones completas como 2.4.41
            r'\(\w+\)',        # Información entre paréntesis
        ]
        
        detailed_info_count = 0
        for version in versions:
            for pattern in detailed_version_patterns:
                if re.search(pattern, version):
                    detailed_info_count += 1
                    break
        
        if detailed_info_count >= 3:
            # Muy poca información detallada podría indicar riesgo crítico
            if risk_level == ServerRiskLevel.LOW:
                risk_level = ServerRiskLevel.MEDIUM
        
        return risk_level, score

    def _generate_general_recommendations(self, server_info: ServerHeaderInfo) -> List[str]:
        """
        Genera recomendaciones generales cuando no se detectan issues específicos.

        Args:
            server_info: Información extraída de headers de servidor

        Returns:
            Lista de recomendaciones generales
        """
        recommendations = []
        
        # Recomendación genérica basada en lo que se encontró
        if server_info.server or server_info.powered_by or server_info.x_generator:
            recommendations.append("Considerar ocultar o minimizar la información divulgada en headers de servidor para reducir la superficie de ataque")
            recommendations.append("Valores como 'Server: Prod' o eliminación completa pueden mejorar la seguridad")
        
        # Siempre buenas prácticas
        recommendations.extend([
            "Implementar encabezados de seguridad adicionales: Content-Security-Policy, Strict-Transport-Security",
            "Actualizar regularmente el servidor y todas las tecnologías detectadas",
            "Considerar usar un WAF (Web Application Firewall) para protección adicional",
            "Realizar escaneos de vulnerabilidad periódicos"
        ])
        
        return recommendations[:5]  # Limitar a 5 recomendaciones


def create_server_header_analyzer() -> ServerHeaderAnalyzer:
    """Factory function."""
    return ServerHeaderAnalyzer()