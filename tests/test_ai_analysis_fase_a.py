"""
Test Suite para AI Analysis Modules - FASE A (Módulos 45-54)
=============================================================
Tests para validar módulos de Análisis Textual Profundo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestKDPCategoryClassifier(unittest.TestCase):
    """Tests para Módulo 45: KDPCategoryClassifier"""

    def test_classifier_creation(self):
        """Test de creación del clasificador."""
        from app.modules.ai_analysis import KDPCategoryClassifier
        classifier = KDPCategoryClassifier()
        self.assertIsNotNone(classifier)

    def test_classify_amazon_ads(self):
        """Test de clasificación para contenido de Amazon Ads."""
        from app.modules.ai_analysis import KDPCategoryClassifier
        classifier = KDPCategoryClassifier()
        text = "Cómo configurar Sponsored Products en Amazon KDP. Amazon advertising Sponsored Products PPC strategy"
        result = classifier.classify(text)
        self.assertIsNotNone(result)
        self.assertIsInstance(result.category, str)

    def test_classify_keyword_research(self):
        """Test de clasificación para keyword research."""
        from app.modules.ai_analysis import KDPCategoryClassifier
        classifier = KDPCategoryClassifier()
        text = "Cómo encontrar keywords de bajo compet, search volume alto, backend keywords"
        result = classifier.classify(text)
        self.assertIsNotNone(result)

    def test_classification_confidence(self):
        """Test de que confidence está en rango válido."""
        from app.modules.ai_analysis import KDPCategoryClassifier
        classifier = KDPCategoryClassifier()
        result = classifier.classify("marketing ebook kdp amazon")
        self.assertIsInstance(result.confidence, float)
        self.assertGreaterEqual(result.confidence, 0)
        self.assertLessEqual(result.confidence, 1)

    def test_subcategories_extraction(self):
        """Test de extracción de subcategorías."""
        from app.modules.ai_analysis import KDPCategoryClassifier
        classifier = KDPCategoryClassifier()
        result = classifier.classify("Amazon advertising Sponsored Products")
        self.assertIsInstance(result.subcategories, list)


class TestTopicExtractor(unittest.TestCase):
    """Tests para Módulo 46: TopicExtractor"""

    def test_extractor_creation(self):
        """Test de creación del extractor."""
        from app.modules.ai_analysis import TopicExtractor
        extractor = TopicExtractor()
        self.assertIsNotNone(extractor)

    def test_extract_topics_basic(self):
        """Test de extracción básica de temas."""
        from app.modules.ai_analysis import TopicExtractor
        extractor = TopicExtractor()
        text = "Este video trata sobre marketing digital, estrategias de ventas, y cómo generar ingresos pasivos con ebooks en Amazon KDP."
        result = extractor.extract(text)
        self.assertIsNotNone(result)
        self.assertIsInstance(result.topics, list)

    def test_primary_topic(self):
        """Test de tema principal."""
        from app.modules.ai_analysis import TopicExtractor
        extractor = TopicExtractor()
        result = extractor.extract("KDP marketing SEO optimization strategy")
        self.assertIsNotNone(result.primary_topic)
        self.assertIsInstance(result.primary_topic, str)

    def test_topic_count_limit(self):
        """Test de límite de temas."""
        from app.modules.ai_analysis import TopicExtractor
        extractor = TopicExtractor()
        text = "marketing ventas ingresos negocio estrategia sistema proceso metodo"
        result = extractor.extract(text, max_topics=3)
        self.assertLessEqual(result.topic_count, 3)


class TestStrategicValueDetector(unittest.TestCase):
    """Tests para Módulo 48: StrategicValueDetector"""

    def test_detector_creation(self):
        """Test de creación del detector."""
        from app.modules.ai_analysis import StrategicValueDetector
        detector = StrategicValueDetector()
        self.assertIsNotNone(detector)

    def test_detect_high_value(self):
        """Test de detección de alto valor."""
        from app.modules.ai_analysis import StrategicValueDetector
        detector = StrategicValueDetector()
        text = "Estrategia avanzada de marketing para KDP con ROI comprovado, framework de escalabilidad, sistema automatizado de ventas"
        result = detector.detect(text)
        self.assertIsNotNone(result)
        self.assertIsInstance(result.score, float)

    def test_value_level_classification(self):
        """Test de clasificación de nivel de valor."""
        from app.modules.ai_analysis import StrategicValueDetector
        detector = StrategicValueDetector()
        result = detector.detect("marketing estrategia negocio")
        self.assertIn(result.value_level, ['alto', 'medio', 'bajo'])

    def test_key_factors_extraction(self):
        """Test de extracción de factores clave."""
        from app.modules.ai_analysis import StrategicValueDetector
        detector = StrategicValueDetector()
        text = "marketing digital estrategia ventas"
        result = detector.detect(text)
        self.assertIsInstance(result.key_factors, list)


class TestActionExtractor(unittest.TestCase):
    """Tests para Módulo 47: ActionExtractor"""

    def test_extractor_creation(self):
        """Test de creación del extractor."""
        from app.modules.ai_analysis import ActionExtractor
        extractor = ActionExtractor()
        self.assertIsNotNone(extractor)

    def test_extract_actions_basic(self):
        """Test de extracción básica de acciones."""
        from app.modules.ai_analysis import ActionExtractor
        extractor = ActionExtractor()
        text = "Primero debes crear tu cuenta en KDP. Segundo, configura tu perfil de autor. Tercero, sube tu manuscrito. Debes optimizar las keywords."
        result = extractor.extract(text)
        self.assertIsNotNone(result)
        self.assertIsInstance(result.actions, list)

    def test_action_priority(self):
        """Test de prioridad de acciones."""
        from app.modules.ai_analysis import ActionExtractor
        extractor = ActionExtractor()
        text = "Primero, debes hacer esto. Segundo, puedes probar esto otro. Tercero, opcionalmente haz esto."
        result = extractor.extract(text)
        self.assertGreater(result.total_steps, 0)

    def test_high_priority_count(self):
        """Test de conteo de alta prioridad."""
        from app.modules.ai_analysis import ActionExtractor
        extractor = ActionExtractor()
        text = "Debes hacer esto primero. Es importante crear tu libro. Necesitas definir las keywords."
        result = extractor.extract(text)
        self.assertIsInstance(result.high_priority_count, int)


class TestExpertiseLevelClassifier(unittest.TestCase):
    """Tests para Módulo 49: ExpertiseLevelClassifier"""

    def test_classifier_creation(self):
        """Test de creación del clasificador."""
        from app.modules.ai_analysis import ExpertiseLevelClassifier
        classifier = ExpertiseLevelClassifier()
        self.assertIsNotNone(classifier)

    def test_classify_basic_level(self):
        """Test de clasificación nivel básico."""
        from app.modules.ai_analysis import ExpertiseLevelClassifier
        classifier = ExpertiseLevelClassifier()
        text = "Este tutorial es para principiantes. Vas a aprender qué es KDP y cómo empezar desde cero con los conceptos básicos."
        result = classifier.classify(text)
        self.assertIsNotNone(result)
        self.assertIn(result.level, ['básico', 'intermedio', 'avanzado'])

    def test_classify_intermediate_level(self):
        """Test de clasificación nivel intermedio."""
        from app.modules.ai_analysis import ExpertiseLevelClassifier
        classifier = ExpertiseLevelClassifier()
        text = "En este nivel vas a optimizar tu estrategia de marketing, usar herramientas avanzadas y mejorar tus conversiones."
        result = classifier.classify(text)
        self.assertIsNotNone(result)

    def test_technical_score(self):
        """Test de score técnico."""
        from app.modules.ai_analysis import ExpertiseLevelClassifier
        classifier = ExpertiseLevelClassifier()
        text = "El algoritmo de Amazon usa API backend con automatización mediante scripts y analytics avanzados para optimizar el funnel"
        result = classifier.classify(text)
        self.assertIsInstance(result.technical_score, float)
        self.assertGreater(result.technical_score, 0)

    def test_target_audience(self):
        """Test de audiencia objetivo."""
        from app.modules.ai_analysis import ExpertiseLevelClassifier
        classifier = ExpertiseLevelClassifier()
        result = classifier.classify("tutorial básico para principiantes")
        self.assertIsNotNone(result.target_audience)
        self.assertIsInstance(result.target_audience, str)


class TestModuleIntegration(unittest.TestCase):
    """Tests de integración entre módulos de FASE A"""

    def test_full_analysis_pipeline(self):
        """Test del pipeline completo de análisis."""
        from app.modules.ai_analysis import (
            KDPCategoryClassifier,
            TopicExtractor,
            StrategicValueDetector,
            ActionExtractor,
            ExpertiseLevelClassifier
        )

        text = """Cómo crear y publicar tu ebook en Amazon KDP.
        Primero, necesitas escribir tu contenido. Segundo, diseña la portada.
        Tercero, configura las keywords y categorías.
        Esta estrategia te ayudará a generar ingresos pasivos."""

        classifier = KDPCategoryClassifier()
        topic_ext = TopicExtractor()
        value_det = StrategicValueDetector()
        action_ext = ActionExtractor()
        expert_cl = ExpertiseLevelClassifier()

        cat_result = classifier.classify(text)
        topic_result = topic_ext.extract(text)
        value_result = value_det.detect(text)
        action_result = action_ext.extract(text)
        expert_result = expert_cl.classify(text)

        self.assertIsNotNone(cat_result.category)
        self.assertIsNotNone(topic_result.primary_topic)
        self.assertIsNotNone(value_result.score)
        self.assertIsNotNone(action_result.total_steps)
        self.assertIsNotNone(expert_result.level)

    def test_statistics_tracking(self):
        """Test de seguimiento de estadísticas."""
        from app.modules.ai_analysis import KDPCategoryClassifier, TopicExtractor

        classifier = KDPCategoryClassifier()
        extractor = TopicExtractor()

        classifier.classify("test content")
        extractor.extract("test content")

        stats1 = classifier.get_statistics()
        stats2 = extractor.get_statistics()

        self.assertIn('total_classifications', stats1)
        self.assertIn('total_extractions', stats2)


if __name__ == '__main__':
    unittest.main()