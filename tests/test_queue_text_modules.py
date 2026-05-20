"""
Tests for Queue Text Intelligence Modules
==========================================
Tests para los 80 módulos de inteligencia TEXT-FIRST.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestUIModules(unittest.TestCase):
    """Tests para módulos UI 21-30."""

    def test_queue_text_renderer(self):
        from app.modules.queue_text.ui_components.queue_text_renderer import QueueTextRenderer
        renderer = QueueTextRenderer(None)
        renderer.set_items([{'id': '1'}, {'id': '2'}])
        self.assertEqual(renderer.get_visible_count(), 2)
        self.assertEqual(renderer.get_item_at_index(0)['id'], '1')

    def test_queue_progress(self):
        from app.modules.queue_text.ui_components.queue_progress import QueueProgressIndicator
        indicator = QueueProgressIndicator(None)
        indicator.set_state('extracting', 0.5)
        self.assertEqual(indicator._current_state, 'extracting')

    def test_source_icons(self):
        from app.modules.queue_text.ui_components.queue_icons import QueueSourceIcons
        icons = QueueSourceIcons(None)
        config = icons.get_icon_for_source('youtube')
        self.assertEqual(config['label'], 'YouTube CC')

    def test_language_colors(self):
        from app.modules.queue_text.ui_components.language_colors import LanguageColorMapper
        mapper = LanguageColorMapper(None)
        config = mapper.get_language_config('es')
        self.assertEqual(config['label'], 'Español')

    def test_chunking_status(self):
        from app.modules.queue_text.ui_components.chunking_status import ChunkingStatusVisualizer
        visualizer = ChunkingStatusVisualizer(None)
        chunks = visualizer._calculate_chunks(5000)
        self.assertGreater(chunks, 0)


class TestOperationsModules(unittest.TestCase):
    """Tests para módulos de operaciones 31-40."""

    def test_retry_failed_service(self):
        from app.modules.queue_text.operations.retry_failed_service import RetryFailedService
        service = RetryFailedService()
        items = [
            {'id': '1', 'status': 'failed'},
            {'id': '2', 'status': 'completed'},
            {'id': '3', 'status': 'error'}
        ]
        failed = service.get_failed_items(items)
        self.assertEqual(len(failed), 2)

    def test_status_filter(self):
        from app.modules.queue_text.operations.status_filter import RealTimeStatusFilter
        filter_obj = RealTimeStatusFilter(None)
        items = [
            {'status': 'completed'},
            {'status': 'pending'},
            {'status': 'failed'}
        ]
        filtered = filter_obj.filter_items(items)
        self.assertEqual(len(filtered), 3)

    def test_url_validator(self):
        from app.modules.queue_text.operations.url_length_validator import URLLengthValidator
        validator = URLLengthValidator()
        is_valid, warning = validator.validate_url('https://youtube.com/watch?v=abc123')
        self.assertTrue(is_valid)
        self.assertIsNone(warning)

    def test_duplicate_highlighter(self):
        from app.modules.queue_text.operations.duplicate_highlighter import ExactDuplicateHighlighter
        highlighter = ExactDuplicateHighlighter()
        items = [
            {'id': '1', 'content': 'test content'},
            {'id': '2', 'content': 'test content'},
            {'id': '3', 'content': 'different'}
        ]
        duplicates = highlighter.find_duplicates(items)
        duplicate_ids = highlighter.get_duplicate_ids()
        self.assertEqual(len(duplicate_ids), 1)
        self.assertIn('2', duplicate_ids)


class TestAIPredictionModules(unittest.TestCase):
    """Tests para módulos de predicción IA 1-10."""

    def test_completion_predictor(self):
        from app.modules.queue_text.ai_prediction.text_completion_predictor import TextCompletionPredictor
        predictor = TextCompletionPredictor()
        item = {'word_count': 1000}
        result = predictor.predict_eta(item, 0)
        self.assertIn('eta', result)

    def test_memory_optimizer(self):
        from app.modules.queue_text.ai_prediction.memory_optimizer import TextMemoryOptimizer
        optimizer = TextMemoryOptimizer()
        items = [{'word_count': 1000}]
        result = optimizer.check_queue_memory(items)
        self.assertIn('status', result)

    def test_token_estimator(self):
        from app.modules.queue_text.ai_prediction.token_estimator import TextTokenEstimator
        estimator = TextTokenEstimator()
        tokens = estimator.estimate_tokens('hello world test')
        self.assertGreater(tokens, 0)

    def test_server_failure_predictor(self):
        from app.modules.queue_text.ai_prediction.server_failure_predictor import ServerFailurePredictor
        predictor = ServerFailurePredictor()
        predictor.record_error('youtube.com', 'timeout')
        result = predictor.predict_failure_probability('youtube.com')
        self.assertIn('failure_probability', result)


class TestAIOrchestrationModules(unittest.TestCase):
    """Tests para módulos de orquestación IA 11-20."""

    def test_knowledge_gap_prioritizer(self):
        from app.modules.queue_text.ai_orchestration.gap_prioritizer import KnowledgeGapPrioritizer
        prioritizer = KnowledgeGapPrioritizer()
        prioritizer.set_known_topics({'python', 'programming'})
        items = [
            {'id': '1', 'topics': ['python', 'ai']},
            {'id': '2', 'topics': ['marketing', 'sales']}
        ]
        prioritized = prioritizer.prioritize(items)
        self.assertEqual(len(prioritized), 2)

    def test_temporal_urgency(self):
        from app.modules.queue_text.ai_orchestration.temporal_urgency import TemporalUrgencyClassifier
        classifier = TemporalUrgencyClassifier()
        item = {'title': 'Urgente: Tutorial de Python', 'description': ''}
        result = classifier.classify_urgency(item)
        self.assertEqual(result['level'], 'urgent')

    def test_ephemeral_detector(self):
        from app.modules.queue_text.ai_orchestration.ephemeral_detector import EphemeralContentDetector
        detector = EphemeralContentDetector()
        item = {'title': 'Breaking news about AI', 'description': 'Última hora'}
        result = detector.is_ephemeral(item)
        self.assertTrue(result['is_ephemeral'])


class TestAISemanticModules(unittest.TestCase):
    """Tests para módulos semánticos IA 21-30."""

    def test_strategic_value_analyzer(self):
        from app.modules.queue_text.ai_semantic.strategic_value import StrategicValueAnalyzer
        analyzer = StrategicValueAnalyzer({'tecnologia'})
        item = {'title': 'Learn Python programming', 'description': 'Tutorial de Python'}
        result = analyzer.analyze_value(item)
        self.assertEqual(result['primary_category'], 'tecnologia')

    def test_cognitive_noise_filter(self):
        from app.modules.queue_text.ai_semantic.cognitive_noise import CognitiveNoiseFilter
        filter_obj = CognitiveNoiseFilter()
        text = "No vas a creer esto increíble resultado garantizado"
        result = filter_obj.analyze(text)
        self.assertTrue(result['is_clickbait'] or result['clickbait_score'] > 0)

    def test_hidden_promo_detector(self):
        from app.modules.queue_text.ai_semantic.promo_detector import HiddenPromoDetector
        detector = HiddenPromoDetector()
        text = "Mira mi curso y usa mi liga de afiliado"
        result = detector.detect_promo(text)
        self.assertTrue(result['is_promo'])


class TestAIDiagnosticModules(unittest.TestCase):
    """Tests para módulos de diagnóstico IA 31-40."""

    def test_ip_collision_predictor(self):
        from app.modules.queue_text.ai_diagnostic.ip_predictor import IPCollisionPredictor
        predictor = IPCollisionPredictor(max_requests_per_minute=30)
        for _ in range(10):
            predictor.record_request()
        result = predictor.predict_collision_risk()
        self.assertIn('risk_level', result)

    def test_problematic_url_detector(self):
        from app.modules.queue_text.ai_diagnostic.url_detector import ProblematicURLDetector
        detector = ProblematicURLDetector()
        result = detector.predict_issues('https://youtube.com/channel/abc')
        self.assertTrue(result['will_fail'])

    def test_recovery_assistant(self):
        from app.modules.queue_text.ai_diagnostic.recovery_assistant import SmartRecoveryAssistant
        assistant = SmartRecoveryAssistant()
        failed = [{'id': '1', 'retry_count': 0}]
        result = assistant.analyze_failure(failed, 'rate limit exceeded')
        self.assertEqual(result['cause'], 'rate_limit')

    def test_chunking_time_predictor(self):
        from app.modules.queue_text.ai_diagnostic.chunking_predictor import ChunkingTimePredictor
        predictor = ChunkingTimePredictor()
        result = predictor.predict_time(5000)
        self.assertIn('total_minutes', result)


class TestCoordinator(unittest.TestCase):
    """Tests para el coordinator."""

    def test_coordinator_init(self):
        from app.services.queue_text_coordinator import get_queue_coordinator
        coordinator = get_queue_coordinator()
        coordinator.initialize()
        status = coordinator.get_status()
        self.assertTrue(status['initialized'])


if __name__ == '__main__':
    unittest.main()