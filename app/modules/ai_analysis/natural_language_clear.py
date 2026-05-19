"""
Natural Language Clear - Módulo 66 (IA)
======================================
Permite vaciar la cola mediante comandos de lenguaje natural.

Este módulo corresponde al módulo IA #66 del plan de implementación.
Permitir vaciar la cola mediante comandos como: 
"Ollama, vacía todos los videos de menos de 10 minutos que hablen de vlogs personales".

Filosofía para principiantes:
Este módulo es como tener un "asistente personal" al que puedes hablar 
normalmente para gestionar tu cola. En lugar de tener que navegar por 
menús complejos o recordar comandos específicos, simplemente le dices 
en lenguaje natural lo que quieres hacer y él lo entiende y ejecuta.

Caso de uso real:
================
En lugar de tener que:
1. Hacer click en el botón de vaciado
2. Navegar por un menú complejo de opciones
3. Seleccionar "Menos de 10 minutos" 
4. Filtrar por categoría "vlogs personales"
5. Confirmar la acción

Simplemente le dices a tu asistente: 
"Ollama, vacía todos los videos de menos de 10 minutos que hablen de vlogs personales"
Y él entiende exactamente qué quieres hacer y lo ejecuta.

Esto hace que la interfaz sea mucho más accesible, especialmente para 
usuarios que no son técnicos o que prefieren la interacción conversacional.
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class NLCommandResult:
    """Resultado del procesamiento de comando de lenguaje natural."""
    command_understood: bool
    action_type: str  # clear, filter, protect, etc.
    parameters: Dict[str, Any]
    confidence_score: float
    response_message: str
    suggested_confirmation: str  # qué mostrar al usuario para confirmar


class NaturalLanguageClear:
    """
    Procesa comandos de lenguaje natural para operaciones de cola.
    
    Este módulo implementa la funcionalidad de:
    - Comandante de Limpieza Natural (del IA.txt)
    - Permite vaciar la cola mediante comandos de lenguaje natural
    - Entiende instrucciones como "vacía videos de menos de 10 minutos sobre vlogs personales"
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        """
        Inicializa el procesador de lenguaje natural.
        
        Args:
            ai_client: Cliente IA para análisis profundo. Si es None, usa fallback.
        """
        self.ai_client = ai_client or OllamaAIClient()
        
        # Patrones de comando predefinidos para fallback
        self.command_patterns = {
            r'vaciar?\s+(.+?)\s+videos?\s+(.+)': ('clear_with_filters', self._parse_clear_command),
            r'eliminar?\s+(.+?)\s+videos?\s+(.+)': ('clear_with_filters', self._parse_clear_command),
            r'borrar?\s+(.+?)\s+videos?\s+(.+)': ('clear_with_filters', self._parse_clear_command),
            r'vaciar?\s+toda\s+la\s+cola': ('clear_all', self._parse_clear_all),
            r'eliminar?\s+toda\s+la\s+cola': ('clear_all', self._parse_clear_all),
            r'vaciar?\s+los?\s+(.+?)\s+más\s+antiguos': ('clear_oldest', self._parse_clear_oldest),
            r'vaciar?\s+los?\s+(.+?)\s+fallidos': ('clear_failed', self._parse_clear_failed),
            r'vaciar?\s+los?\s+(.+?)\s+pendientes': ('clear_pending', self._parse_clear_pending),
            r'vaciar?\s+solo\s+los?\s+(.+?)\s+videos?': ('clear_with_filters', self._parse_clear_command),
        }
        
        logger.info("NaturalLanguageClear inicializado")

    def process_command(
        self,
        command_text: str,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> NLCommandResult:
        """
        Procesa un comando de lenguaje natural para operaciones de cola.
        
        Args:
            command_text: Texto del comando en lenguaje natural.
            items: Lista de items actuales en la cola.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            NLCommandResult con la interpretación del comando.
        """
        try:
            if not command_text or not command_text.strip():
                return self._empty_result()
            
            command_clean = command_text.strip().lower()
            
            # Intentar comprensión con IA primero
            if self.ai_client.is_available():
                try:
                    result = self._process_with_ai(command_clean, items, metadata_map)
                    if result.command_understood:
                        return result
                except Exception as e:
                    logger.warning(f"Error en procesamiento IA, usando fallback: {e}")
            
            # Usar fallback basado en patrones
            return self._process_with_fallback(command_clean, items, metadata_map)
            
        except Exception as e:
            logger.error(f"Error procesando comando de lenguaje natural: {e}")
            return self._empty_result()

    def _process_with_ai(
        self,
        command: str,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Procesa el comando usando IA."""
        try:
            # Preparar contexto de la cola actual
            queue_context = self._get_queue_context_summary(items, metadata_map)
            
            prompt = f"""
Eres un asistente especializado en gestión de colas de descarga de videos. 
Tu tarea es interpretar comandos de lenguaje natural para realizar acciones 
sobre una cola de videos.

Contexto actual de la cola:
{queue_context}

Comando del usuario: "{command}"

Interpreta el comando y determina:
1. ¿Qué acción se quiere realizar? (vaciar, filtrar, proteger, etc.)
2. ¿Qué parámetros específicos se mencionan? (duración, categoría, cantidad, etc.)
3. ¿El comando está claro y es ejecutable?

Responde SOLO con JSON en este formato:
{{
  "command_understood": true/false,
  "action_type": "clear_all|clear_filtered|clear_failed|clear_pending|clear_oldest|protect_items|etc",
  "parameters": {{
    "duration_max": null o número de segundos,
    "duration_min": null o número de segundos,
    "category": null o texto de categoría,
    "count": null o número de items,
    "percentage": null o porcentaje,
    "keywords": null o lista de palabras clave,
    "protected": true/false,
    "etc": ...
  }},
  "confidence_score": 0.0-1.0,
  "response_message": "Mensaje de confirmación o aclaración para mostrar al usuario",
  "suggested_confirmation": "Texto sugerido para mostrar en un diálogo de confirmación"
}}

Si no entiendes el comando o es ambiguo, establece "command_understood": false y proporciona 
un mensaje de aclaración en "response_message".
"""
            
            response = self.ai_client.generate(
                prompt=prompt,
                system="Eres un experto en procesamiento de lenguaje natural para interfaces de usuario. "
                       "Interpretes comandos humanos y los conviertes en acciones estructuradas que "
                       "una aplicación puede ejecutar.",
                temperature=0.3
            )
            
            # Procesar respuesta JSON
            import json
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return NLCommandResult(
                    command_understood=bool(data.get('command_understood', False)),
                    action_type=str(data.get('action_type', 'unknown')),
                    parameters=data.get('parameters', {}),
                    confidence_score=float(data.get('confidence_score', 0.0)),
                    response_message=str(data.get('response_message', '')),
                    suggested_confirmation=str(data.get('suggested_confirmation', ''))
                )
            else:
                logger.warning("No se pudo parsear respuesta JSON de IA")
                return self._process_with_fallback(command, items, metadata_map)
                
        except Exception as e:
            logger.warning(f"Error en procesamiento IA: {e}")
            return self._process_with_fallback(command, items, metadata_map)

    def _process_with_fallback(
        self,
        command: str,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Procesa el comando usando patrones predefinidos (fallback)."""
        # Intentar coincidir con cada patrón
        for pattern, (action_type, parser_func) in self.command_patterns.items():
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                try:
                    return parser_func(match, items, metadata_map)
                except Exception as e:
                    logger.warning(f"Error en parser {parser_func.__name__}: {e}")
                    continue
        
        # Si no coincide con ningún patrón, intentar interpretación semántica básica
        return self._interpret_semantically(command, items, metadata_map)

    def _parse_clear_command(
        self,
        match: re.Match,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Parsea comandos de vaciado con filtros."""
        # Grupo 1: calificador (menos de, más de, aproximadamente, etc.)
        # Grupo 2: descripción del filtro
        qualifier = match.group(1).strip() if match.group(1) else ""
        description = match.group(2).strip() if match.group(2) else ""
        
        parameters = {}
        
        # Analizar calificador y descripción para extraer parámetros
        full_text = f"{qualifier} {description}".strip()
        
        # Buscar menciones de duración
        duration_match = re.search(r'(\d+)\s*minutos?|(\d+)\s*segundos?|menos\s+de\s+(\d+)\s*min|more\s+than\s+(\d+)\s*min', full_text)
        if duration_match:
            groups = duration_match.groups()
            if groups[0]:  # X minutos
                parameters['duration_max'] = int(groups[0]) * 60
            elif groups[1]:  # X segundos
                parameters['duration_max'] = int(groups[1])
            elif groups[2]:  # menos de X minutos
                parameters['duration_max'] = int(groups[2]) * 60
            elif groups[3]:  # more than X minutes (no aplicable para vaciado, pero lo capturamos)
                parameters['duration_min'] = int(groups[3]) * 60
        
        # Buscar menciones de cantidad o porcentaje
        count_match = re.search(r'(\d+)\s*%|(\d+)\s*videos?|(\d+)\s*items?', full_text)
        if count_match:
            groups = count_match.groups()
            if groups[0]:  # X%
                parameters['percentage'] = int(groups[0])
            elif groups[1]:  # X videos
                parameters['count'] = int(groups[1])
            elif groups[2]:  # X items
                parameters['count'] = int(groups[2])
        
        # Detectar palabras clave de categorías
        categories = ['vlog', 'vlogs', 'personal', 'tutorial', 'educación', 'educational', 
                     'noticias', 'news', 'deporte', 'sports', 'entretenimiento', 'entertainment',
                     'música', 'music', 'juego', 'game', 'tecnología', 'technology', 'programación',
                     'programming', 'negocios', 'business', 'finanzas', 'finance', 'salud', 'health']
        
        found_categories = [cat for cat in categories if cat in full_text]
        if found_categories:
            parameters['category'] = found_categories[0]
        
        # Detectar intención de proteger vs vaciar
        if 'excepto' in command or 'salvo' in command or 'mantener' in command:
            parameters['protect_instead_of_clear'] = True
        else:
            parameters['protect_instead_of_clear'] = False
        
        # Construir mensaje de respuesta
        if parameters:
            param_desc = []
            if 'duration_max' in parameters:
                mins = parameters['duration_max'] // 60
                secs = parameters['duration_max'] % 60
                if mins > 0 and secs > 0:
                    param_desc.append(f"{mins}m {secs}s")
                elif mins > 0:
                    param_desc.append(f"{mins}m")
                else:
                    param_desc.append(f"{secs}s")
            
            if 'percentage' in parameters:
                param_desc.append(f"{parameters['percentage']}%")
            elif 'count' in parameters:
                param_desc.append(f"{parameters['count']} items")
            
            if 'category' in parameters:
                param_desc.append(f"categoría '{parameters['category']}'")
            
            action_word = "mantener" if parameters.get('protect_instead_of_clear', False) else "vaciar"
            response_msg = f"Entendido: {action_word} {', '.join(param_desc)}"
            suggested_confirmation = f"¿Confirmas que quieres {action_word} estos items?"
        else:
            response_msg = f"Comando reconocido: {command}"
            suggested_confirmation = "¿Confirmas esta acción?"
        
        return NLCommandResult(
            command_understood=True,
            action_type="clear_with_filters",
            parameters=parameters,
            confidence_score=0.7,  # Confianza moderada para fallback
            response_message=response_msg,
            suggested_confirmation=suggested_confirmation
        )

    def _parse_clear_all(
        self,
        match: re.Match,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Parsea comandos de vaciado total."""
        return NLCommandResult(
            command_understood=True,
            action_type="clear_all",
            parameters={},
            confidence_score=0.95,
            response_message="Entendido: vaciar toda la cola",
            suggested_confirmation="¿Confirmas que quieres vaciar COMPLETAMENTE la cola?"
        )

    def _parse_clear_oldest(
        self,
        match: re.Match,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Parsea comandos de vaciado de los más antiguos."""
        # Extraer cantidad o porcentaje si se especifica
        qualifier = match.group(1).strip() if match.group(1) else ""
        
        parameters = {}
        
        # Buscar porcentaje
        percent_match = re.search(r'(\d+)\s*%', qualifier)
        if percent_match:
            parameters['percentage'] = int(percent_match.group(1))
        else:
            # Buscar cantidad
            count_match = re.search(r'(\d+)\s*(?:videos?|items?)', qualifier)
            if count_match:
                parameters['count'] = int(count_match.group(1))
            else:
                # Por defecto, asumir 50% si no se especifica
                parameters['percentage'] = 50
        
        return NLCommandResult(
            command_understood=True,
            action_type="clear_oldest",
            parameters=parameters,
            confidence_score=0.85,
            response_message=f"Entendido: vaciar los {parameters.get('percentage', 50)}% más antiguos",
            suggested_confirmation=f"¿Confirmas que quieres vaciar el {parameters.get('percentage', 50)}% más antiguo de la cola?"
        )

    def _parse_clear_failed(
        self,
        match: re.Match,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Parsea comandos de vaciado de fallidos."""
        return NLCommandResult(
            command_understood=True,
            action_type="clear_failed",
            parameters={},
            confidence_score=0.9,
            response_message="Entendido: vaciar solo los videos fallidos",
            suggested_confirmation="¿Confirmas que quieres vaciar SOLO los videos que fallaron?"
        )

    def _parse_clear_pending(
        self,
        match: re.Match,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Parsea comandos de vaciado de pendientes."""
        return NLCommandResult(
            command_understood=True,
            action_type="clear_pending",
            parameters={},
            confidence_score=0.9,
            response_message="Entendido: vaciar solo los videos pendientes",
            suggested_confirmation="¿Confirmas que quieres vaciar SOLO los videos pendientes de descarga?"
        )

    def _interpret_semantically(
        self,
        command: str,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> NLCommandResult:
        """Intenta una interpretación semántica básica cuando no coinciden patrones."""
        # Palabras clave que indican intención de vaciar
        clear_keywords = ['vaciar', 'eliminar', 'borrar', 'limpiar', 'quitar', 'remove', 'delete', 'clear']
        
        # Palabras clave que indican filtros comunes
        filter_keywords = {
            'fallidos': 'clear_failed',
            'pendientes': 'clear_pending', 
            'antiguos': 'clear_oldest',
            'recién': 'clear_newest',
            'nuevos': 'clear_newest'
        }
        
        command_lower = command.lower()
        
        # Verificar si es claramente un comando de vaciado
        is_clear_command = any(keyword in command_lower for keyword in clear_keywords)
        
        if is_clear_command:
            # Buscar filtros específicos
            action_type = "clear_all"  # por defecto
            parameters = {}
            
            for keyword, action in filter_keywords.items():
                if keyword in command_lower:
                    action_type = action
                    break
            
            # Si es clear_oldest, intentar extraer porcentaje
            if action_type == "clear_oldest":
                percent_match = re.search(r'(\d+)\s*%', command)
                if percent_match:
                    parameters['percentage'] = int(percent_match.group(1))
                else:
                    parameters['percentage'] = 50  # valor por defecto
            
            # Construir respuesta
            action_names = {
                'clear_all': 'vaciar toda la cola',
                'clear_failed': 'vaciar solo los fallidos',
                'clear_pending': 'vaciar solo los pendientes',
                'clear_oldest': f'vaciar el {parameters.get("percentage", 50)}% más antiguo',
                'clear_newest': f'vaciar el {parameters.get("percentage", 50)}% más reciente'
            }
            
            action_desc = action_names.get(action_type, "realizar acción especificada")
            
            return NLCommandResult(
                command_understood=True,
                action_type=action_type,
                parameters=parameters,
                confidence_score=0.6,  # Confianza baja para interpretación semántica
                response_message=f"Entendido: {action_desc}",
                suggested_confirmation=f"¿Confirmas que quieres {action_desc}?"
            )
        else:
            return self._empty_result()

    def _get_queue_context_summary(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> str:
        """Obtiene un resumen del contexto de la cola para el prompt de IA."""
        if not items:
            return "La cola está vacía."
        
        # Información básica
        total_items = len(items)
        
        # Intentar obtener algunos detalles de muestra
        sample_details = []
        count = 0
        
        for item in items[:3]:  # Máximo 3 items de muestra
            url = self._extract_url(item)
            title = ""
            
            if metadata_map and url in metadata_map:
                title = metadata_map[url].get('title', '')
            elif hasattr(item, 'title'):
                title = item.title
            elif isinstance(item, dict):
                title = item.get('title', '')
            
            if title:
                sample_details.append(f"- {title[:50]}{'...' if len(title) > 50 else ''}")
                count += 1
        
        context = f"Cola con {total_items} items."
        if sample_details:
            context += f"\nMuestra de contenido:\n" + "\n".join(sample_details)
        
        return context

    def _empty_result(self) -> NLCommandResult:
        """Resultado vacío cuando no se puede procesar el comando."""
        return NLCommandResult(
            command_understood=False,
            action_type="unknown",
            parameters={},
            confidence_score=0.0,
            response_message="No entendí el comando. Por favor, intenta de nuevo con frases como: "
                           "'vaciar videos de menos de 10 minutos' o "
                           "'eliminar los fallidos' o "
                           "'vaciar la mitad más antigua'",
            suggested_confirmation="Por favor, reformula tu comando"
        )

    def _extract_url(self, item: Any) -> str:
        """Extrae la URL de un item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''


def create_natural_language_clear() -> NaturalLanguageClear:
    """Factory function."""
    return NaturalLanguageClear()