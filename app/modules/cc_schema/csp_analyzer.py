"""
Content Security Policy Analyzer - Módulo 42 de URL Intelligence
=============================================================
Analiza el encabezado Content-Security-Policy para evaluar la seguridad
contra ataques XSS y otras vulnerabilidades de inyección.
"https://ejemplo.com" → {"csp_present": true, "directives": {...}, "risk_level": "low"}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class CSPRiskLevel(Enum):
    """Niveles de riesgo de CSP."""
    NONE = "none"           # Sin CSP
    HIGH = "high"           # CSP ausente o muy permisivo
    MEDIUM = "medium"       # CSP presente pero con debilidades
    LOW = "low"             # CSP bien configurado
    VERY_LOW = "very_low"   # CSP estricto y seguro


@dataclass
class CSPDirective:
    """Directiva individual de CSP."""
    name: str
    values: List[str]
    is_secure: bool
    issues: List[str] = field(default_factory=list)


@dataclass
class CSPAnalysisResult:
    """Resultado del análisis de CSP."""
    url: str
    csp_present: bool
    policy: Optional[str]
    directives: Dict[str, CSPDirective] = field(default_factory=dict)
    risk_level: CSPRiskLevel = CSPRiskLevel.NONE
    score: int = 0  # 0-100, mayor es más seguro
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    has_unsafe_inline: bool = False
    has_unsafe_eval: bool = False
    has_strict_dynamic: bool = False


class CSPAnalyzer:
    """
    Analizador de Política de Seguridad de Contenido (CSP).
    Evalúa la efectividad de CSP contra ataques XSS y data injection.
    """

    # Directivas que son generalmente peligrosas cuando permiten 'unsafe-*'
    UNSAFE_SOURCES = {
        'unsafe-inline',
        'unsafe-eval',
        'data:',
        'blob:'
    }

    # Fuentes que son muy permisivas
    PERMISSIVE_SOURCES = {
        '*',
        'http:',
        'https:'
    }

    def __init__(self):
        pass

    def analyze_csp(self, headers: dict, url: str = "") -> CSPAnalysisResult:
        """
        Analiza el encabezado Content-Security-Policy de una respuesta HTTP.

        Args:
            headers: Diccionario de encabezados HTTP
            url: URL original (para contexto)

        Returns:
            CSPAnalysisResult con el análisis completo
        """
        # Normalizar claves de encabezados a minúsculas para búsqueda
        normalized_headers = {k.lower(): v for k, v in headers.items()}
        
        # Buscar el encabezado CSP (también considerar el antiguo X-Content-Security-Policy)
        csp_value = None
        csp_header_used = None
        for header_name in ['content-security-policy', 'x-content-security-policy', 'x-webkit-csp']:
            if header_name in normalized_headers:
                csp_value = normalized_headers[header_name].strip()
                csp_header_used = header_name
                break
        
        # Si no hay CSP
        if not csp_value:
            return CSPAnalysisResult(
                url=url,
                csp_present=False,
                policy=None,
                risk_level=CSPRiskLevel.HIGH,
                score=10,  # Muy bajo sin CSP
                issues=["No se encontró encabezado Content-Security-Policy"],
                recommendations=[
                    "Implementar Content-Security-Policy para proteger contra XSS",
                    "Comenzar con una política de informe solamente para probar",
                    "Directiva básica: default-src 'self'"
                ],
                has_unsafe_inline=False,
                has_unsafe_eval=False,
                has_strict_dynamic=False
            )
        
        # Analizar la política CSP encontrada
        return self._parse_csp_policy(csp_value, url)

    def _parse_csp_policy(self, csp_value: str, url: str) -> CSPAnalysisResult:
        """
        Parsea y analiza una política CSP.

        Args:
            csp_value: Valor del encabezado CSP
            url: URL original

        Returns:
            CSPAnalysisResult con el análisis
        """
        directives = {}
        issues = []
        recommendations = []
        score = 50  # Puntuación inicial media
        
        # Flags de características peligrosas
        has_unsafe_inline = False
        has_unsafe_eval = False
        has_strict_dynamic = False
        
        # Parsear directivas (separadas por punto y coma)
        directive_parts = csp_value.split(';')
        
        for part in directive_parts:
            part = part.strip()
            if not part:
                continue
                
            # Separar nombre de directiva de sus valores
            if ' ' in part:
                directive_name, values_str = part.split(' ', 1)
                directive_name = directive_name.strip()
                values_str = values_str.strip()
                
                # Parsear valores (separados por espacios)
                values = [v.strip() for v in values_str.split(' ') if v.strip()]
                
                # Analizar la directiva
                directive_analysis = self._analyze_directive(directive_name, values)
                directives[directive_name] = directive_analysis
                
                # Actualizar flags de peligro
                if directive_analysis.has_unsafe_inline:
                    has_unsafe_inline = True
                if directive_analysis.has_unsafe_eval:
                    has_unsafe_eval = True
                if 'strict-dynamic' in values:
                    has_strict_dynamic = True
                    
                # Acumular issues y recommendations
                issues.extend(directive_analysis.issues)
                recommendations.extend(directive_analysis.recommendations)
            else:
                # Directiva sin valores (como 'upgrade-insecure-requests')
                directive_name = part.strip()
                directives[directive_name] = CSPDirective(
                    name=directive_name,
                    values=[],
                    is_secure=True
                )
        
        # Evaluar riesgo general y calcular puntuación
        risk_level, final_score = self._calculate_risk_score(
            directives, has_unsafe_inline, has_unsafe_eval, has_strict_dynamic
        )
        
        # Agregar recomendaciones generales basada en el análisis
        if not directives:
            issues.append("CSP presente pero no se pudieron parsear directivas")
            recommendations.append("Verificar la sintaxis del encabezado CSP")
            risk_level = CSPRiskLevel.HIGH
            final_score = 20
        
        return CSPAnalysisResult(
            url=url,
            csp_present=True,
            policy=csp_value,
            directives=directives,
            risk_level=risk_level,
            score=final_score,
            issues=issues,
            recommendations=recommendations,
            has_unsafe_inline=has_unsafe_inline,
            has_unsafe_eval=has_unsafe_eval,
            has_strict_dynamic=has_strict_dynamic
        )

    def _analyze_directive(self, name: str, values: List[str]) -> CSPDirective:
        """
        Analiza una directiva CSP individual.

        Args:
            name: Nombre de la directiva
            values: Lista de valores de la directiva

        Returns:
            CSPDirective con análisis
        """
        is_secure = True
        issues = []
        has_unsafe_inline = False
        has_unsafe_eval = False
        
        # Directivas que deben ser particularmente estrictas
        critical_directives = {
            'default-src', 'script-src', 'style-src', 'object-src', 'base-uri'
        }
        
        # Verificar cada valor
        for value in values:
            value_lower = value.lower()
            
            # Verificar fuentes peligrosas
            if value_lower in self.UNSAFE_SOURCES:
                is_secure = False
                if value_lower == 'unsafe-inline':
                    has_unsafe_inline = True
                    issues.append(f"Directiva {name} permite 'unsafe-inline' (riesgo XSS)")
                elif value_lower == 'unsafe-eval':
                    has_unsafe_eval = True
                    issues.append(f"Directiva {name} permite 'unsafe-eval' (riesgo de ejecución de código)")
                elif value_lower in ['data:', 'blob:']:
                    issues.append(f"Directiva {name} permite {value_lower} (puede ser usado para exfiltración)")
            
            # Verificar fuentes excesivamente permisivas
            elif value_lower in self.PERMISSIVE_SOURCES and name in critical_directives:
                is_secure = False
                issues.append(f"Directiva {name} tiene fuente excesivamente permisiva: {value}")
        
        # Verificaciones específicas de directivas
        if name == 'default-src' and not values:
            issues.append("Directiva default-src está vacía")
            is_secure = False
        elif name == 'script-src':
            if has_unsafe_inline or has_unsafe_eval:
                is_secure = False
            # Verificar falta de fuentes confiables
            if not any(v.lower() in ["'self'", "'nonce-'", "'sha256-'", "https:"] for v in values):
                if values and not any(v.lower().startswith("'") for v in values):  # No tiene fuentes confiables
                    if not has_unsafe_inline and not has_unsafe_eval:  # Solo advertir si no es explícitamente inseguro
                        issues.append("Directiva script-src podría beneficiarse de fuentes más específicas")
        
        return CSPDirective(
            name=name,
            values=values,
            is_secure=is_secure,
            issues=issues,
            has_unsafe_inline=has_unsafe_inline,
            has_unsafe_eval=has_unsafe_eval
        )

    def _calculate_risk_score(self, directives: Dict[str, CSPDirective], 
                             has_unsafe_inline: bool, has_unsafe_eval: bool, 
                             has_strict_dynamic: bool) -> tuple[CSPRiskLevel, int]:
        """
        Calcula el nivel de riesgo y puntuación basado en el análisis de directivas.

        Args:
            directives: Diccionario de directivas analizadas
            has_unsafe_inline: Si se encontró unsafe-inline
            has_unsafe_eval: Si se encontró unsafe-eval
            has_strict_dynamic: Si se encontró strict-dynamic

        Returns:
            Tupla de (CSPRiskLevel, score)
        """
        score = 50  # Comenzar desde puntuación media
        
        # Penalizaciones por características inseguras
        if has_unsafe_inline:
            score -= 25
        if has_unsafe_eval:
            score -= 25
            
        # Bonificaciones por características seguras
        if has_strict_dynamic:
            score += 15
            
        # Analizar directivas individuales
        secure_directives = 0
        total_directives = len(directives)
        
        for directive in directives.values():
            if directive.is_secure:
                secure_directives += 1
            else:
                score -= 10  # Penalizar cada directiva insegura
        
        # Bonus por tener un buen número de directivas configuradas
        if total_directives >= 5:
            score += 10
        elif total_directives >= 3:
            score += 5
            
        # Asegurar que la puntuación esté en rango válido
        score = max(0, min(100, score))
        
        # Determinar nivel de riesgo basado en puntuación
        if score >= 80:
            risk_level = CSPRiskLevel.VERY_LOW
        elif score >= 60:
            risk_level = CSPRiskLevel.LOW
        elif score >= 40:
            risk_level = CSPRiskLevel.MEDIUM
        else:
            risk_level = CSPRiskLevel.HIGH
            
        # Ajustes especiales para casos críticos
        if has_unsafe_inline and has_unsafe_eval:
            risk_level = CSPRiskLevel.HIGH
            score = min(score, 30)
        elif not directives:
            risk_level = CSPRiskLevel.HIGH
            score = min(score, 20)
            
        return risk_level, score

    def get_summary(self, result: CSPAnalysisResult) -> Dict[str, Any]:
        """
        Obtiene un resumen legible del análisis CSP.

        Args:
            result: Resultado del análisis CSP

        Returns:
            Diccionario con resumen del análisis
        """
        return {
            "url": result.url,
            "csp_present": result.csp_present,
            "risk_level": result.risk_level.value,
            "score": result.score,
            "directives_count": len(result.directives),
            "has_unsafe_inline": result.has_unsafe_inline,
            "has_unsafe_eval": result.has_unsafe_eval,
            "has_strict_dynamic": result.has_strict_dynamic,
            "issues_count": len(result.issues),
            "recommendations_count": len(result.recommendations),
            "status": "secure" if result.risk_level in [CSPRiskLevel.LOW, CSPRiskLevel.VERY_LOW] else "needs_improvement"
        }


def create_csp_analyzer() -> CSPAnalyzer:
    """Factory function."""
    return CSPAnalyzer()