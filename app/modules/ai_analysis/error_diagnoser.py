"""
AI Analysis - Módulo 55: Semantic Error Diagnoser
=================================================
Analiza logs técnicos y explica la causa humana en lugar de
mostrar códigos de error. Traduce "Error 403" a "Este canal
ha bloqueado el acceso desde tu región geográfica".

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class ErrorDiagnosis:
    original_error: str
    error_code: Optional[str]
    human_explanation: str
    suggested_action: str
    severity: str
    is_retryable: bool


class SemanticErrorDiagnoser:
    """
    Diagnosticador Semántico de Fallos
    Traduce errores técnicos a explicaciones humanas.
    """

    ERROR_PATTERNS = {
        "403": {
            "code": "HTTP_403",
            "patterns": [r"403", r"forbidden", r"access denied"],
            "fallback_explanation": "Acceso denegado. El servidor rechazó tu solicitud.",
            "fallback_action": "Verifica si el contenido está disponible en tu región."
        },
        "429": {
            "code": "HTTP_429",
            "patterns": [r"429", r"rate limit", r"too many requests"],
            "fallback_explanation": "Demasiadas solicitudes. El servidor te está limitando.",
            "fallback_action": "Espera unos minutos antes de reintentar."
        },
        "404": {
            "code": "HTTP_404",
            "patterns": [r"404", r"not found"],
            "fallback_explanation": "El contenido no existe o fue eliminado.",
            "fallback_action": "Verifica que la URL sea correcta."
        },
        "timeout": {
            "code": "TIMEOUT",
            "patterns": [r"timeout", r"timed out", r"connection timed out"],
            "fallback_explanation": "La conexión tardó demasiado en responder.",
            "fallback_action": "Verifica tu conexión a internet e intenta de nuevo."
        },
        "network": {
            "code": "NETWORK_ERROR",
            "patterns": [r"connection refused", r"network error", r"socket error"],
            "fallback_explanation": "Error de red. No se pudo conectar al servidor.",
            "fallback_action": "Verifica tu conexión e intenta de nuevo."
        },
        "auth": {
            "code": "AUTH_ERROR",
            "patterns": [r"unauthorized", r"401", r"authentication"],
            "fallback_explanation": "Se requiere autenticación para acceder.",
            "fallback_action": "Verifica tus credenciales o cookies."
        },
        "geo": {
            "code": "GEO_BLOCK",
            "patterns": [r"geo", r"region", r"country", r"not available in your location"],
            "fallback_explanation": "Este contenido no está disponible en tu país.",
            "fallback_action": "Considera usar un proxy de otra región."
        }
    }

    AI_SYSTEM_PROMPT = """Eres un diagnosticador de errores técnicos. Analiza el log de error y proporciona:
1. Una explicación en lenguaje humano simple
2. Una acción sugerida para resolverlo
3. Si es reintentable o no
4. Severidad (low/medium/high/critical)

Responde SOLO con JSON: {"explanation": "...", "action": "...", "retryable": true/false, "severity": "low/medium/high/critical"}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client

    def diagnose(self, error_log: str) -> ErrorDiagnosis:
        """
        Diagnostica un error técnico.

        Args:
            error_log: Log de error técnico

        Returns:
            ErrorDiagnosis con explicación humana
        """
        error_code = self._extract_error_code(error_log)
        matched_type = self._match_error_type(error_log)

        if matched_type:
            pattern_info = self.ERROR_PATTERNS[matched_type]
            explanation = pattern_info["fallback_explanation"]
            action = pattern_info["fallback_action"]
            severity = self._estimate_severity(matched_type)
            retryable = self._is_retryable(matched_type)
        else:
            explanation = "Error desconocido."
            action = "Revisa los logs para más detalles."
            severity = "medium"
            retryable = True

        if self._ai and self._ai.is_available:
            ai_result = self._ai_diagnose(error_log)
            if ai_result:
                explanation = ai_result.get("explanation", explanation)
                action = ai_result.get("action", action)
                retryable = ai_result.get("retryable", retryable)
                severity = ai_result.get("severity", severity)

        return ErrorDiagnosis(
            original_error=error_log,
            error_code=error_code,
            human_explanation=explanation,
            suggested_action=action,
            severity=severity,
            is_retryable=retryable
        )

    def _extract_error_code(self, error_log: str) -> Optional[str]:
        """Extrae el código de error del log."""
        http_match = re.search(r'\b(\d{3})\b', error_log)
        if http_match:
            return f"HTTP_{http_match.group(1)}"

        code_match = re.search(r'(?:error|code)[:\s]+(\w+)', error_log, re.IGNORECASE)
        if code_match:
            return code_match.group(1).upper()

        return None

    def _match_error_type(self, error_log: str) -> Optional[str]:
        """Matchea el tipo de error contra patrones conocidos."""
        error_lower = error_log.lower()

        for error_type, info in self.ERROR_PATTERNS.items():
            for pattern in info["patterns"]:
                if re.search(pattern, error_lower):
                    return error_type

        return None

    def _estimate_severity(self, error_type: str) -> str:
        """Estima la severidad del error."""
        severity_map = {
            "403": "medium",
            "429": "low",
            "404": "high",
            "timeout": "medium",
            "network": "high",
            "auth": "medium",
            "geo": "high"
        }
        return severity_map.get(error_type, "medium")

    def _is_retryable(self, error_type: str) -> bool:
        """Determina si el error es reintentable."""
        non_retryable = {"404", "auth", "geo"}
        return error_type not in non_retryable

    def _ai_diagnose(self, error_log: str) -> Optional[Dict[str, Any]]:
        """Diagnostica usando IA."""
        try:
            import json
            result = self._ai.analyze(
                text=f"Error log: {error_log}",
                task_type="error",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI diagnosis failed, using fallback: {e}")

        return None


def create_error_diagnoser(ai_client: Optional[OllamaAIClient] = None) -> SemanticErrorDiagnoser:
    """Factory function para crear el diagnosticador."""
    return SemanticErrorDiagnoser(ai_client=ai_client)


__all__ = [
    'SemanticErrorDiagnoser',
    'ErrorDiagnosis',
    'create_error_diagnoser'
]