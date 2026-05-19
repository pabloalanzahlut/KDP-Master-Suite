"""
AI Removal Modules - CON IA OLLAMA LOCAL
=========================================
Módulos 31-40 de la suite KDP_MASTER v3.4.8-dev

Módulos:
- SmartRemoveSuggester: Sugiere qué quitar por IA
- PreRemovalValidator: Valida impacto pre-eliminación
- IntelligentRecover: Recomienda restaurar eliminados
- ObsolescenceDetector: Detecta contenido desactualizado
- CategoryImpactAnalyzer: Impacto en categorías KDP
- KnowledgeLossPreventer: Advierte pérdida de conocimiento
- ReplacementRecommender: Sugiere alternativas
- RemovalReasonClassifier: Clasifica motivo de eliminación
- PostRemovalOptimizer: Reorganiza cola post-eliminación
- RegretPredictor: Predice arrepentimiento del usuario

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

from .smart_remove_suggester import SmartRemoveSuggester
from .pre_removal_validator import PreRemovalValidator
from .intelligent_recover import IntelligentRecover
from .obsolescence_detector import ObsolescenceDetector
from .category_impact_analyzer import CategoryImpactAnalyzer
from .knowledge_loss_preventer import KnowledgeLossPreventer
from .replacement_recommender import ReplacementRecommender
from .removal_reason_classifier import RemovalReasonClassifier
from .post_removal_optimizer import PostRemovalOptimizer
from .regret_predictor import RegretPredictor

__all__ = [
    "SmartRemoveSuggester",
    "PreRemovalValidator",
    "IntelligentRecover",
    "ObsolescenceDetector",
    "CategoryImpactAnalyzer",
    "KnowledgeLossPreventer",
    "ReplacementRecommender",
    "RemovalReasonClassifier",
    "PostRemovalOptimizer",
    "RegretPredictor",
]

__version__ = "1.0.0"