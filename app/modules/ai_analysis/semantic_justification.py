"""
Semantic Justification - Módulo 62 (IA)
======================================
Vincula la justificación de la acción de vaciado con reportes de eficiencia.

Este módulo corresponde al módulo IA #62 del plan de implementación.
El sistema pide una razón breve y la IA la vincula al reporte de eficiencia 
(ej: "Contenido obsoleto" vs "Error de red").

Filosofía para principiantes:
Este módulo es como un "contable de acciones" que no solo registra qué 
hiciste, sino por qué lo hiciste y qué impacto tuvo. En lugar de solo 
loggear "Usuario borró 50 videos", te dice "Usuario borró 50 videos 
porque estaban obsoletos, ahorrando 2GB y evitando 3 horas de procesamiento 
inútil".

Caso de uso real:
================
Cuando vas a vaciar la cola, en lugar de solo preguntar "¿Estás seguro?",
este módulo te pide: "¿Por qué quieres vaciar la cola?" 
Tú respondes: "Contenido obsoleto" 
Y el sistema responde: "Justificación vinculada al reporte de eficiencia: 
'Has descartado aproximadamente 14 horas de contenido sobre Estrategias 
Amazon Ads obsoletas que ya no generan ROI'."

Así conectas tu intención con el impacto real, creando un ciclo de 
mejora continua en tus decisiones de gestión de contenido.
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient
from app.modules.ai_analysis.loss_executive_summary import LossExecutiveSummary

logger = logging.getLogger(__name__)


@dataclass
class SemanticJustificationResult:
    """Resultado de la justificación semántica."""
    user_reason: str
    ia_interpretation: str
    efficiency_report: str
    combined_message: str
    confidence_score: float
    action_validated: bool  # Si la IA valida que la razón hace sentido


class SemanticJustification:
    """
    Vincula la justificación de la acción con reportes de eficiencia.
    
    Este módulo implementa la funcionalidad de:
    - Justificación Semántica de Acción (del IA.txt)
    - Pide razón breve y la IA la vincula al reporte de eficiencia
    - Crea un ciclo de retroalimentación sobre decisiones de vaciado
    """

    def __init__(self, 
                 ai_client: Optional[OllamaAIClient] = None,
                 loss_summary_module: Optional[LossExecutiveSummary] = None):
        """
        Inicializa el justificador semántico.
        
        Args:
            ai_client: Cliente IA para análisis profundo.
            loss_summary_module: Módulo de resumen de pérdida para generar reportes.
        """
        self.ai_client = ai_client or OllamaAIClient()
        self.loss_summary = loss_summary_module or LossExecutiveSummary()
        logger.info("SemanticJustification inicializado")

    def justify_action(
        self,
        user_reason: str,
        items_to_clear: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> SemanticJustificationResult:
        """
        Vincula la razón del usuario con un reporte de eficiencia.
        
        Args:
            user_reason: Razón proporcionada por el usuario (ej: "Contenido obsoleto").
            items_to_clear: Lista de items que se van a borrar.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            SemanticJustificationResult con la justificación vinculada.
        """
        try:
            if not user_reason or not user_reason.strip():
                return self._empty_result()
            
            # Generar reporte de pérdida/pérdida evitada
            loss_result = self.loss_summary.generate_loss_summary(
                items_to_clear, metadata_map
            )
            
            # Si la IA está disponible, generar interpretación y vinculación
            if self.ai_client.is_available():
                ia_interpretation = self._generate_ai_justification(
                    user_reason, loss_result, items_to_clear, metadata_map
                )
                efficiency_report = loss_result.summary_paragraph
                combined_message = f"Justificación: '{user_reason}' → {ia_interpretation}"
                action_validated = self._validate_action_sense(
                    user_reason, loss_result, items_to_clear
                )
                confidence_score = 0.85
            else:
                # Fallback cuando IA no está disponible
                ia_interpretation = self._generate_fallback_justification(
                    user_reason, loss_result
                )
                efficiency_report = loss_result.summary_paragraph
                combined_message = f"Razón: {user_reason}. Impacto: {efficiency_report}"
                action_validated = True  # Asumir válido en fallback
                confidence_score = 0.6
            
            return SemanticJustificationResult(
                user_reason=user_reason.strip(),
                ia_interpretation=ia_interpretation,
                efficiency_report=efficiency_report,
                combined_message=combined_message,
                confidence_score=confidence_score,
                action_validated=action_validated
            )
            
        except Exception as e:
            logger.error(f"Error en justificación semántica: {e}")
            return self._empty_result()

    def _generate_ai_justification(
        self,
        user_reason: str,
        loss_result: LossExecutiveSummary,
        items_to_clear: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> str:
        """Genera justificación usando IA."""
        try:
            # Preparar contexto para el prompt
            items_count = len(items_to_clear)
            loss_summary = loss_result.summary_paragraph
            
            prompt = f"""
Eres un experto en análisis de productividad y justificación de acciones. 
Tu tarea es vincular la razón proporcionada por un usuario para una acción 
de gestión de contenido con el impacto real de esa acción.

Razón del usuario: "{user_reason}"
Impacto de la acción (según análisis): "{loss_summary}"
Contexto: Se van a borrar {items_count} items de una cola de descargas.

Genera una justificación semántica que vincule la razón del usuario con 
el reporte de eficiencia, explicando por qué esa razón tiene sentido 
desde una perspectiva de productividad y gestión del conocimiento.

La respuesta debe ser:
1. En español
2. Máximo 2 oraciones
3. Conectar directamente la razón con el impacto
4. Sonar natural y persuasiva

Ejemplos de buena vinculación:
- Si el usuario dice "Contenido obsoleto" y el reporte dice 
  "Has descartado 14 horas de contenido sobre Estrategias Amazon Ads", 
  la vinculación podría ser: "Eliminar contenido obsoleto sobre estrategias 
  de Amazon Ads evita usar información desactualizada que podría llevar 
  a decisiones de marketing erróneas."
- Si el usuario dice "Error de red" y el reporte muestra poca pérdida, 
  la vinculación podría ser: "Corregir errores de red temporales previene 
  intentos fallidos futuros y mantiene la cola limpia para contenido válido."

Ahora genera la vinculación para:
Razón: "{user_reason}"
Impacto: "{loss_summary}"
"""
            
            response = self.ai_client.generate(
                prompt=prompt,
                system="Eres un experto en justificación de decisiones y análisis de productividad. "
                       "Vinculas acciones humanas con su impacto real en términos de eficiencia, "
                       "conocimiento y productividad.",
                temperature=0.4
            )
            
            # Limpiar la respuesta
            justification = response.strip()
            # Asegurar que sea una o dos oraciones razonables
            if justification and not justification.endswith('.'):
                justification += '.'
            return justification
            
        except Exception as e:
            logger.warning(f"Error en justificación IA, usando fallback: {e}")
            return self._generate_fallback_justification(user_reason, loss_result)

    def _generate_fallback_justification(
        self,
        user_reason: str,
        loss_result: LossExecutiveSummary
    ) -> str:
        """Genera justificación de fallback cuando IA no está disponible."""
        reason_lower = user_reason.lower().strip()
        
        # Mapeo de razones comunes a justificaciones
        justification_map = {
            'obsoleto': f"Eliminar contenido obsoleto evita la difusión de información desactualizada.",
            'obsolete': f"Removing outdated content prevents the spread of outdated information.",
            'error': f"Corregir errores previene intentos fallidos futuros y mantiene la calidad de la cola.",
            'error de red': f"Abordar errores de red reduce la frustración y mejora la experiencia de descarga.",
            'baja calidad': f"Eliminar contenido de baja calidad eleva el estándar general de tu base de conocimiento.",
            'espacio': f"Liberar espacio de almacenamiento permite alojar contenido más valioso y reciente.",
            'relevante': f"Enfocarse en contenido relevante mejora la señal-ruido de tu información.",
            'duplicado': f"Eliminar duplicados optimiza el almacenamiento y evita confusiones de versionado.",
            'antiguo': f"Rotar contenido antiguo hace espacio para perspectivas y información más actuales."
        }
        
        justification = "Acción justificada según el motivo proporcionado."
        for key, value in justification_map.items():
            if key in reason_lower:
                justification = value
                break
        
        # Añadir contexto del impacto si está disponible
        if loss_result.total_items > 0:
            justification += f" Este acción afecta a {loss_result.total_items} items."
        
        return justification

    def _validate_action_sense(
        self,
        user_reason: str,
        loss_result: LossExecutiveSummary,
        items_to_clear: List[Any]
    ) -> bool:
        """
        Valida si la razón del usuario tiene sentido dado el impacto.
        
        Returns:
            True si la razón parece apropiada para el impacto observado.
        """
        try:
            reason_lower = user_reason.lower().strip()
            items_count = len(items_to_clear)
            
            # Reglas básicas de validación
            if items_count == 0:
                return False  # No hay acción que validar
            
            # Si dice que es por error pero no hay pérdida significativa, podría ser válido
            if 'error' in reason_lower and loss_result.total_duration_hours < 1.0:
                return True  # Corregir errores menores es válido
            
            # Si dice que es por espacio y hay significativo ahorro de espacio, es válido
            if 'espacio' in reason_lower or 'space' in reason_lower:
                return loss_result.total_size_gb > 0.1  # Al menos 100MB
            
            # Si dice que es por obsoleto/antiguo y hay contenido, suele ser válido
            if any(word in reason_lower for word in ['obsoleto', 'obsolete', 'antiguo', 'viejo', 'old']):
                return items_count > 0
            
            # Si dice que es por calidad baja y hay items, suele ser válido
            if any(word in reason_lower for word in ['calidad', 'quality', 'baja', 'low']):
                return items_count > 0
            
            # Por defecto, asumir que la razón tiene sentido si no es obviamente contradictoria
            return True
            
        except Exception as e:
            logger.warning(f"Error validando sentido de la acción: {e}")
            return True  # En caso de error, asumir válido para no bloquear al usuario

    def _empty_result(self) -> SemanticJustificationResult:
        """Resultado vacío."""
        return SemanticJustificationResult(
            user_reason="",
            ia_interpretation="No se proporcionó razón para justificar",
            efficiency_report="No hay análisis de pérdida disponible",
            combined_message="No se puede generar justificación sin razón",
            confidence_score=0.0,
            action_validated=False
        )


def create_semantic_justification() -> SemanticJustification:
    """Factory function."""
    return SemanticJustification()