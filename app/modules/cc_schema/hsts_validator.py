"""
HSTS Validator - Módulo 43 de URL Intelligence
=============================================
Valida el encabezado HTTP Strict Transport Security (HSTS) para asegurar
que las conexiones se realicen exclusivamente a través de HTTPS.
"https://ejemplo.com" → {"hsts_present": true, "max_age": 31536000, "is_secure": true}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class HSTSStatus(Enum):
    """Estados de validación HSTS."""
    NOT_PRESENT = "not_present"         # Encabezado HSTS ausente
    PRESENT_VALID = "present_valid"     # HSTS presente y válido
    PRESENT_INVALID = "present_invalid" # HSTS presente pero con errores
    PRESENT_WARNING = "present_warning" # HSTS presente con advertencias


@dataclass
class HSTSResult:
    """Resultado de la validación HSTS."""
    url: str
    present: bool
    status: HSTSStatus
    max_age: Optional[int]  # segundos
    include_subdomains: bool
    preload: bool
    is_secure: bool
    issues: list  # Lista de problemas encontrados
    recommendations: list  # Lista de recomendaciones


class HSTSValidator:
    """
    Validador de HTTP Strict Transport Security (HSTS).
    Evalúa si un sitio está correctamente configurado para forzar HTTPS.
    """

    def __init__(self):
        pass

    def validate_hsts(self, headers: dict, url: str = "") -> HSTSResult:
        """
        Valida el encabezado HSTS de una respuesta HTTP.

        Args:
            headers: Diccionario de encabezados HTTP
            url: URL original (para contexto)

        Returns:
            HSTSResult con el resultado de la validación
        """
        # Normalizar claves de encabezados a minúsculas para búsqueda
        normalized_headers = {k.lower(): v for k, v in headers.items()}
        
        # Buscar el encabezado strict-transport-security
        hsts_value = None
        for header_name in ['strict-transport-security']:
            if header_name in normalized_headers:
                hsts_value = normalized_headers[header_name].strip()
                break
        
        # Si no hay HSTS
        if not hsts_value:
            return HSTSResult(
                url=url,
                present=False,
                status=HSTSStatus.NOT_PRESENT,
                max_age=None,
                include_subdomains=False,
                preload=False,
                is_secure=False,
                issues=["Encabezado Strict-Transport-Security ausente"],
                recommendations=[
                    "Implementar encabezado Strict-Transport-Security",
                    "Valor recomendado: max-age=31536000; includeSubDomains; preload",
                    "Esto asegura que el navegador siempre use HTTPS para este dominio"
                ]
            )
        
        # Parsear y validar el valor HSTS
        return self._parse_hsts_value(hsts_value, url)

    def _parse_hsts_value(self, hsts_value: str, url: str) -> HSTSResult:
        """
        Parsea y valida un valor HSTS.

        Args:
            hsts_value: Valor del encabezado HSTS
            url: URL original

        Returns:
            HSTSResult con el resultado del parsing
        """
        issues = []
        recommendations = []
        
        # Valores por defecto
        max_age = None
        include_subdomains = False
        preload = False
        
        # Parsear directivas (separadas por punto y coma)
        directives = hsts_value.split(';')
        
        for directive in directives:
            directive = directive.strip()
            if not directive:
                continue
                
            # Separar nombre de directiva de su valor
            if '=' in directive:
                name, value = directive.split('=', 1)
                name = name.strip().lower()
                value = value.strip()
            else:
                # Directiva sin valor (como 'preload')
                name = directive.strip().lower()
                value = ""
            
            # Procesar cada directiva
            if name == 'max-age':
                try:
                    max_age = int(value)
                    if max_age <= 0:
                        issues.append(f"max-age debe ser positivo, recibido: {max_age}")
                    elif max_age < 86400:  # Menos de 1 día
                        issues.append(f"max-age muy bajo ({max_age}s). Se recomienda al menos 86400s (1 día)")
                    elif max_age < 2592000:  # Menos de 30 días
                        recommendations.append(f"Considerar aumentar max-age a al menos 2592000s (30 días) para mejor seguridad")
                except ValueError:
                    issues.append(f"max-age debe ser un entero, recibido: '{value}'")
            elif name == 'includesubdomains':
                include_subdomains = True
            elif name == 'preload':
                preload = True
            else:
                issues.append(f"Directiva HSTS desconocida: '{name}'")
        
        # Validaciones adicionales
        if max_age is None:
            issues.append("Directiva max-age es requerida y falta")
        elif max_age > 0 and not include_subdomains:
            recommendations.append("Considerar agregar 'includeSubDomains' para proteger todos los subdominios")
        
        # Determinar estado y seguridad
        if not issues:
            status = HSTSStatus.PRESENT_VALID
            is_secure = True
            if max_age and max_age >= 31536000 and include_subdomains and preload:
                # Configuración óptima para preload
                pass  # Ya es segura
            elif max_age and max_age >= 86400:
                # Configuración mínima aceptable
                pass
            else:
                # max-age muy bajo pero aún presente
                recommendations.append("Considerar aumentar max-age a al menos 86400s (1 día) o preferiblemente 31536000s (1 año)")
        else:
            status = HSTSStatus.PRESENT_INVALID
            is_secure = False
            
            # Agregar recomendaciones basadas en los issues
            if not max_age or max_age is None or max_age <= 0:
                recommendations.append("Agregar directiva max-age con valor en segundos (ej: 31536000 para 1 año)")
            if not include_subdomains:
                recommendations.append("Considerar agregar 'includeSubDomains'")
            if not preload:
                recommendations.append("Considerar agregar 'preload' para elegibilidad en listas de precarga de navegadores")
        
        # Recomendaciones generales si no hay issues críticos
        if status == HSTSStatus.PRESENT_VALID and not recommendations:
            if max_age and max_age < 31536000:
                recommendations.append("Para máxima seguridad y elegibilidad en preload, usar max-age=31536000 (1 año)")
            if not include_subdomains:
                recommendations.append("Para protección completa de subdominios, agregar includeSubDomains")
            if not preload:
                recommendations.append("Para habilitar precarga en navegadores, agregar preload (después de testing adecuado)")
        
        return HSTSResult(
            url=url,
            present=True,
            status=status,
            max_age=max_age,
            include_subdomains=include_subdomains,
            preload=preload,
            is_secure=is_secure,
            issues=issues,
            recommendations=recommendations
        )

    def is_hsts_secure(self, result: HSTSResult) -> bool:
        """
        Determina si la configuración HSTS es segura.

        Args:
            result: Resultado de la validación HSTS

        Returns:
            True si la configuración HSTS se considera segura
        """
        return result.is_secure and result.present and result.status == HSTSStatus.PRESENT_VALID

    def get_hsts_recommendations(self, result: HSTSResult) -> list:
        """
        Obtiene recomendaciones específicas para mejorar la configuración HSTS.

        Args:
            result: Resultado de la validación HSTS

        Returns:
            Lista de recomendaciones
        """
        if not result.present:
            return [
                "Implementar encabezado Strict-Transport-Security",
                "Valor recomendado: max-age=31536000; includeSubDomains; preload",
                "Nota: Implementar gradualmente, comenzando con max-age bajo y aumentando gradualmente"
            ]
        
        recs = result.recommendations.copy()
        # Añadir recomendaciones generales si la lista está vacía
        if not recs:
            if not result.present:
                recs.append("Implementar encabezado Strict-Transport-Security")
            elif result.max_age is None or result.max_age <= 0:
                recs.append("Establecer max-age adecuado (mínimo 86400s para producción)")
            elif not result.include_subdomains:
                recs.append("Agregar includeSubDomains para protección de subdominios")
            elif not result.preload:
                recs.append("Considerar preload después de validar que todos los subdominios sirvan HTTPS")
        
        return recs


def create_hsts_validator() -> HSTSValidator:
    """Factory function."""
    return HSTSValidator()