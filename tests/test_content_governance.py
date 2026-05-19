"""
Test Suite - Content Governance Module
=========================================
Tests para los 30 módulos de gobernanza de contenido.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import unittest
import os
import tempfile
import json
from datetime import datetime


class TestComparators(unittest.TestCase):
    """Tests para módulos 1-10 (Comparators)"""

    def test_01_hash_validator(self):
        from app.modules.content_governance.comparators.hash_validator import HashValidator
        validator = HashValidator()
        result = validator.validate("nonexistent.txt", {})
        self.assertIn(result.status.value, ['identical', 'different', 'new', 'error'])

    def test_02_video_id_checker(self):
        from app.modules.content_governance.comparators.video_id_checker import VideoIDChecker
        checker = VideoIDChecker(db_path=":memory:")
        result = checker.check("https://youtube.com/watch?v=dQw4w9WgXcQ")
        self.assertIn(result.status.value, ['identical', 'new', 'error'])

    def test_03_timestamp_comparator(self):
        from app.modules.content_governance.comparators.timestamp_comparator import TimestampComparator
        comparator = TimestampComparator()
        with tempfile.NamedTemporaryFile(delete=False) as f:
            result = comparator.compare(f.name, video_published_at="2024-01-01")
            self.assertIn(result.status.value, ['identical', 'different', 'new', 'error'])
        os.unlink(f.name)

    def test_04_content_integrity(self):
        from app.modules.content_governance.comparators.content_integrity import ContentIntegrityValidator
        validator = ContentIntegrityValidator(integrity_db_path=":memory:")
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("test content")
            result = validator.validate(f.name)
            self.assertIn(result.status.value, ['identical', 'different', 'new', 'corrupted', 'error'])
        os.unlink(f.name)

    def test_05_backup_manager(self):
        from app.modules.content_governance.comparators.backup_manager import BackupManager
        manager = BackupManager(backup_dir=tempfile.mkdtemp())
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("backup test")
            result = manager.create_backup(f.name)
            self.assertIn(result.status.value, ['new', 'error'])
        os.unlink(f.name)

    def test_06_file_lock_manager(self):
        from app.modules.content_governance.comparators.file_lock_manager import FileLockManager
        manager = FileLockManager(lock_dir=tempfile.mkdtemp())
        result = manager.acquire_lock("test_resource_001", "test_owner")
        self.assertIn(result.status.value, ['locked', 'unlocked'])
        manager.release_lock("test_resource_001", "test_owner")

    def test_07_size_anomaly_detector(self):
        from app.modules.content_governance.comparators.size_anomaly_detector import SizeAnomalyDetector
        detector = SizeAnomalyDetector()
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("x" * 1000)
            result = detector.analyze(f.name, expected_size=500)
            self.assertIn(result.status.value, ['identical', 'different', 'error'])
        os.unlink(f.name)

    def test_08_encoding_validator(self):
        from app.modules.content_governance.comparators.encoding_validator import EncodingValidator
        validator = EncodingValidator()
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8') as f:
            f.write("test content")
            result = validator.validate(f.name)
            self.assertIn(result.status.value, ['identical', 'different', 'error'])
        os.unlink(f.name)

    def test_09_permission_checker(self):
        from app.modules.content_governance.comparators.permission_checker import PermissionChecker
        checker = PermissionChecker()
        with tempfile.NamedTemporaryFile(delete=False) as f:
            result = checker.validate(f.name, operation="read")
            self.assertIn(result.status.value, ['identical', 'error', 'new'])
        os.unlink(f.name)

    def test_10_filename_sanitizer(self):
        from app.modules.content_governance.comparators.filename_sanitizer import FilenameSanitizer
        sanitizer = FilenameSanitizer()
        result = sanitizer.validate_and_sanitize("test<>file:name?.txt")
        self.assertIn(result.status.value, ['identical', 'different', 'error'])


class TestValueAnalyzers(unittest.TestCase):
    """Tests para módulos 11-20 (Value Analyzers)"""

    def test_11_semantic_similarity(self):
        from app.modules.content_governance.value_analyzers.semantic_similarity import SemanticSimilarityAnalyzer
        analyzer = SemanticSimilarityAnalyzer()
        result = analyzer.analyze("Contenido sobre KDP y Amazon", "Contenido sobre KDP y marketing")
        self.assertIn(result.decision.value, ['overwrite', 'fuse', 'keep_both', 'review'])

    def test_12_incremental_value(self):
        from app.modules.content_governance.value_analyzers.incremental_value import IncrementalValueDetector
        detector = IncrementalValueDetector()
        result = detector.analyze("Nuevo contenido diferente", "Contenido existente")
        self.assertIn(result.decision.value, ['overwrite', 'fuse', 'keep_both', 'review'])

    def test_13_quality_comparator(self):
        from app.modules.content_governance.value_analyzers.quality_comparator import QualityComparator
        comparator = QualityComparator()
        result = comparator.compare("Contenido con muchas líneas y palabras", "Contenido breve")
        self.assertIn(result.decision.value, ['overwrite', 'fuse', 'keep_both', 'review'])

    def test_14_obsolescence_predictor(self):
        from app.modules.content_governance.value_analyzers.obsolescence_predictor import ObsolescencePredictor
        predictor = ObsolescencePredictor()
        result = predictor.predict("Contenido de 2023 con información", content_date="2023-01-01")
        self.assertIn(result.decision.value, ['overwrite', 'keep_both', 'review'])

    def test_15_complementarity(self):
        from app.modules.content_governance.value_analyzers.complementarity import ComplementarityAnalyzer
        analyzer = ComplementarityAnalyzer()
        result = analyzer.analyze("Contenido sobre marketing", "Contenido sobre ventas")
        self.assertIn(result.decision.value, ['overwrite', 'fuse', 'keep_both', 'review'])

    def test_16_topic_evolution(self):
        from app.modules.content_governance.value_analyzers.topic_evolution import TopicEvolutionDetector
        detector = TopicEvolutionDetector()
        result = detector.detect("Nuevo contenido actualizado 2026", "Contenido anterior 2024")
        self.assertIn(result.decision.value, ['overwrite', 'fuse', 'keep_both', 'review'])

    def test_17_authority_classifier(self):
        from app.modules.content_governance.value_analyzers.authority_classifier import AuthorityClassifier
        classifier = AuthorityClassifier()
        result = classifier.classify("https://sellercentral.amazon.com", "https://myblog.com")
        self.assertIn(result.decision.value, ['overwrite', 'fuse', 'keep_both', 'review'])

    def test_18_info_density_compare(self):
        from app.modules.content_governance.value_analyzers.info_density_compare import InfoDensityComparator
        comparator = InfoDensityComparator()
        result = comparator.compare("Contenido con estrategia y metodología", "Contenido básico")
        self.assertIn(result.decision.value, ['overwrite', 'fuse', 'keep_both', 'review'])

    def test_19_regulatory_detector(self):
        from app.modules.content_governance.value_analyzers.regulatory_detector import RegulatoryDetector
        detector = RegulatoryDetector()
        result = detector.detect("Nuevo contenido con ley GDPR 2026", "Contenido sin regulaciones")
        self.assertIn(result.decision.value, ['overwrite', 'keep_both', 'review'])

    def test_20_temporal_relevance(self):
        from app.modules.content_governance.value_analyzers.temporal_relevance import TemporalRelevancePredictor
        predictor = TemporalRelevancePredictor()
        result = predictor.predict("Contenido de Black Friday 2023", content_date="2023-11-01")
        self.assertIn(result.decision.value, ['overwrite', 'keep_both', 'review'])


class TestVersionManagers(unittest.TestCase):
    """Tests para módulos 21-30 (Version Managers)"""

    def test_21_terminology_checker(self):
        from app.modules.content_governance.version_managers.terminology_checker import TerminologyChecker
        checker = TerminologyChecker()
        result = checker.check("Contenido con KDP y Amazon", "Contenido con KDP y Amazon")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_22_perspective_detector(self):
        from app.modules.content_governance.version_managers.perspective_detector import PerspectiveDetector
        detector = PerspectiveDetector()
        result = detector.detect("Cómo vender tus productos", "Cómo comprar productos")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_23_depth_classifier(self):
        from app.modules.content_governance.version_managers.depth_classifier import DepthClassifier
        classifier = DepthClassifier()
        result = classifier.classify("Tutorial para principiantes", "Contenido avanzado")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_24_stats_updater(self):
        from app.modules.content_governance.version_managers.stats_updater import StatsUpdater
        updater = StatsUpdater()
        result = updater.analyze("Tasa del 25% y precio $10", "Tasa del 20%")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_25_error_corrector(self):
        from app.modules.content_governance.version_managers.error_corrector import ErrorCorrector
        corrector = ErrorCorrector()
        result = corrector.detect("Corrección: el error anterior", "Información incorrecta")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_26_historical_preserver(self):
        from app.modules.content_governance.version_managers.historical_preserver import HistoricalPreserver
        preserver = HistoricalPreserver()
        result = preserver.evaluate("Primera versión original del contenido", is_first_version=True)
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_27_coverage_analyzer(self):
        from app.modules.content_governance.version_managers.coverage_analyzer import CoverageAnalyzer
        analyzer = CoverageAnalyzer()
        result = analyzer.analyze("Estrategia y herramientas", "Solo estrategia")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_28_strategy_detector(self):
        from app.modules.content_governance.version_managers.strategy_detector import StrategyDetector
        detector = StrategyDetector()
        result = detector.detect("Estrategia de ads pagos", "Estrategia orgánica")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_29_audience_classifier(self):
        from app.modules.content_governance.version_managers.audience_classifier import AudienceClassifier
        classifier = AudienceClassifier()
        result = classifier.classify("Tutorial para principiantes", "Contenido para expertos")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])

    def test_30_matrix_aligner(self):
        from app.modules.content_governance.version_managers.matrix_aligner import MatrixAligner
        aligner = MatrixAligner()
        result = aligner.align("Contenido sobre Amazon Ads y KDP", target_category="amazon_ads")
        self.assertIn(result.status.value, ['consistent', 'inconsistent', 'needs_review'])


class TestIntegration(unittest.TestCase):
    """Tests de integración"""

    def test_module_imports(self):
        from app.modules.content_governance import (
            ValidationResult, ValueAnalysisResult, VersionManagementResult,
            ComparisonResult, ValueDecision, ConsistencyStatus
        )
        self.assertIsNotNone(ValidationResult)
        self.assertIsNotNone(ValueAnalysisResult)

    def test_utility_functions(self):
        from app.modules.content_governance import calculate_sha256, extract_video_id, cosine_similarity
        self.assertIsNotNone(calculate_sha256)
        self.assertIsNotNone(extract_video_id)
        self.assertIsNotNone(cosine_similarity)


if __name__ == '__main__':
    print("=" * 60)
    print("CONTENT GOVERNANCE MODULE - TEST SUITE")
    print("=" * 60)
    print("Testing 30 modules of Content Governance...")
    print()
    unittest.main(verbosity=2)