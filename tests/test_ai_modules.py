"""
Tests para Módulos IA - Vigilancia y Análisis
=============================================

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestVigilanciaIAPredictors(unittest.TestCase):
    """Tests para módulos de predicción IA"""

    def test_ip_block_predictor_creation(self):
        from app.modules.vigilancia_ia import IPBlockPredictor, IPBlockPredictorConfig
        p = IPBlockPredictor()
        self.assertIsNotNone(p)

    def test_schedule_optimizer_creation(self):
        from app.modules.vigilancia_ia import ScheduleOptimizer, ScheduleOptimizerConfig
        o = ScheduleOptimizer()
        self.assertIsNotNone(o)

    def test_pattern_analyzer_creation(self):
        from app.modules.vigilancia_ia import PatternAnalyzer, PatternAnalyzerConfig
        a = PatternAnalyzer()
        self.assertIsNotNone(a)

    def test_proxy_recommender_creation(self):
        from app.modules.vigilancia_ia import ProxyRecommender, ProxyRecommenderConfig
        r = ProxyRecommender()
        self.assertIsNotNone(r)

    def test_traffic_anomaly_creation(self):
        from app.modules.vigilancia_ia import TrafficAnomalyDetector, TrafficAnomalyConfig
        d = TrafficAnomalyDetector()
        self.assertIsNotNone(d)

    def test_network_diagnostic_creation(self):
        from app.modules.vigilancia_ia import NetworkDiagnostic, NetworkDiagnosticConfig
        d = NetworkDiagnostic()
        self.assertIsNotNone(d)

    def test_quality_classifier_creation(self):
        from app.modules.vigilancia_ia import QualityClassifier, QualityClassifierConfig
        c = QualityClassifier()
        self.assertIsNotNone(c)


class TestAIAnalysisModules(unittest.TestCase):
    """Tests para módulos de análisis IA"""

    def test_ai_client_creation(self):
        from app.modules.ai_analysis import OllamaAIClient, create_ai_client
        client = create_ai_client()
        self.assertIsNotNone(client)

    def test_info_density_classifier(self):
        from app.modules.ai_analysis import InfoDensityClassifier
        c = InfoDensityClassifier()
        result = c.classify("Short text")
        self.assertIsNotNone(result)

    def test_noise_signal_detector(self):
        from app.modules.ai_analysis import NoiseSignalDetector
        d = NoiseSignalDetector()
        self.assertIsNotNone(d)

    def test_semantic_chunker(self):
        from app.modules.ai_analysis import SemanticChunker
        c = SemanticChunker()
        result = c.chunk("This is a long text that needs to be chunked into smaller pieces")
        self.assertIsNotNone(result)

    def test_bias_detector(self):
        from app.modules.ai_analysis import BiasDetector
        d = BiasDetector()
        result = d.detect("All programmers are introverts and don't like social interactions")
        self.assertIsNotNone(result)

    def test_content_type_classifier(self):
        from app.modules.ai_analysis import ContentTypeClassifier, ContentType
        c = ContentTypeClassifier()
        result = c.classify("Tutorial about Python programming")
        self.assertIsNotNone(result)

    def test_plagiarism_detector(self):
        from app.modules.ai_analysis import PlagiarismDetector
        d = PlagiarismDetector()
        self.assertIsNotNone(d)

    def test_exec_summary_generator(self):
        from app.modules.ai_analysis import ExecSummaryGenerator
        g = ExecSummaryGenerator()
        result = g.generate("Title: Python Tutorial\n\nContent about Python programming basics")
        self.assertIsNotNone(result)

    def test_error_translator(self):
        from app.modules.ai_analysis import ErrorTranslator, ErrorCategory
        t = ErrorTranslator()
        result = t.translate("Connection timeout")
        self.assertIsNotNone(result)

    def test_kdp_category_classifier(self):
        from app.modules.ai_analysis import KDPCategoryClassifier, create_kdp_category_classifier
        c = create_kdp_category_classifier()
        self.assertIsNotNone(c)

    def test_sentiment_classifier(self):
        from app.modules.ai_analysis import SentimentClassifier, create_sentiment_classifier
        c = create_sentiment_classifier()
        result = c.classify("I love this product, it's amazing!")
        self.assertIsNotNone(result)

    def test_topic_extractor(self):
        from app.modules.ai_analysis import TopicExtractor, create_topic_extractor
        e = create_topic_extractor()
        self.assertIsNotNone(e)


if __name__ == '__main__':
    unittest.main(verbosity=2)