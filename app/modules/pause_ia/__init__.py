"""
Pause IA Package - Módulos de Análisis Inteligente con IA
=========================================================
Módulos PA1-PA20: Análisis contextual y optimización con Ollama.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

from app.modules.pause_ia.optimal_pause_predictor import (
    OptimalPausePredictor,
    PausePrediction,
    get_optimal_pause_predictor
)

from app.modules.pause_ia.pause_cause_analyzer import (
    PauseCauseAnalyzer,
    PauseCause,
    CauseAnalysis,
    get_pause_cause_analyzer
)

from app.modules.pause_ia.post_pause_reprioritizer import (
    PostPauseReprioritizer,
    ReprioritizationSuggestion,
    get_post_pause_reprioritizer
)

from app.modules.pause_ia.suspension_summary_generator import (
    SuspensionSummaryGenerator,
    SuspensionSummary,
    get_suspension_summary_generator
)

from app.modules.pause_ia.resource_orchestrator import (
    ResourceOrchestrator,
    ResourceAssignment,
    get_resource_orchestrator
)

from app.modules.pause_ia.roadmap_impact_estimator import (
    RoadmapImpactEstimator,
    ImpactEstimate,
    get_roadmap_impact_estimator
)

from app.modules.pause_ia.interruption_pattern_detector import (
    InterruptionPatternDetector,
    PatternDetection,
    get_interruption_pattern_detector
)

from app.modules.pause_ia.semantic_residue_cleaner import (
    SemanticResidueCleaner,
    ResidueAnalysis,
    get_semantic_residue_cleaner
)

from app.modules.pause_ia.error_translator_executive import (
    ErrorTranslatorExecutive,
    ExecutiveTranslation,
    get_error_translator_executive
)

from app.modules.pause_ia.predictive_pause import (
    PredictivePause,
    PredictivePauseDecision,
    get_predictive_pause
)

from app.modules.pause_ia.pause_moment_optimizer import (
    PauseMomentOptimizer,
    MomentOptimization,
    get_pause_moment_optimizer
)

from app.modules.pause_ia.pause_impact_analysis import (
    PauseImpactAnalyzer,
    ImpactAnalysis,
    get_pause_impact_analyzer
)

from app.modules.pause_ia.pause_duration_recommender import (
    PauseDurationRecommender,
    DurationRecommendation,
    get_pause_duration_recommender
)

from app.modules.pause_ia.anomaly_pause_detector import (
    AnomalyPauseDetector,
    AnomalyDetection,
    get_anomaly_pause_detector
)

from app.modules.pause_ia.sensitive_content_autopause import (
    SensitiveContentAutoPause,
    SensitiveContentAlert,
    get_sensitive_content_auto_pause
)

from app.modules.pause_ia.post_resume_eta_predictor import (
    PostResumeETAPredictor,
    ETAPrediction,
    get_post_resume_eta_predictor
)

from app.modules.pause_ia.pause_priority_manager import (
    PausePriorityManager,
    PriorityOrder,
    get_pause_priority_manager
)

from app.modules.pause_ia.pause_usage_pattern_analyzer import (
    PauseUsagePatternAnalyzer,
    UsagePatternInsight,
    get_pause_usage_pattern_analyzer
)

from app.modules.pause_ia.pause_decision_assistant import (
    PauseDecisionAssistant,
    DecisionResponse,
    get_pause_decision_assistant
)


__all__ = [
    # PA1-PA10
    'OptimalPausePredictor', 'PausePrediction', 'get_optimal_pause_predictor',
    'PauseCauseAnalyzer', 'PauseCause', 'CauseAnalysis', 'get_pause_cause_analyzer',
    'PostPauseReprioritizer', 'ReprioritizationSuggestion', 'get_post_pause_reprioritizer',
    'SuspensionSummaryGenerator', 'SuspensionSummary', 'get_suspension_summary_generator',
    'ResourceOrchestrator', 'ResourceAssignment', 'get_resource_orchestrator',
    'RoadmapImpactEstimator', 'ImpactEstimate', 'get_roadmap_impact_estimator',
    'InterruptionPatternDetector', 'PatternDetection', 'get_interruption_pattern_detector',
    'SemanticResidueCleaner', 'ResidueAnalysis', 'get_semantic_residue_cleaner',
    'ErrorTranslatorExecutive', 'ExecutiveTranslation', 'get_error_translator_executive',
    # PA11-PA20
    'PredictivePause', 'PredictivePauseDecision', 'get_predictive_pause',
    'PauseMomentOptimizer', 'MomentOptimization', 'get_pause_moment_optimizer',
    'PauseImpactAnalyzer', 'ImpactAnalysis', 'get_pause_impact_analyzer',
    'PauseDurationRecommender', 'DurationRecommendation', 'get_pause_duration_recommender',
    'AnomalyPauseDetector', 'AnomalyDetection', 'get_anomaly_pause_detector',
    'SensitiveContentAutoPause', 'SensitiveContentAlert', 'get_sensitive_content_auto_pause',
    'PostResumeETAPredictor', 'ETAPrediction', 'get_post_resume_eta_predictor',
    'PausePriorityManager', 'PriorityOrder', 'get_pause_priority_manager',
    'PauseUsagePatternAnalyzer', 'UsagePatternInsight', 'get_pause_usage_pattern_analyzer',
    'PauseDecisionAssistant', 'DecisionResponse', 'get_pause_decision_assistant',
]

__version__ = '1.0.0'
__modules_count__ = 20
__status__ = 'ready'


def get_all_pause_ia_managers(ai_client=None):
    """Factory que retorna todos los gestores IA de pausa."""
    return {
        'optimal_predictor': get_optimal_pause_predictor(ai_client),
        'cause_analyzer': get_pause_cause_analyzer(ai_client),
        'reprioritizer': get_post_pause_reprioritizer(ai_client),
        'summary_generator': get_suspension_summary_generator(ai_client),
        'resource_orchestrator': get_resource_orchestrator(ai_client),
        'impact_estimator': get_roadmap_impact_estimator(ai_client),
        'pattern_detector': get_interruption_pattern_detector(ai_client),
        'residue_cleaner': get_semantic_residue_cleaner(ai_client),
        'error_translator': get_error_translator_executive(ai_client),
        'predictive_pause': get_predictive_pause(ai_client),
        'moment_optimizer': get_pause_moment_optimizer(ai_client),
        'impact_analyzer': get_pause_impact_analyzer(ai_client),
        'duration_recommender': get_pause_duration_recommender(ai_client),
        'anomaly_detector': get_anomaly_pause_detector(ai_client),
        'sensitive_autopause': get_sensitive_content_auto_pause(ai_client),
        'eta_predictor': get_post_resume_eta_predictor(ai_client),
        'priority_manager': get_pause_priority_manager(ai_client),
        'pattern_analyzer': get_pause_usage_pattern_analyzer(ai_client),
        'decision_assistant': get_pause_decision_assistant(ai_client),
    }