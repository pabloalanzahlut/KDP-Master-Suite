"""
Systemic Error Detector - Módulo 65 (IA)
=======================================
Analiza errores sistémicos cuando muchos videos fallan y determina si el error 
es de la URL o si se necesita actualizar el motor de descargas.

Este módulo corresponde al módulo IA #65 del plan de implementación.
Si vacías muchos videos que fallaron, la IA analiza los logs y determina 
si el error es de la URL o si necesitas actualizar el motor de descargas.

Filosofía para principiantes:
Este módulo es como un "mecánico de diagnóstico" que no solo te dice 
"algo falló", sino que te dice exactamente POR QUÉ falló y QUÉ hacer al respecto.
En lugar de adivinar si el problema es tu internet, el sitio web, o tu software,
te da un diagnóstico preciso: "El 80% de los fallos son por timeout de red - 
considera aumentar el retraso entre requests" o "Todos los fallos son de 
videos privados - necesitas autenticación".

Caso de uso real:
================
Vas a vaciar la cola y 15 de 20 videos fallan. En lugar de pensar "¿Qué pasó?",
este módulo analiza los patrones de error y te dice: 
"Análisis de errores: 70% timeout de red (posible necesidad de aumentar delays), 
20% video no disponible (posible eliminación de contenido), 10% auth required 
(posible necesidad de credenciales). Recomendación: Aumentar retraso entre 
requests a 3 segundos y revisar credenciales de acceso."

Así pasas de la adivinanza a la acción precisa basada en análisis de patrones.
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from collections import Counter
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class ErrorAnalysisResult:
    """Resultado del análisis de errores sistémicos."""
    total_failed: int
    error_patterns: Dict[str, int]  # tipo de error -> frecuencia
    root_cause: str  # causa raíz identificada
    is_systemic: bool  # si es un problema sistémico vs URLs individuales
    recommended_action: str  # qué hacer para solucionarlo
    confidence_score: float  # nivel de confianza (0-1)
    detailed_messages: List[str]  # mensajes específicos para el usuario


class SystemicErrorDetector:
    """
    Analiza errores sistémicos cuando muchos videos fallan.
    
    Este módulo implementa la funcionalidad de:
    - Detección de Errores Sistémicos (del IA.txt)
    - Analiza logs para determinar si error es de URL o motor de descargas
    - Recomienda acciones específicas para resolver el problema
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        """
        Inicializa el detector de errores sistémicos.
        
        Args:
            ai_client: Cliente IA para análisis profundo. Si es None, usa fallback.
        """
        self.ai_client = ai_client or OllamaAIClient()
        
        # Patrones de error conocidos y sus significados
        self.error_patterns = {
            r'timeout|Timeout|TIMEOUT': ('network_timeout', 'Timeout de red'),
            r'429|rate.*limit|Rate.*Limit': ('rate_limit', 'Límite de tasa excedido'),
            r'403|Forbidden|forbidden': ('auth_required', 'Autenticación requerida'),
            r'404|Not.*Found|not.*found': ('video_unavailable', 'Video no disponible'),
            r'410|Gone|gone': ('video_removed', 'Video eliminado permanentemente'),
            r'connection|Connection|CONNECTION': ('network_connection', 'Error de conexión'),
            r'private|Private|PRIVATE': ('private_video', 'Video privado'),
            r'unavailable|Unavailable|UNAVAILABLE': ('video_unavailable', 'Video no disponible'),
            r'embed_iframe|Embed.*IFrame': ('embed_restricted', 'Restricción de incrustación'),
            r'sign in|Sign in|SIGN.*IN': ('auth_required', 'Se requiere autenticación'),
            r'age.*restricted|Age.*Restricted': ('age_restricted', 'Contenido con restricción de edad'),
            r'members.*only|Members.*Only': ('members_only', 'Contenido solo para miembros'),
            r'premium.*required|Premium.*Required': ('premium_required', 'Requiere suscripción premium'),
            r'video.*not.*available|Video.*Not.*Available': ('video_unavailable', 'Video no disponible')
        }
        
        logger.info("SystemicErrorDetector inicializado")

    def analyze_systemic_errors(
        self,
        failed_items: List[Any],
        error_messages: Optional[List[str]] = None,
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> ErrorAnalysisResult:
        """
        Analiza si hay patrones sistémicos en los errores de fallo.
        
        Args:
            failed_items: Lista de items que fallaron.
            error_messages: Mensajes de error específicos (si están disponibles).
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            ErrorAnalysisResult con el análisis de errores sistémicos.
        """
        try:
            if not failed_items:
                return self._empty_result()
            
            # Recopilar mensajes de error
            messages = self._collect_error_messages(
                failed_items, error_messages, metadata_map
            )
            
            if not messages:
                return self._empty_result()
            
            # Analizar patrones de error
            error_patterns = self._analyze_error_patterns(messages)
            
            # Determinar si es sistémico
            is_systemic, root_cause = self._determine_if_systemic(error_patterns, len(failed_items))
            
            # Generar recomendación de acción
            recommended_action = self._generate_recommendation(
                error_patterns, is_systemic, root_cause
            )
            
            # Generar mensajes detallados
            detailed_messages = self._generate_detailed_messages(
                error_patterns, len(failed_items)
            )
            
            # Calcular confianza
            confidence = self._calculate_confidence(
                error_patterns, len(failed_items), len(messages)
            )
            
            return ErrorAnalysisResult(
                total_failed=len(failed_items),
                error_patterns=error_patterns,
                root_cause=root_cause,
                is_systemic=is_systemic,
                recommended_action=recommended_action,
                confidence_score=confidence,
                detailed_messages=detailed_messages
            )
            
        except Exception as e:
            logger.error(f"Error analizando errores sistémicos: {e}")
            return self._empty_result()

    def _collect_error_messages(
        self,
        failed_items: List[Any],
        error_messages: Optional[List[str]],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> List[str]:
        """Recopila mensajes de error de las fuentes disponibles."""
        messages = []
        
        # Si se proporcionaron mensajes explícitos, usarlos
        if error_messages:
            messages.extend([str(msg) for msg in error_messages if msg])
        
        # Extraer mensajes de los items
        for item in failed_items:
            url = self._extract_url(item)
            error_msg = ""
            
            # Intentar obtener mensaje de metadata
            if metadata_map and url in metadata_map:
                error_msg = metadata_map[url].get('last_error', '') or \
                           metadata_map[url].get('error', '')
            
            # Intentar obtener del item directamente
            if not error_msg:
                if hasattr(item, 'last_error'):
                    error_msg = item.last_error
                elif hasattr(item, 'error'):
                    error_msg = item.error
                elif isinstance(item, dict):
                    error_msg = item.get('last_error', '') or item.get('error', '')
            
            if error_msg and error_msg.strip():
                messages.append(error_msg.strip())
        
        return messages

    def _analyze_error_patterns(self, messages: List[str]) -> Dict[str, int]:
        """Analiza los mensajes de error para identificar patrones."""
        pattern_counts = Counter()
        
        for message in messages:
            message_lower = message.lower()
            
            # Verificar cada patrón conocido
            for pattern_regex, (error_type, description) in self.error_patterns.items():
                if re.search(pattern_regex, message_lower, re.IGNORECASE):
                    pattern_counts[error_type] += 1
                    break  # Solo contar una vez por mensaje
            
            # Si no coincide con ningún patrón conocido, clasificarlo como desconocido
            if not any(re.search(pattern_regex, message_lower, re.IGNORECASE) 
                      for pattern_regex in self.error_patterns.keys()):
                pattern_counts['unknown_error'] += 1
        
        return dict(pattern_counts)

    def _determine_if_systemic(
        self,
        error_patterns: Dict[str, int],
        total_failed: int
    ) -> Tuple[bool, str]:
        """
        Determina si los errores indican un problema sistémico.
        
        Returns:
            Tupla (es_sistémico, causa_raíz)
        """
        if not error_patterns or total_failed == 0:
            return False, "No hay errores para analizar"
        
        # Un error se considera sistémico si:
        # 1. Un tipo de error representa más del 50% de los fallos, O
        # 2. Hay múltiples tipos de errores que juntos representan más del 70%
        
        sorted_patterns = sorted(error_patterns.items(), key=lambda x: x[1], reverse=True)
        
        # Caso 1: Un solo tipo de error dominante
        if sorted_patterns:
            top_error_type, top_error_count = sorted_patterns[0]
            if top_error_count / total_failed > 0.5:
                return True, self._get_error_description(top_error_type)
        
        # Caso 2: Múltiples errores que juntos son mayoría significativa
        if len(sorted_patterns) >= 2:
            top_two_count = sorted_patterns[0][1] + sorted_patterns[1][1]
            if top_two_count / total_failed > 0.7:
                # Determinar si son relacionados (ej: varios tipos de errores de red)
                related_errors = self._are_errors_related(
                    [sorted_patterns[0][0], sorted_patterns[1][0]]
                )
                if related_errors:
                    combined_desc = self._get_combined_error_description(
                        sorted_patterns[0][0], sorted_patterns[1][0]
                    )
                    return True, combined_desc
        
        # Si llegamos aquí, probablemente sean errores individuales de URL
        return False, "Errores parecen ser individuales de URLs específicas"

    def _are_errors_related(self, error_types: List[str]) -> bool:
        """Determina si varios tipos de errores están relacionados."""
        # Grupos de errores relacionados
        related_groups = [
            ['network_timeout', 'network_connection'],  # Errores de red
            ['auth_required', 'private_video'],         # Problemas de acceso
            ['video_unavailable', 'video_removed'],     # Videos no disponibles
            ['rate_limit'],                             # Límite de tasa (solo uno, pero es sistémico por definición)
        ]
        
        for group in related_groups:
            if all(error_type in group for error_type in error_types):
                return True
        
        # El rate limit por sí solo es considerado sistémico
        if 'rate_limit' in error_types and len(error_types) == 1:
            return True
            
        return False

    def _get_combined_error_description(self, error_type1: str, error_type2: str) -> str:
        """Obtiene una descripción combinada para tipos de error relacionados."""
        desc1 = self._get_error_description(error_type1)
        desc2 = self._get_error_description(error_type2)
        return f"{desc1} y {desc2}"

    def _get_error_description(self, error_type: str) -> str:
        """Obtiene la descripción legible de un tipo de error."""
        description_map = {
            'network_timeout': 'Timeout de red (posible necesidad de aumentar delays)',
            'network_connection': 'Error de conexión de red',
            'rate_limit': 'Límite de tasa de YouTube excedido (429)',
            'auth_required': 'Autenticación requerida',
            'video_unavailable': 'Video no disponible o eliminado',
            'video_removed': 'Video eliminado permanentemente',
            'private_video': 'Video privado',
            'embed_restricted': 'Restricción de incrustación de video',
            'age_restricted': 'Contenido con restricción de edad',
            'members_only': 'Contenido solo para miembros',
            'premium_required': 'Requiere suscripción premium',
            'unknown_error': 'Error desconocido o no clasificado'
        }
        
        return description_map.get(error_type, f'Error tipo: {error_type}')

    def _generate_recommendation(
        self,
        error_patterns: Dict[str, int],
        is_systemic: bool,
        root_cause: str
    ) -> str:
        """Genera recomendación de acción basada en el análisis."""
        if not is_systemic:
            return ("Los errores parecen ser individuales de URLs específicas. "
                    "Revisar cada video fallado para determinar si el problema "
                    "es permanente (video eliminado) o temporal (problema transitorio).")
        
        # Recomendaciones específicas por tipo de error raíz
        recommendations = {
            'network_timeout': ("Aumentar el retraso entre requests a 2-3 segundos "
                              "y considerar usar exponential backoff para manejar "
                              "mejor las fluctuaciones de la red."),
            'network_connection': ("Verificar la conectividad de red y considerar "
                                 "usar una conexión más estable o reconectar "
                                 "el adaptador de red si los problemas persisten."),
            'rate_limit': ("Reducir la frecuencia de requests o implementar "
                          "un mecanismo de rate limiting interno para respetar "
                          "los límites de YouTube (máximo 1 request por segundo "
                          "en condiciones normales)."),
            'auth_required': ("Revisar y actualizar credenciales de acceso si "
                            "se requiere autenticación, o considerar usar "
                            "una cuenta de servicio con permisos adecuados."),
            'video_unavailable': ("Verificar si los videos fueron eliminados o "
                               "si cambian a estado privado. Considerar eliminar "
                               "de forma permanente los videos no disponibles "
                               "de la cola para evitar intentos fallidos futuros."),
            'video_removed': ("Los videos han sido eliminados permanentemente "
                            "de YouTube. Se recomienda eliminarlos de la cola "
                            "ya no estarán disponibles nuevamente."),
            'private_video': ("Estos videos requieren autenticación para acceder. "
                           "Considerar si se necesita acceso a cuentas específicas "
                           "o si estos videos deben ser removidos de la cola."),
            'embed_restricted': ("El propietario del video ha restringido su "
                              "incrustación en otros sitios. Estos videos solo "
                              "pueden verse directamente en YouTube."),
            'age_restricted': ("Estos videos requieren verificación de edad. "
                             "Considerar si se necesita autenticación para acceder "
                             "o si el contenido no es apropiado para el contexto actual."),
            'members_only': ("Estos videos están disponibles solo para miembros "
                          "de un canal específico. Verificar si se tiene acceso "
                          "al miembro necesario o si el contenido debe ser removido."),
            'premium_required': ("Estos videos requieren una suscripción premium "
                              "a YouTube o al canal específico. Evaluar si el costo "
                              "justifica el acceso o buscar alternativas gratuitas.")
        }
        
        base_recommendation = recommendations.get(
            root_cause, 
            "Revisar los errores específicos y considerar aplicar soluciones "
            "generales de manejo de errores y reintentos."
        )
        
        # Añadir contexto sistémico
        if is_systemic:
            return f"PROBLEMA SISTÉMICO DETECTADO: {base_recommendation}"
        else:
            return base_recommendation

    def _generate_detailed_messages(
        self,
        error_patterns: Dict[str, int],
        total_failed: int
    ) -> List[str]:
        """Genera mensajes detallados para mostrar al usuario."""
        if not error_patterns or total_failed == 0:
            return ["No hay errores para analizar"]
        
        messages = []
        sorted_patterns = sorted(error_patterns.items(), key=lambda x: x[1], reverse=True)
        
        for error_type, count in sorted_patterns:
            percentage = (count / total_failed) * 100
            description = self._get_error_description(error_type)
            messages.append(
                f"- {description}: {count} ocurrencias ({percentage:.1f}%)"
            )
        
        # Añadir resumen
        messages.insert(0, f"Análisis de {total_failed} errores fallidos:")
        messages.append(f"Total de patrones únicos identificados: {len(error_patterns)}")
        
        return messages

    def _calculate_confidence(
        self,
        error_patterns: Dict[str, int],
        total_failed: int,
        total_messages: int
    ) -> float:
        """Calcula el nivel de confianza en el análisis."""
        if total_failed == 0 or total_messages == 0:
            return 0.0
        
        # Factores que aumentan la confianza:
        # 1. Proporción de mensajes con respecto a items fallidos
        # 2. Claridad en los patrones (un patrón dominante)
        # 3. Número total de muestras
        
        message_ratio = min(1.0, total_messages / total_failed) if total_failed > 0 else 0
        
        # Claridad de patrón: cuán dominante es el patrón más frecuente
        if error_patterns:
            max_count = max(error_patterns.values())
            pattern_clarity = max_count / total_failed if total_failed > 0 else 0
        else:
            pattern_clarity = 0
        
        # Factor de muestra (más muestras = más confianza)
        sample_factor = min(0.3, total_messages * 0.02)  # Máximo 0.3 para 15+ mensajes
        
        # Confidence base
        base_confidence = 0.4
        
        # Combinar factores
        confidence = base_confidence + (message_ratio * 0.3) + (pattern_clarity * 0.2) + sample_factor
        return min(confidence, 0.95)

    def _empty_result(self) -> ErrorAnalysisResult:
        """Resultado vacío cuando no hay datos para analizar."""
        return ErrorAnalysisResult(
            total_failed=0,
            error_patterns={},
            root_cause="No hay errores para analizar",
            is_systemic=False,
            recommended_action="No hay análisis posible sin datos de error",
            confidence_score=0.0,
            detailed_messages=["No hay errores para analizar"]
        )

    def _extract_url(self, item: Any) -> str:
        """Extrae la URL de un item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''


def create_systemic_error_detector() -> SystemicErrorDetector:
    """Factory function."""
    return SystemicErrorDetector()