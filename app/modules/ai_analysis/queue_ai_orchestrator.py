"""
Queue AI Orchestrator - Módulo IA Central
==========================================
Orquestador para módulos de análisis IA de cola.
Proporciona análisis inteligente antes de vaciar la cola.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class QueueAnalysisResult:
    """Resultado del análisis de cola."""
    critical_content_warning: str = ""
    patterns_detected: List[str] = field(default_factory=list)
    loss_summary: str = ""
    recommended_to_keep: List[str] = field(default_factory=list)
    redundancy_warnings: List[str] = field(default_factory=list)
    storage_impact: Dict[str, Any] = field(default_factory=dict)
    alternative_sources: List[str] = field(default_factory=list)
    error_analysis: Optional[Dict[str, Any]] = None
    impulsive_risk: bool = False
    preventive_impact: str = ""
    retention_suggestions: List[str] = field(default_factory=list)
    # Nuevos campos para módulos 68-70
    smart_retention_suggestions: List[str] = field(default_factory=list)
    impulsive_warning: str = ""
    deleted_summary: str = ""


class QueueAIOrchestrator:
    """
    Orquestador de análisis IA para la cola de descargas.
    
    Coordina los módulos de IA para proporcionar análisis completo
    antes de vaciar la cola.
    """

    def __init__(self, ai_client=None):
        self._ai_client = ai_client
        self._modules = {}
        self._init_modules()
        
    def _init_modules(self):
        """Inicializa los módulos IA."""
        try:
            from app.modules.ai_analysis.thematic_relevance_analyzer import ThematicRelevanceAnalyzer
            from app.modules.ai_analysis.discard_pattern_detector import DiscardPatternDetector
            from app.modules.ai_analysis.loss_executive_summary import LossExecutiveSummary
            from app.modules.ai_analysis.smart_keep_recommender import SmartKeepRecommender
            from app.modules.ai_analysis.redundancy_predictor import RedundancyPredictor
            from app.modules.ai_analysis.semantic_justification import SemanticJustification
            from app.modules.ai_analysis.storage_impact_analyzer import StorageImpactAnalyzer
            from app.modules.ai_analysis.alternative_recommender import AlternativeRecommender
            from app.modules.ai_analysis.systemic_error_detector import SystemicErrorDetector
            from app.modules.ai_analysis.natural_language_clear import NaturalLanguageClear
            from app.modules.ai_analysis.preventive_impact_analyzer import PreventiveImpactAnalyzer
            # Nuevos módulos 68-70
            from app.modules.ai_analysis.smart_retention_suggester import SmartRetentionSuggester
            from app.modules.ai_analysis.impulsive_clear_detector import ImpulsiveClearDetector
            from app.modules.ai_analysis.deleted_summary_generator import DeletedSummaryGenerator
            
            if self._ai_client:
                self._modules['thematic'] = ThematicRelevanceAnalyzer(self._ai_client)
                self._modules['patterns'] = DiscardPatternDetector(self._ai_client)
                self._modules['loss'] = LossExecutiveSummary(self._ai_client)
                self._modules['keep'] = SmartKeepRecommender(self._ai_client)
                self._modules['redundancy'] = RedundancyPredictor(self._ai_client)
                self._modules['semantic'] = SemanticJustification(self._ai_client)
                self._modules['storage'] = StorageImpactAnalyzer(self._ai_client)
                self._modules['alternative'] = AlternativeRecommender(self._ai_client)
                self._modules['systemic'] = SystemicErrorDetector(self._ai_client)
                self._modules['natural'] = NaturalLanguageClear(self._ai_client)
                self._modules['preventive'] = PreventiveImpactAnalyzer(self._ai_client)
            # Nuevos módulos 68-70
            self._modules['smart_retention'] = SmartRetentionSuggester(ai_client=self._ai_client)
            self._modules['impulsive'] = ImpulsiveClearDetector()
            self._modules['deleted_summary'] = DeletedSummaryGenerator()
            
            logger.info(f"QueueAIOrchestrator: {len(self._modules)} módulos IA inicializados")
            
        except ImportError as e:
            logger.warning(f"QueueAIOrchestrator: Módulos no disponibles: {e}")
    
    def is_available(self) -> bool:
        return len(self._modules) > 0

    def analyze_queue_before_clear(self, items: List[Any], kb_content: Optional[List[str]] = None) -> QueueAnalysisResult:
        """
        Analiza la cola antes de vaciarla.
        
        Args:
            items: Lista de items en la cola.
            kb_content: Contenido existente en la KB (para redundancia).
            
        Returns:
            QueueAnalysisResult con análisis completo.
        """
        result = QueueAnalysisResult()
        
        if not self._modules:
            return self._fallback_analysis(items)
        
        try:
            # Módulos existentes (57-67)
            if 'thematic' in self._modules:
                thematic_result = self._modules['thematic'].analyze(items)
                result.critical_content_warning = thematic_result.get('warning', '')
                result.patterns_detected = thematic_result.get('patterns', [])
            
            if 'patterns' in self._modules:
                pattern_result = self._modules['patterns'].detect(items)
                result.patterns_detected.extend(pattern_result.get('patterns', []))
            
            if 'loss' in self._modules:
                loss_result = self._modules['loss'].generate_summary(items)
                result.loss_summary = loss_result.get('summary', '')
            
            if 'keep' in self._modules:
                keep_result = self._modules['keep'].recommend(items)
                result.recommended_to_keep = keep_result.get('items', [])
            
            if 'redundancy' in self._modules and kb_content:
                redundancy_result = self._modules['redundancy'].check(items, kb_content)
                result.redundancy_warnings = redundancy_result.get('warnings', [])
            
            if 'semantic' in self._modules:
                semantic_result = self._modules['semantic'].justify(items)
                result.storage_impact = semantic_result.get('justification', {})
            
            if 'storage' in self._modules:
                storage_result = self._modules['storage'].analyze(items)
                result.storage_impact.update(storage_result.get('impact', {}))
            
            if 'alternative' in self._modules:
                alternative_result = self._modules['alternative'].recommend(items)
                result.alternative_sources = alternative_result.get('alternatives', [])
            
            if 'systemic' in self._modules:
                systemic_result = self._modules['systemic'].detect(items)
                result.error_analysis = systemic_result.get('errors', {})
            
            if 'natural' in self._modules:
                natural_result = self._modules['natural'].process(items)
                # Este módulo procesa lenguaje natural, sus resultados se usan en otros lugares
            
            if 'preventive' in self._modules:
                preventive_result = self._modules['preventive'].analyze(items)
                result.preventive_impact = preventive_result.get('impact', '')
            
            # Nuevos módulos 68-70
            if 'smart_retention' in self._modules:
                # Para sugerencias de retención, necesitamos pasar los items y metadata
                # Por ahora usaremos un enfoque simplificado
                retention_result = self._modules['smart_retention'].suggest_items_to_retain(items)
                result.smart_retention_suggestions = [s.reason for s in retention_result.retention_suggestions]
                # También podríamos añadir las sugerencias directamente al recommended_to_keep
            
            if 'impulsive' in self._modules:
                # Para el detector de impulsivo, necesitamos saber cuántos items se van a borrar
                # Asumimos que todos los items se van a borrar para el análisis preventivo
                impulsive_result = self._modules['impulsive'].analyze_clear_attempt(len(items), "preventive_analysis")
                result.impulsive_risk = impulsive_result.is_impulsive_pattern
                result.impulsive_warning = impulsive_result.suggestion_message
            
            # El módulo de resumen de borrado se usa DESPUÉS de borrar, no antes
            # Por lo tanto no se incluye en este análisis preventivo
                
        except Exception as e:
            logger.error(f"Error en análisis IA: {e}")
            
        return result

    def analyze_deleted_content(self, deleted_items: List[Any], metadata_map: Optional[Dict[str, Dict]] = None) -> str:
        """
        Analiza el contenido que fue borrado para generar un resumen de lo perdido.
        
        Args:
            deleted_items: Lista de items que fueron borrados.
            metadata_map: Metadatos opcionales de cada item borrado.
            
        Returns:
            Resumen de lo que se perdió al borrar.
        """
        try:
            if 'deleted_summary' in self._modules:
                summary_result = self._modules['deleted_summary'].generate_deleted_summary(deleted_items, metadata_map)
                return summary_result.summary_message
            else:
                return self._fallback_deleted_summary(deleted_items)
        except Exception as e:
            logger.error(f"Error analizando contenido borrado: {e}")
            return f"Se borraron {len(deleted_items)} items. No se pudo generar análisis detallado."

    def _fallback_analysis(self, items: List[Any]) -> QueueAnalysisResult:
        """Análisis sin IA (fallback local)."""
        result = QueueAnalysisResult()
        
        total_duration = sum(getattr(i, 'duration_seconds', 0) for i in items)
        result.loss_summary = f"Aproximadamente {len(items)} videos, {total_duration/60:.1f} horas de contenido."
        
        failed_count = sum(1 for i in items if getattr(i, 'status', '') == 'failed')
        if failed_count > len(items) * 0.5:
            result.patterns_detected.append(f"Alto porcentaje de fallidos ({failed_count})")
        
        return result

    def _fallback_deleted_summary(self, deleted_items: List[Any]) -> str:
        """Respuesta de fallback para resumen de borrado."""
        if not deleted_items:
            return "No se borró ningún contenido."
        return f"Borraste {len(deleted_items)} videos. No se pudo generar análisis detallado de lo perdido."


def create_queue_ai_orchestrator(ai_client=None) -> QueueAIOrchestrator:
    """Factory function."""
    return QueueAIOrchestrator(ai_client=ai_client)