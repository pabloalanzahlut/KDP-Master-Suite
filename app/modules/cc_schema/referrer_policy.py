"""
Referrer Policy Checker - Módulo 41 de URL Intelligence
=====================================================
Analiza el encabezado Referrer-Policy de las respuestas HTTP para evaluar
cuánta información de referrer se revela al navegar desde una página.
"https://ejemplo.com" → {"referrer_policy": "strict-origin-when-cross-origin", "is_secure": true}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ReferrerPolicyStatus(Enum):
    """Estados de política de referrer."""
    NO_POLICY = "no_policy"                 # Sin encabezado Referrer-Policy
    UNSAFE_URL = "unsafe_url"               # Política insegura (no-referrer-when-downgrade, unsafe-url)
    MODERATE = "moderate"                   # Política moderada (origin, origin-when-cross-origin)
    STRICT = "strict"                       # Política estricta (no-referrer, same-origin, strict-origin)
    STRICT_ENHANCED = "strict_enhanced"     # Política mejorada (strict-origin-when-cross-origin)


@dataclass
class ReferrerPolicyResult:
    """Resultado del análisis de política de referrer."""
    url: str
    policy: Optional[str]  # Valor del encabezado Referrer-Policy
    status: ReferrerPolicyStatus
    is_secure: bool
    reveals_path: bool  # Si revela información de path
    reveals_origin: bool  # Si revela información de origin
    recommendations: list  # Lista de recomendaciones de mejora


class ReferrerPolicyChecker:
    """
    Analizador de política de referrer HTTP.
    Evalúa cuánta información de referrer se revela en las respuestas web.
    """

    # Políticas inseguras (revelan demasiada información)
    UNSAFE_POLICIES = {
        'no-referrer-when-downgrade',
        'unsafe-url'
    }

    # Políticas moderadas (revelan información limitada)
    MODERATE_POLICIES = {
        'origin',
        'origin-when-cross-origin'
    }

    # Políticas estrictas (muy restrictivas)
    STRICT_POLICIES = {
        'no-referrer',
        'same-origin',
        'strict-origin'
    }

    # Política mejorada (recomendada)
    ENHANCED_POLICIES = {
        'strict-origin-when-cross-origin'
    }

    def __init__(self):
        pass

    def check_referrer_policy(self, headers: dict, url: str = "") -> ReferrerPolicyResult:
        """
        Analiza el encabezado Referrer-Policy de una respuesta HTTP.

        Args:
            headers: Diccionario de encabezados HTTP
            url: URL original (para contexto)

        Returns:
            ReferrerPolicyResult con el análisis de la política
        """
        # Normalizar claves de encabezados a minúsculas para búsqueda
        normalized_headers = {k.lower(): v for k, v in headers.items()}
        
        # Buscar el encabezado referrer-policy
        policy_value = None
        for header_name in ['referrer-policy', 'referrer_policy']:
            if header_name in normalized_headers:
                policy_value = normalized_headers[header_name].strip()
                break
        
        # Si no hay política de referrer
        if not policy_value:
            return ReferrerPolicyResult(
                url=url,
                policy=None,
                status=ReferrerPolicyStatus.NO_POLICY,
                is_secure=False,
                reveals_path=True,  # Por defecto revela path sin política
                reveals_origin=True,
                recommendations=[
                    "Agregar encabezado Referrer-Policy para controlar la información de referrer",
                    "Se recomienda 'strict-origin-when-cross-origin' para equilibrio seguridad/función"
                ]
            )
        
        # Analizar la política encontrada
        policy_lower = policy_value.lower()
        
        # Determinar estado y propiedades
        if policy_lower in self.UNSAFE_POLICIES:
            status = ReferrerPolicyStatus.UNSAFE_URL
            is_secure = False
            reveals_path = True
            reveals_origin = True
            recommendations = [
                f"La política '{policy_value}' es insegura y puede revelar información sensible",
                "Considerar cambiar a 'strict-origin-when-cross-origin' o 'no-referrer'",
                "Especialmente importante para aplicaciones que manejan datos sensibles"
            ]
        elif policy_lower in self.MODERATE_POLICIES:
            status = ReferrerPolicyStatus.MODERATE
            is_secure = False  # Aún revela información de origin
            reveals_path = False  # No revela path completo
            reveals_origin = True
            recommendations = [
                f"La política '{policy_value}' revela origin pero no path",
                "Acceptable para muchos casos de uso",
                "Para mayor seguridad, considerar 'strict-origin-when-cross-origin'"
            ]
        elif policy_lower in self.STRICT_POLICIES:
            status = ReferrerPolicyStatus.STRICT
            if policy_lower == 'no-referrer':
                is_secure = True
                reveals_path = False
                reveals_origin = False
            elif policy_lower == 'same-origin':
                is_secure = True
                reveals_path = False  # Solo mismo origen
                reveals_origin = True  # Solo mismo origen
            else:  # strict-origin
                is_secure = True
                reveals_path = False
                reveals_origin = True  # Solo origin, no path
            recommendations = [
                f"La política '{policy_value}' es estricta y segura",
                "Buena protección contra filtrado de información de referrer",
                "Verificar que no afecte negativamente a funcionalidades necesarias"
            ]
        elif policy_lower in self.ENHANCED_POLICIES:
            status = ReferrerPolicyStatus.STRICT_ENHANCED
            is_secure = True
            reveals_path = False
            reveals_origin = True  # Solo origin, mantiene funcionalidad
            recommendations = [
                f"La política '{policy_value}' es la recomendada actualmente",
                "Equilibrio óptimo entre seguridad y funcionalidad",
                "Mantiene origin para analytics pero no revela path"
            ]
        else:
            # Política desconocida o personalizada
            status = ReferrerPolicyStatus.NO_POLICY  # Tratar como no reconocida
            is_secure = False
            reveals_path = True
            reveals_origin = True
            recommendations = [
                f"Política de referrer desconocida: '{policy_value}'",
                "Verificar que sea una política válida según W3C",
                "Considerar usar una política estándar conocida"
            ]
        
        return ReferrerPolicyResult(
            url=url,
            policy=policy_value,
            status=status,
            is_secure=is_secure,
            reveals_path=reveals_path,
            reveals_origin=reveals_origin,
            recommendations=recommendations
        )

    def is_policy_secure(self, policy_value: str) -> bool:
        """
        Determina si una política de referrer es segura.

        Args:
            policy_value: Valor de la política de referrer

        Returns:
            True si la política se considera segura
        """
        if not policy_value:
            return False
            
        policy_lower = policy_value.lower()
        return (policy_lower in self.STRICT_POLICIES or 
                policy_lower in self.ENHANCED_POLICIES)

    def get_recommendations_for_policy(self, policy_value: str) -> list:
        """
        Obtiene recomendaciones para mejorar una política de referrer.

        Args:
            policy_value: Valor actual de la política de referrer

        Returns:
            Lista de recomendaciones
        """
        if not policy_value:
            return [
                "Agregar encabezado Referrer-Policy",
                "Se recomienda 'strict-origin-when-cross-origin'"
            ]
        
        policy_lower = policy_value.lower()
        
        if policy_lower in self.UNSAFE_POLICIES:
            return [
                f"Reemplazar política insegura '{policy_value}'",
                "Considerar 'strict-origin-when-cross-origin' para mejor seguridad",
                "'no-referrer' si no se necesita ningún información de referrer"
            ]
        elif policy_lower in self.MODERATE_POLICIES:
            return [
                f"La política '{policy_value}' es aceptable",
                "Para mayor seguridad, considerar 'strict-origin-when-cross-origin'"
            ]
        elif policy_lower in self.STRICT_POLICIES:
            if policy_lower == 'strict-origin':
                return [
                    "La política es buena",
                    "Considerar 'strict-origin-when-cross-origin' para mejor funcionalidad"
                ]
            else:
                return [
                    "La política es muy restrictiva",
                    "Considerar si se necesita alguna información de referrer para funcionalidad"
                ]
        else:
            return [
                f"Verificar validez de política '{policy_value}'",
                "Considerar usar una política estándar de W3C"
            ]


def create_referrer_policy_checker() -> ReferrerPolicyChecker:
    """Factory function."""
    return ReferrerPolicyChecker()