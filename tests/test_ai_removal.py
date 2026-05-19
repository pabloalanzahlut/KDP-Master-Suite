"""
Test Suite para AI Removal Modules - Módulos 31-40
===================================================
Tests para validar módulos CON IA de eliminación inteligente.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestSmartRemoveSuggester(unittest.TestCase):
    """Tests para Módulo 31: SmartRemoveSuggester"""

    def test_suggester_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import SmartRemoveSuggester
        suggester = SmartRemoveSuggester()
        self.assertIsNotNone(suggester)

    def test_analyze_empty_queue(self):
        """Test de análisis con cola vacía."""
        from app.modules.ai_removal import SmartRemoveSuggester
        suggester = SmartRemoveSuggester()
        result = suggester.analyze([])
        self.assertTrue(result.success)
        self.assertEqual(len(result.metadata.get("suggestions", [])), 0)

    def test_analyze_with_fallback(self):
        """Test de análisis con fallback."""
        from app.modules.ai_removal import SmartRemoveSuggester
        suggester = SmartRemoveSuggester()
        items = [
            {"id": "1", "title": "Test Video", "status": "failed", "size": 100},
            {"id": "2", "title": "Video 2", "status": "completed", "size": 200}
        ]
        result = suggester.analyze(items)
        self.assertTrue(result.success)
        self.assertIn("fallback", result.metadata)

    def test_metadata_structure(self):
        """Test de estructura de metadatos."""
        from app.modules.ai_removal import SmartRemoveSuggester
        suggester = SmartRemoveSuggester()
        result = suggester.analyze([{"id": "1", "status": "failed", "size": 10}])
        self.assertIn("total_savings_mb", result.metadata)


class TestPreRemovalValidator(unittest.TestCase):
    """Tests para Módulo 32: PreRemovalValidator"""

    def test_validator_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import PreRemovalValidator
        validator = PreRemovalValidator()
        self.assertIsNotNone(validator)

    def test_validate_video(self):
        """Test de validación de video."""
        from app.modules.ai_removal import PreRemovalValidator
        validator = PreRemovalValidator()
        video = {"title": "Test", "category": "tech", "status": "completed"}
        result = validator.validate(video)
        self.assertTrue(result.success)
        self.assertIn("impact_score", result.metadata)

    def test_safe_to_remove_false_for_critical(self):
        """Test de bloqueo para categorías críticas."""
        from app.modules.ai_removal import PreRemovalValidator
        validator = PreRemovalValidator()
        video = {"title": "Legal Video", "category": "legal", "status": "completed"}
        result = validator.validate(video)
        self.assertFalse(result.metadata.get("safe_to_remove", True))

    def test_warnings_present(self):
        """Test de advertencias presentes."""
        from app.modules.ai_removal import PreRemovalValidator
        validator = PreRemovalValidator()
        video = {"title": "Video", "kb_indexed": True}
        result = validator.validate(video)
        self.assertTrue(len(result.metadata.get("warnings", [])) > 0)


class TestIntelligentRecover(unittest.TestCase):
    """Tests para Módulo 33: IntelligentRecover"""

    def test_recover_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import IntelligentRecover
        recover = IntelligentRecover()
        self.assertIsNotNone(recover)

    def test_analyze_empty_recycled(self):
        """Test con papelera vacía."""
        from app.modules.ai_removal import IntelligentRecover
        recover = IntelligentRecover()
        result = recover.analyze([], [])
        self.assertEqual(result.metadata.get("total_suggestions", -1), 0)

    def test_analyze_with_related_content(self):
        """Test con contenido relacionado."""
        from app.modules.ai_removal import IntelligentRecover
        recover = IntelligentRecover()
        recycled = [
            {"item_id": "1", "video_id": "v1", "video_data": {"title": "Python Tutorial"}}
        ]
        queue = [
            {"title": "Python Tutorial Part 2"}
        ]
        result = recover.analyze(recycled, queue)
        self.assertTrue(result.success)
        self.assertIn("recover_suggestions", result.metadata)


class TestObsolescenceDetector(unittest.TestCase):
    """Tests para Módulo 34: ObsolescenceDetector"""

    def test_detector_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import ObsolescenceDetector
        detector = ObsolescenceDetector()
        self.assertIsNotNone(detector)

    def test_scan_empty_queue(self):
        """Test con cola vacía."""
        from app.modules.ai_removal import ObsolescenceDetector
        detector = ObsolescenceDetector()
        result = detector.scan([])
        self.assertEqual(result.metadata.get("total_stale", -1), 0)

    def test_scan_detects_failed(self):
        """Test de detección de fallidos."""
        from app.modules.ai_removal import ObsolescenceDetector
        detector = ObsolescenceDetector()
        items = [
            {"id": "1", "title": "Failed Video", "status": "failed", "uploaded_at": "2024-01-01"}
        ]
        result = detector.scan(items)
        self.assertTrue(result.metadata.get("total_stale", 0) > 0)

    def test_scan_detects_outdated_keywords(self):
        """Test de detección de keywords obsoletos."""
        from app.modules.ai_removal import ObsolescenceDetector
        detector = ObsolescenceDetector()
        items = [
            {"id": "1", "title": "2021 Tutorial", "status": "completed"}
        ]
        result = detector.scan(items)
        stale_items = result.metadata.get("stale_items", [])
        self.assertTrue(any("outdated" in i.get("reason", "").lower() for i in stale_items))


class TestCategoryImpactAnalyzer(unittest.TestCase):
    """Tests para Módulo 35: CategoryImpactAnalyzer"""

    def test_analyzer_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import CategoryImpactAnalyzer
        analyzer = CategoryImpactAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_analyze_critical_category(self):
        """Test de análisis de categoría crítica."""
        from app.modules.ai_removal import CategoryImpactAnalyzer
        analyzer = CategoryImpactAnalyzer()
        video = {"title": "Legal Video", "category": "legal"}
        distribution = {"legal": 1}
        result = analyzer.analyze(video, distribution)
        self.assertIn("severity", result.metadata)

    def test_balance_change_tracked(self):
        """Test de seguimiento de cambio de balance."""
        from app.modules.ai_removal import CategoryImpactAnalyzer
        analyzer = CategoryImpactAnalyzer()
        video = {"category": "tech"}
        distribution = {"tech": 5, "legal": 3}
        result = analyzer.analyze(video, distribution)
        self.assertIn("post_removal_distribution", result.metadata)


class TestKnowledgeLossPreventer(unittest.TestCase):
    """Tests para Módulo 36: KnowledgeLossPreventer"""

    def test_preventer_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import KnowledgeLossPreventer
        preventer = KnowledgeLossPreventer()
        self.assertIsNotNone(preventer)

    def test_detects_only_source(self):
        """Test de detección de única fuente."""
        from app.modules.ai_removal import KnowledgeLossPreventer
        preventer = KnowledgeLossPreventer()
        video = {"title": "Legal Video", "category": "legal"}
        queue = [{"category": "tech"}]
        result = preventer.analyze(video, queue)
        self.assertTrue(result.metadata.get("will_lose_knowledge", False))

    def test_no_loss_with_backup(self):
        """Test de no pérdida con backup."""
        from app.modules.ai_removal import KnowledgeLossPreventer
        preventer = KnowledgeLossPreventer()
        video = {"title": "Video", "category": "tech"}
        queue = [{"category": "tech"}, {"category": "tech"}]
        kb_topics = ["tech"]
        result = preventer.analyze(video, queue, kb_topics)
        self.assertFalse(result.metadata.get("will_lose_knowledge", True))

    def test_recommendation_block_for_critical(self):
        """Test de recomendación de bloqueo para crítico."""
        from app.modules.ai_removal import KnowledgeLossPreventer
        preventer = KnowledgeLossPreventer()
        video = {"category": "legal"}
        queue = []
        result = preventer.analyze(video, queue)
        self.assertEqual(result.metadata.get("recommendation"), "block")


class TestReplacementRecommender(unittest.TestCase):
    """Tests para Módulo 37: ReplacementRecommender"""

    def test_recommender_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import ReplacementRecommender
        recommender = ReplacementRecommender()
        self.assertIsNotNone(recommender)

    def test_suggest_without_alternatives(self):
        """Test de sugerencia sin alternativas."""
        from app.modules.ai_removal import ReplacementRecommender
        recommender = ReplacementRecommender()
        result = recommender.suggest({"title": "Test"}, None)
        self.assertEqual(result.metadata.get("total_replacements", -1), 0)

    def test_suggest_with_category_match(self):
        """Test de sugerencia con coincidencia de categoría."""
        from app.modules.ai_removal import ReplacementRecommender
        recommender = ReplacementRecommender()
        video = {"title": "Python Video", "category": "tech"}
        alternatives = [
            {"title": "Python Tutorial", "category": "tech", "source": "YouTube"}
        ]
        result = recommender.suggest(video, alternatives)
        self.assertTrue(result.metadata.get("total_replacements", 0) > 0)


class TestRemovalReasonClassifier(unittest.TestCase):
    """Tests para Módulo 38: RemovalReasonClassifier"""

    def test_classifier_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import RemovalReasonClassifier
        classifier = RemovalReasonClassifier()
        self.assertIsNotNone(classifier)

    def test_classify_with_user_reason(self):
        """Test de clasificación con razón de usuario."""
        from app.modules.ai_removal import RemovalReasonClassifier
        classifier = RemovalReasonClassifier()
        video = {"title": "Test"}
        result = classifier.classify(video, user_reason="duplicate video")
        self.assertEqual(result.metadata.get("reason"), "duplicate")

    def test_classify_failed_download(self):
        """Test de clasificación de descarga fallida."""
        from app.modules.ai_removal import RemovalReasonClassifier
        classifier = RemovalReasonClassifier()
        video = {"title": "Test", "status": "failed"}
        result = classifier.classify(video)
        self.assertEqual(result.metadata.get("reason"), "error")

    def test_confidence_score(self):
        """Test de puntuación de confianza."""
        from app.modules.ai_removal import RemovalReasonClassifier
        classifier = RemovalReasonClassifier()
        result = classifier.classify({"status": "completed"})
        self.assertIn("confidence", result.metadata)


class TestPostRemovalOptimizer(unittest.TestCase):
    """Tests para Módulo 39: PostRemovalOptimizer"""

    def test_optimizer_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import PostRemovalOptimizer
        optimizer = PostRemovalOptimizer()
        self.assertIsNotNone(optimizer)

    def test_optimize_empty_queue(self):
        """Test de optimización de cola vacía."""
        from app.modules.ai_removal import PostRemovalOptimizer
        optimizer = PostRemovalOptimizer()
        result = optimizer.optimize([], 0)
        self.assertEqual(len(result.metadata.get("reordered_queue", [])), 0)

    def test_optimize_reorders_by_priority(self):
        """Test de reordenamiento por prioridad."""
        from app.modules.ai_removal import PostRemovalOptimizer
        optimizer = PostRemovalOptimizer()
        items = [
            {"id": "1", "priority": 3, "duration": 100},
            {"id": "2", "priority": 8, "duration": 50},
            {"id": "3", "priority": 5, "duration": 75}
        ]
        result = optimizer.optimize(items, 1)
        reordered = result.metadata.get("reordered_queue", [])
        self.assertEqual(reordered[0]["id"], "2")

    def test_optimization_gains(self):
        """Test de ganancias de optimización."""
        from app.modules.ai_removal import PostRemovalOptimizer
        optimizer = PostRemovalOptimizer()
        items = [{"id": str(i), "priority": 5, "duration": 50} for i in range(5)]
        result = optimizer.optimize(items, 2)
        self.assertIn("optimization_gains", result.metadata)


class TestRegretPredictor(unittest.TestCase):
    """Tests para Módulo 40: RegretPredictor"""

    def test_predictor_creation(self):
        """Test de creación."""
        from app.modules.ai_removal import RegretPredictor
        predictor = RegretPredictor()
        self.assertIsNotNone(predictor)

    def test_predict_regret_for_critical_category(self):
        """Test de predicción de arrepentimiento para categoría crítica."""
        from app.modules.ai_removal import RegretPredictor
        predictor = RegretPredictor()
        video = {"title": "Legal Video", "category": "legal", "duration": 120}
        result = predictor.predict(video)
        self.assertGreater(result.metadata.get("regret_probability", 0), 0.3)

    def test_predict_low_regret_for_processed(self):
        """Test de predicción baja para procesados."""
        from app.modules.ai_removal import RegretPredictor
        predictor = RegretPredictor()
        video = {"title": "Video", "category": "tech", "processed": True}
        result = predictor.predict(video)
        self.assertLess(result.metadata.get("regret_probability", 1), 0.5)

    def test_record_outcome(self):
        """Test de registro de resultado."""
        from app.modules.ai_removal import RegretPredictor
        predictor = RegretPredictor()
        predictor.record_outcome("video_123", True)
        self.assertEqual(len(predictor._history), 1)

    def test_recommendation_based_on_probability(self):
        """Test de recomendación basada en probabilidad."""
        from app.modules.ai_removal import RegretPredictor
        predictor = RegretPredictor()
        video = {"category": "legal"}
        result = predictor.predict(video, user_history=[])
        self.assertIn("recommendation", result.metadata)


if __name__ == "__main__":
    unittest.main()