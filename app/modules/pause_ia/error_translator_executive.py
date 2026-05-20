"""
Pause IA - Error Translator Executive
======================================
Módulo PA10: Conversión de códigos de estado del sistema (OS Codes) a 
explicaciones narrativas claras sobre el estado de la memoria y el hardware durante la pausa.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ExecutiveTranslation:
    """Traducción ejecutiva."""
    narrative: str
    memory_status: str
    hardware_status: str
    recommendations: List[str]


class ErrorTranslatorExecutive:
    """
    Traductor ejecutivo de errores.
    Convierte códigos técnicos a narrativas ejecutivas.
    """

    ERROR_CODES = {
        'E_NOMEM': 'Memoria insuficiente',
        'E_NETERR': 'Error de red',
        'E_DISKFULL': 'Disco lleno',
        'E_TIMEOUT': 'Tiempo de espera agotado',
        'E_SIGTERM': 'Señal de terminación recibida',
        'E_FORCE': 'Cierre forzado'
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def translate(self, os_codes: List[str], memory_info: Dict, 
                  hardware_info: Dict) -> ExecutiveTranslation:
        """
        Traduce códigos de estado a narrativa ejecutiva.

        Args:
            os_codes: Lista de códigos de estado del OS
            memory_info: Información de memoria {total, available, used}
            hardware_info: Información de hardware

        Returns:
            ExecutiveTranslation
        """
        if self.ai_client and self.ai_client.is_available():
            return self._translate_with_ai(os_codes, memory_info, hardware_info)
        return self._translate_fallback(os_codes, memory_info, hardware_info)

    def _translate_with_ai(self, codes: List[str], memory: Dict, hardware: Dict) -> ExecutiveTranslation:
        """Traduce usando Ollama."""
        codes_str = ", ".join(codes)
        prompt = f"""Traduce estos códigos de error a una narrativa ejecutiva:

Códigos: {codes_str}
Memoria: {memory.get('available', 0)}MB disponibles de {memory.get('total', 0)}MB
Hardware: {hardware}

Responde SOLO con JSON:
{{"narrative": "...", "memory_status": "...", "hardware_status": "...", "recommendations": ["...", "..."]}}"""

        try:
            result = self.ai_client.analyze(prompt, "error_translator_exec")
            if result.success:
                data = result.metadata
                return ExecutiveTranslation(
                    narrative=data.get('narrative', ''),
                    memory_status=data.get('memory_status', ''),
                    hardware_status=data.get('hardware_status', ''),
                    recommendations=data.get('recommendations', [])
                )
        except Exception as e:
            logger.warning(f"IA translation failed: {e}")

        return self._translate_fallback(codes, memory, hardware)

    def _translate_fallback(self, codes: List[str], memory: Dict, hardware: Dict) -> ExecutiveTranslation:
        """Traduce usando mapeo simple."""
        narratives = []
        for code in codes:
            narratives.append(self.ERROR_CODES.get(code, f'Código desconocido: {code}'))

        # Estado de memoria
        mem_available = memory.get('available', 0)
        mem_total = memory.get('total', 1)
        mem_percent = (mem_available / mem_total * 100) if mem_total > 0 else 0

        if mem_percent > 50:
            mem_status = "Óptimo - Memoria suficiente disponible"
        elif mem_percent > 20:
            mem_status = "Adecuado - Monitorear uso"
        else:
            mem_status = "Crítico - Memoria baja, considerar limpieza"

        return ExecutiveTranslation(
            narrative=". ".join(narrativas) if narratives else "Sistema en pausa normal",
            memory_status=mem_status,
            hardware_status=hardware.get('status', 'Normal'),
            recommendations=[
                "Verificar logs para detalles",
                "Limpiar memoria si es baja",
                "Revisar conexiones de red"
            ]
        )


def get_error_translator_executive(ai_client=None) -> ErrorTranslatorExecutive:
    return ErrorTranslatorExecutive(ai_client)