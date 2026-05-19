"""
AI Analysis Module
==================
Módulos 21-40: Análisis de IA para KDP Master Suite.
Módulos 45-54: Análisis Textual Profundo (FASE A - Fundamentos).
Usa Ollama local para procesamiento cognitivo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

from app.modules.ai_analysis.ai_client import (
    OllamaAIClient,
    OllamaProvider,
    AIAnalysisResult,
    create_ai_client,
    quick_analyze
)

from app.modules.ai_analysis.info_density_classifier import (
    InfoDensityClassifier,
    DensityResult
)

from app.modules.ai_analysis.noise_signal_detector import (
    NoiseSignalDetector,
    NoiseSignalResult
)

from app.modules.ai_analysis.semantic_chunker import (
    SemanticChunker,
    ChunkResult
)

from app.modules.ai_analysis.jargon_translator import (
    JargonTranslator,
    TranslationResult
)

from app.modules.ai_analysis.ner_extractor import (
    LocalNERExtractor as NERExtractor,
    Entity,
    EntityType,
    NERResult
)

from app.modules.ai_analysis.content_type_classifier import (
    ContentTypeClassifier,
    ContentType,
    ContentTypeResult
)

from app.modules.ai_analysis.manual_predictor import (
    ManualPredictor,
    ManualCategory,
    Priority,
    ManualPrediction
)

from app.modules.ai_analysis.bias_detector import (
    BiasDetector,
    BiasAnalysis
)

from app.modules.ai_analysis.tag_generator import (
    TagGenerator,
    TagGenerationResult
)

from app.modules.ai_analysis.coherence_validator import (
    CoherenceValidator,
    CoherenceResult
)

from app.modules.ai_analysis.plagiarism_detector import (
    PlagiarismDetector,
    PlagiarismResult,
    KBStorage
)

from app.modules.ai_analysis.exec_summary_generator import (
    ExecSummaryGenerator,
    SummaryResult
)

from app.modules.ai_analysis.urgency_classifier import (
    UrgencyClassifier,
    ProcessingUrgency,
    UrgencyResult
)

from app.modules.ai_analysis.error_translator import (
    ErrorTranslator,
    ErrorCategory,
    ActionType as ErrorActionType,
    ErrorTranslation
)

from app.modules.ai_analysis.time_predictor import (
    TimePredictor,
    TimePrediction
)

from app.modules.ai_analysis.kb_fusion import (
    KBFusion,
    FusionAction,
    KBEntry,
    FusionResult
)

from app.modules.ai_analysis.stale_detector import (
    StaleDetector,
    StaleItem,
    StaleDetectionResult
)

from app.modules.ai_analysis.validation_quiz import (
    ValidationQuizGenerator,
    QuizQuestion,
    QuizResult
)

from app.modules.ai_analysis.action_recommender import (
    ActionRecommender,
    ActionType,
    ActionRecommendation
)

from app.modules.ai_analysis.pipeline_optimizer import (
    PipelineOptimizer,
    PipelineStage,
    PipelineConfig,
    PipelineStep,
    OptimizationResult
)

# Modules 45-54: Análisis Textual Profundo - FASE A (Fundamentos)
from app.modules.ai_analysis.kdp_category_classifier import (
    KDPCategoryClassifier,
    KDPCategoryResult,
    create_kdp_category_classifier,
    get_kdp_category_classifier
)

from app.modules.ai_analysis.topic_extractor import (
    TopicExtractor,
    TopicResult,
    create_topic_extractor,
    get_topic_extractor
)

from app.modules.ai_analysis.strategic_value_detector import (
    StrategicValueDetector,
    StrategicValueResult,
    create_strategic_value_detector,
    get_strategic_value_detector
)

from app.modules.ai_analysis.action_extractor import (
    ActionExtractor,
    ActionStep,
    ActionExtractionResult,
    create_action_extractor,
    get_action_extractor
)

from app.modules.ai_analysis.expertise_level_classifier import (
    ExpertiseLevelClassifier,
    ExpertiseResult,
    create_expertise_level_classifier,
    get_expertise_level_classifier
)

# Modules 55-60: FASE B (Análisis)
from app.modules.ai_analysis.metrics_extractor import (
    MetricsExtractor,
    MetricItem,
    MetricsExtractionResult,
    create_metrics_extractor,
    get_metrics_extractor
)

from app.modules.ai_analysis.sentiment_classifier import (
    SentimentClassifier,
    SentimentResult,
    create_sentiment_classifier,
    get_sentiment_classifier
)

from app.modules.ai_analysis.claim_detector import (
    ClaimDetector,
    ClaimItem,
    ClaimDetectionResult,
    create_claim_detector,
    get_claim_detector
)

from app.modules.ai_analysis.thematic_completeness_analyzer import (
    ThematicCompletenessAnalyzer,
    CompletenessResult,
    create_thematic_completeness_analyzer,
    get_thematic_completeness_analyzer
)

from app.modules.ai_analysis.common_error_extractor import (
    CommonErrorExtractor,
    ErrorItem,
    ErrorExtractionResult,
    create_common_error_extractor,
    get_common_error_extractor
)

from app.modules.ai_analysis.innovation_detector import (
    InnovationDetector,
    InnovationResult,
    create_innovation_detector,
    get_innovation_detector
)

# Modules 65-74: FASE C (Estructura)
from app.modules.ai_analysis.case_study_extractor import (
    CaseStudyExtractor,
    CaseStudyItem,
    CaseStudyExtractionResult,
    create_case_study_extractor,
    get_case_study_extractor
)

from app.modules.ai_analysis.methodology_detector import (
    MethodologyDetector,
    MethodologyItem,
    MethodologyDetectionResult,
    create_methodology_detector,
    get_methodology_detector
)

from app.modules.ai_analysis.target_audience_classifier import (
    TargetAudienceClassifier,
    AudienceResult,
    create_target_audience_classifier,
    get_target_audience_classifier
)

from app.modules.ai_analysis.prerequisites_extractor import (
    PrerequisitesExtractor,
    PrerequisiteItem,
    PrerequisitesExtractionResult,
    create_prerequisites_extractor,
    get_prerequisites_extractor
)

from app.modules.ai_analysis.platform_update_detector import (
    PlatformUpdateDetector,
    PlatformUpdate,
    PlatformUpdateDetectionResult,
    create_platform_update_detector,
    get_platform_update_detector
)

from app.modules.ai_analysis.logical_consistency_analyzer import (
    LogicalConsistencyAnalyzer,
    ConsistencyIssue,
    LogicalConsistencyResult,
    create_logical_consistency_analyzer,
    get_logical_consistency_analyzer
)

from app.modules.ai_analysis.source_citation_extractor import (
    SourceCitationExtractor,
    SourceCitation,
    SourceCitationResult,
    create_source_citation_extractor,
    get_source_citation_extractor
)

from app.modules.ai_analysis.call_to_action_detector import (
    CallToActionDetector,
    CallToAction,
    CTADetectionResult,
    create_call_to_action_detector,
    get_call_to_action_detector
)

from app.modules.ai_analysis.originality_classifier import (
    OriginalityClassifier,
    OriginalityResult,
    create_originality_classifier,
    get_originality_classifier
)

from app.modules.ai_analysis.content_structure_analyzer import (
    ContentStructureAnalyzer,
    StructureSection,
    ContentStructureResult,
    create_content_structure_analyzer,
    get_content_structure_analyzer
)

# Modules 75-84: FASE D (Contexto)
from app.modules.ai_analysis.timeline_extractor import (
    TimelineExtractor,
    TimelineItem,
    TimelineExtractionResult,
    create_timeline_extractor,
    get_timeline_extractor
)

from app.modules.ai_analysis.risk_detector import (
    RiskDetector,
    RiskItem,
    RiskDetectionResult,
    create_risk_detector,
    get_risk_detector
)

from app.modules.ai_analysis.strategic_tactical_classifier import (
    StrategicTacticalClassifier,
    StrategicTacticalResult,
    create_strategic_tactical_classifier,
    get_strategic_tactical_classifier
)

from app.modules.ai_analysis.alternative_extractor import (
    AlternativeExtractor,
    AlternativeItem,
    AlternativeExtractionResult,
    create_alternative_extractor,
    get_alternative_extractor
)

from app.modules.ai_analysis.transferability_analyzer import (
    TransferabilityAnalyzer,
    TransferabilityResult,
    create_transferability_analyzer,
    get_transferability_analyzer
)

from app.modules.ai_analysis.dependency_detector import (
    DependencyDetector,
    DependencyItem,
    DependencyDetectionResult,
    create_dependency_detector,
    get_dependency_detector
)

from app.modules.ai_analysis.implementation_value_classifier import (
    ImplementationValueClassifier,
    ImplementationResult,
    create_implementation_value_classifier,
    get_implementation_value_classifier
)

from app.modules.ai_analysis.assumption_extractor import (
    AssumptionExtractor,
    AssumptionItem,
    AssumptionExtractionResult,
    create_assumption_extractor,
    get_assumption_extractor
)

from app.modules.ai_analysis.example_freshness_analyzer import (
    ExampleFreshnessAnalyzer,
    FreshnessResult,
    create_example_freshness_analyzer,
    get_example_freshness_analyzer
)

from app.modules.ai_analysis.tool_cost_classifier import (
    ToolCostClassifier,
    ToolCostItem,
    ToolCostClassificationResult,
    create_tool_cost_classifier,
    get_tool_cost_classifier
)

# Import modules 68-70
from app.modules.ai_analysis.smart_retention_suggester import (
    SmartRetentionSuggester,
    RetentionSuggestion,
    SmartRetentionResult,
    create_smart_retention_suggester
)

from app.modules.ai_analysis.impulsive_clear_detector import (
    ImpulsiveClearDetector,
    ClearAttempt,
    ImpulsiveAnalysisResult,
    create_impulsive_clear_detector
)

from app.modules.ai_analysis.deleted_summary_generator import (
    DeletedSummaryGenerator,
    LostContentItem,
    DeletedSummaryResult,
    create_deleted_summary_generator
)

__all__ = [
    'OllamaAIClient',
    'OllamaProvider',
    'AIAnalysisResult',
    'create_ai_client',
    'quick_analyze',
    'InfoDensityClassifier',
    'DensityResult',
    'NoiseSignalDetector',
    'NoiseSignalResult',
    'SemanticChunker',
    'ChunkResult',
    'JargonTranslator',
    'TranslationResult',
    'Entity',
    'EntityType',
    'NERResult',
    'ContentTypeClassifier',
    'ContentType',
    'ContentTypeResult',
    'ManualPredictor',
    'ManualCategory',
    'Priority',
    'ManualPrediction',
    'BiasDetector',
    'BiasAnalysis',
    'TagGenerator',
    'TagGenerationResult',
    'CoherenceValidator',
    'CoherenceResult',
    'PlagiarismDetector',
    'PlagiarismResult',
    'KBStorage',
    'ExecSummaryGenerator',
    'SummaryResult',
    'UrgencyClassifier',
    'ProcessingUrgency',
    'UrgencyResult',
    'ErrorTranslator',
    'ErrorCategory',
    'ErrorActionType',
    'ErrorTranslation',
    'TimePredictor',
    'TimePrediction',
    'KBFusion',
    'FusionAction',
    'KBEntry',
    'FusionResult',
    'StaleDetector',
    'StaleItem',
    'StaleDetectionResult',
    'ValidationQuizGenerator',
    'QuizQuestion',
    'QuizResult',
    'ActionRecommender',
    'ActionType',
    'ActionRecommendation',
    'PipelineOptimizer',
    'PipelineStage',
    'PipelineConfig',
    'PipelineStep',
    'OptimizationResult',
    # Modules 45-54: Análisis Textual Profundo - FASE A
    'KDPCategoryClassifier',
    'KDPCategoryResult',
    'create_kdp_category_classifier',
    'get_kdp_category_classifier',
    'TopicExtractor',
    'TopicResult',
    'create_topic_extractor',
    'get_topic_extractor',
    'StrategicValueDetector',
    'StrategicValueResult',
    'create_strategic_value_detector',
    'get_strategic_value_detector',
    'ActionExtractor',
    'ActionStep',
    'ActionExtractionResult',
    'create_action_extractor',
    'get_action_extractor',
    'ExpertiseLevelClassifier',
    'ExpertiseResult',
    'create_expertise_level_classifier',
    'get_expertise_level_classifier',
    # Modules 55-60: FASE B (Análisis)
    'MetricsExtractor',
    'MetricItem',
    'MetricsExtractionResult',
    'create_metrics_extractor',
    'get_metrics_extractor',
    'SentimentClassifier',
    'SentimentResult',
    'create_sentiment_classifier',
    'get_sentiment_classifier',
    'ClaimDetector',
    'ClaimItem',
    'ClaimDetectionResult',
    'create_claim_detector',
    'get_claim_detector',
    'ThematicCompletenessAnalyzer',
    'CompletenessResult',
    'create_thematic_completeness_analyzer',
    'get_thematic_completeness_analyzer',
    'CommonErrorExtractor',
    'ErrorItem',
    'ErrorExtractionResult',
    'create_common_error_extractor',
    'get_common_error_extractor',
    'InnovationDetector',
    'InnovationResult',
    'create_innovation_detector',
    'get_innovation_detector',
    # Modules 65-74: FASE C (Estructura)
    'CaseStudyExtractor',
    'CaseStudyItem',
    'CaseStudyExtractionResult',
    'create_case_study_extractor',
    'get_case_study_extractor',
    'MethodologyDetector',
    'MethodologyItem',
    'MethodologyDetectionResult',
    'create_methodology_detector',
    'get_methodology_detector',
    'TargetAudienceClassifier',
    'AudienceResult',
    'create_target_audience_classifier',
    'get_target_audience_classifier',
    'PrerequisitesExtractor',
    'PrerequisiteItem',
    'PrerequisitesExtractionResult',
    'create_prerequisites_extractor',
    'get_prerequisites_extractor',
    'PlatformUpdateDetector',
    'PlatformUpdate',
    'PlatformUpdateDetectionResult',
    'create_platform_update_detector',
    'get_platform_update_detector',
    'LogicalConsistencyAnalyzer',
    'ConsistencyIssue',
    'LogicalConsistencyResult',
    'create_logical_consistency_analyzer',
    'get_logical_consistency_analyzer',
    'SourceCitationExtractor',
    'SourceCitation',
    'SourceCitationResult',
    'create_source_citation_extractor',
    'get_source_citation_extractor',
    'CallToActionDetector',
    'CallToAction',
    'CTADetectionResult',
    'create_call_to_action_detector',
    'get_call_to_action_detector',
    'OriginalityClassifier',
    'OriginalityResult',
    'create_originality_classifier',
    'get_originality_classifier',
    'ContentStructureAnalyzer',
    'StructureSection',
    'ContentStructureResult',
    'create_content_structure_analyzer',
    'get_content_structure_analyzer',
    # Modules 75-84: FASE D (Contexto)
    'TimelineExtractor',
    'TimelineItem',
    'TimelineExtractionResult',
    'create_timeline_extractor',
    'get_timeline_extractor',
    'RiskDetector',
    'RiskItem',
    'RiskDetectionResult',
    'create_risk_detector',
    'get_risk_detector',
    'StrategicTacticalClassifier',
    'StrategicTacticalResult',
    'create_strategic_tactical_classifier',
    'get_strategic_tactical_classifier',
    'AlternativeExtractor',
    'AlternativeItem',
    'AlternativeExtractionResult',
    'create_alternative_extractor',
    'get_alternative_extractor',
    'TransferabilityAnalyzer',
    'TransferabilityResult',
    'create_transferability_analyzer',
    'get_transferability_analyzer',
    'DependencyDetector',
    'DependencyItem',
    'DependencyDetectionResult',
    'create_dependency_detector',
    'get_dependency_detector',
    'ImplementationValueClassifier',
    'ImplementationResult',
    'create_implementation_value_classifier',
    'get_implementation_value_classifier',
    'AssumptionExtractor',
    'AssumptionItem',
    'AssumptionExtractionResult',
    'create_assumption_extractor',
    'get_assumption_extractor',
    'ExampleFreshnessAnalyzer',
    'FreshnessResult',
    'create_example_freshness_analyzer',
    'get_example_freshness_analyzer',
    'ToolCostClassifier',
    'ToolCostItem',
    'ToolCostClassificationResult',
    'create_tool_cost_classifier',
    'get_tool_cost_classifier',
    # Modules 68-70
    'SmartRetentionSuggester',
    'RetentionSuggestion',
    'SmartRetentionResult',
    'create_smart_retention_suggester',
    'ImpulsiveClearDetector',
    'ClearAttempt',
    'ImpulsiveAnalysisResult',
    'create_impulsive_clear_detector',
    'DeletedSummaryGenerator',
    'LostContentItem',
    'DeletedSummaryResult',
    'create_deleted_summary_generator'
]

__version__ = '1.4.0'
__ai_modules__ = 54
__status__ = 'ready'
__fase_a_modules__ = 10
__fase_a_status__ = 'completed'
__fase_b_modules__ = 6
__fase_b_status__ = 'completed'
__fase_c_modules__ = 10
__fase_c_status__ = 'completed'
__fase_d_modules__ = 10
__fase_d_status__ = 'completed'