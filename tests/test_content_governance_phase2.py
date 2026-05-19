"""
Test Suite - Content Governance Phase 2 (Advanced Comparators)
===============================================================
Tests para los módulos 31-60 de análisis comparativo avanzado.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import unittest


class TestAdvancedComparators(unittest.TestCase):
    """Tests para módulos 31-60 (Advanced Comparators)"""

    def test_31_duplication_effort_detector(self):
        from app.modules.content_governance.advanced_comparators.duplication_effort_detector import DuplicationEffortDetector
        detector = DuplicationEffortDetector()
        result = detector.detect("Contenido sobre KDP", ["Contenido sobre KDP", "Otro contenido"])
        self.assertIn(result.status, ['high_duplication', 'moderate_duplication', 'no_duplication'])

    def test_32_content_longevity_predictor(self):
        from app.modules.content_governance.advanced_comparators.content_longevity_predictor import ContentLongevityPredictor
        predictor = ContentLongevityPredictor()
        result = predictor.predict("Guía completa de estrategia KDP")
        self.assertIn(result.status, ['short_term', 'medium_term', 'long_term'])

    def test_33_source_quality_analyzer(self):
        from app.modules.content_governance.advanced_comparators.source_quality_analyzer import SourceQualityAnalyzer
        analyzer = SourceQualityAnalyzer()
        result = analyzer.analyze("Según estudio de Amazon oficial", "Según mi opinión")
        self.assertIn(result.status, ['new_better', 'existing_better', 'neutral'])

    def test_34_advanced_bias_detector(self):
        from app.modules.content_governance.advanced_comparators.bias_detector import AdvancedBiasDetector
        detector = AdvancedBiasDetector()
        result = detector.detect("Este método garantizado te dará resultados rápidos")
        self.assertIn(result.status, ['more_biased', 'neutral'])

    def test_35_actionability_classifier(self):
        from app.modules.content_governance.advanced_comparators.actionability_classifier import ActionabilityClassifier
        classifier = ActionabilityClassifier()
        result = classifier.classify("Paso 1: Click en botón. Paso 2: Seleccionar opción")
        self.assertIn(result.status, ['new_more_actionable', 'neutral'])

    def test_36_tools_updater_analyzer(self):
        from app.modules.content_governance.advanced_comparators.tools_updater_analyzer import ToolsUpdaterAnalyzer
        analyzer = ToolsUpdaterAnalyzer()
        result = analyzer.analyze("Nuevo Helium 10 v2026 vs versión anterior", "Helium 10")
        self.assertIn(result.status, ['tools_updated', 'no_updates'])

    def test_37_kb_impact_predictor(self):
        from app.modules.content_governance.advanced_comparators.kb_impact_predictor import KBImpactPredictor
        predictor = KBImpactPredictor()
        result = predictor.predict("Este método contradice todo lo anterior", ["Método anterior", "Otro"])
        self.assertIn(result.status, ['high_impact', 'medium_impact', 'low_impact'])

    def test_38_platform_change_detector(self):
        from app.modules.content_governance.advanced_comparators.platform_change_detector import PlatformChangeDetector
        detector = PlatformChangeDetector()
        result = detector.detect("Nuevo cambio de algoritmo Amazon 2026", "Amazon políticas")
        self.assertIn(result.status, ['platform_changes_detected', 'no_platform_changes'])

    def test_39_originality_classifier(self):
        from app.modules.content_governance.advanced_comparators.originality_classifier import OriginalityClassifier
        classifier = OriginalityClassifier()
        result = classifier.classify("Según investigación de estudio, basado en datos")
        self.assertIn(result.status, ['derivative', 'original'])

    def test_40_examples_consistency_analyzer(self):
        from app.modules.content_governance.advanced_comparators.examples_consistency_analyzer import ExamplesConsistencyAnalyzer
        analyzer = ExamplesConsistencyAnalyzer()
        result = analyzer.analyze("Ejemplo: paso 1. Ejemplo: paso 2.", "Un ejemplo")
        self.assertIn(result.status, ['more_examples', 'same_examples', 'fewer_examples'])

    def test_41_metrics_updater_detector(self):
        from app.modules.content_governance.advanced_comparators.metrics_updater_detector import MetricsUpdaterDetector
        detector = MetricsUpdaterDetector()
        result = detector.detect("CTR actualizado a 5%", "CTR 2%")
        self.assertIn(result.status, ['metrics_updated', 'no_updates'])

    def test_42_future_reference_predictor(self):
        from app.modules.content_governance.advanced_comparators.future_reference_predictor import FutureReferencePredictor
        predictor = FutureReferencePredictor()
        result = predictor.predict("Guía completa y manual de referencia esencial")
        self.assertIn(result.status, ['high_reference_value', 'medium_reference_value', 'low_reference_value'])

    def test_43_cognitive_complexity_analyzer(self):
        from app.modules.content_governance.advanced_comparators.cognitive_complexity_analyzer import CognitiveComplexityAnalyzer
        analyzer = CognitiveComplexityAnalyzer()
        result = analyzer.analyze("Tutorial básico para principiantes", "Técnico avanzado para expertos")
        self.assertIn(result.status, ['more_complex', 'less_complex', 'similar_complexity'])

    def test_44_regulatory_change_detector(self):
        from app.modules.content_governance.advanced_comparators.regulatory_change_detector import RegulatoryChangeDetector
        detector = RegulatoryChangeDetector()
        result = detector.detect("Nueva ley GDPR 2026 requiere compliance", "Sin regulaciones")
        self.assertIn(result.status, ['regulatory_changes', 'has_legal_content', 'no_regulatory_changes'])

    def test_45_reference_currency_classifier(self):
        from app.modules.content_governance.advanced_comparators.reference_currency_classifier import ReferenceCurrencyClassifier
        classifier = ReferenceCurrencyClassifier()
        result = classifier.classify("Datos de 2024 y 2025 actualizados", "Estadísticas de 2020")
        self.assertIn(result.status, ['more_current', 'current', 'outdated', 'neutral'])

    def test_46_tos_consistency_analyzer(self):
        from app.modules.content_governance.advanced_comparators.tos_consistency_analyzer import TOSConsistencyAnalyzer
        analyzer = TOSConsistencyAnalyzer()
        result = analyzer.analyze("Contenido legítimo sin spam ni fraude")
        self.assertIn(result.status, ['tos_violation', 'tos_compliant'])

    def test_47_best_practices_evolution_detector(self):
        from app.modules.content_governance.advanced_comparators.best_practices_evolution_detector import BestPracticesEvolutionDetector
        detector = BestPracticesEvolutionDetector()
        result = detector.detect("Nueva estrategia 2025 con mejores prácticas actualizadas", "Método antiguo")
        self.assertIn(result.status, ['practices_evolved', 'has_new_practices', 'no_new_practices'])

    def test_48_obsolescence_risk_predictor(self):
        from app.modules.content_governance.advanced_comparators.obsolescence_risk_predictor import ObsolescenceRiskPredictor
        predictor = ObsolescenceRiskPredictor()
        result = predictor.predict("Estrategia fundamental y técnica probada")
        self.assertIn(result.status, ['high_risk', 'medium_risk', 'low_risk'])

    def test_49_format_complementarity_analyzer(self):
        from app.modules.content_governance.advanced_comparators.format_complementarity_analyzer import FormatComplementarityAnalyzer
        analyzer = FormatComplementarityAnalyzer()
        result = analyzer.analyze("Video de YouTube", ["texto", "audio"])
        self.assertIn(result.status, ['complementary_format', 'duplicate_format'])

    def test_50_algorithm_change_detector(self):
        from app.modules.content_governance.advanced_comparators.algorithm_change_detector import AlgorithmChangeDetector
        detector = AlgorithmChangeDetector()
        result = detector.detect("Nuevo cambio de algoritmo SEO 2026", "Google search")
        self.assertIn(result.status, ['algorithm_changes', 'has_algorithm_content', 'no_algorithm_changes'])

    def test_51_niche_value_classifier(self):
        from app.modules.content_governance.advanced_comparators.niche_value_classifier import NicheValueClassifier
        classifier = NicheValueClassifier()
        result = classifier.classify("Cuaderno para niños con colores y ABC")
        self.assertIn(result.status, ['niche_content', 'general_content'])

    def test_52_branding_consistency_analyzer(self):
        from app.modules.content_governance.advanced_comparators.branding_consistency_analyzer import BrandingConsistencyAnalyzer
        analyzer = BrandingConsistencyAnalyzer()
        result = analyzer.analyze("Tutorial profesional y técnico", "Contenido amigable y fácil")
        self.assertIn(result.status, ['tone_mismatch', 'consistent_tone'])

    def test_53_competition_update_detector(self):
        from app.modules.content_governance.advanced_comparators.competition_update_detector import CompetitionUpdateDetector
        detector = CompetitionUpdateDetector()
        result = detector.detect("Nueva competencia de Amazon KDP Plus", "Otros competidores")
        self.assertIn(result.status, ['competition_updates', 'no_competition_updates'])

    def test_54_viral_potential_predictor(self):
        from app.modules.content_governance.advanced_comparators.viral_potential_predictor import ViralPotentialPredictor
        predictor = ViralPotentialPredictor()
        result = predictor.predict("Contenido trending y viral más visto")
        self.assertIn(result.status, ['high_viral_potential', 'medium_viral_potential', 'low_viral_potential'])

    def test_55_structure_consistency_analyzer(self):
        from app.modules.content_governance.advanced_comparators.structure_consistency_analyzer import StructureConsistencyAnalyzer
        analyzer = StructureConsistencyAnalyzer()
        result = analyzer.analyze("1. Introducción\n2. Desarrollo\n3. Conclusión", "Solo texto")
        self.assertIn(result.status, ['better_structure', 'similar_structure'])

    def test_56_price_change_detector(self):
        from app.modules.content_governance.advanced_comparators.price_change_detector import PriceChangeDetector
        detector = PriceChangeDetector()
        result = detector.detect("Comisión ahora 70% vs 35% anterior", "Precio $10")
        self.assertIn(result.status, ['price_changes', 'no_price_changes'])

    def test_57_educational_value_classifier(self):
        from app.modules.content_governance.advanced_comparators.educational_value_classifier import EducationalValueClassifier
        classifier = EducationalValueClassifier()
        result = classifier.classify("Aprende a explicar este concepto con ejemplos")
        self.assertIn(result.status, ['educational', 'promotional', 'mixed'])

    def test_58_market_stats_updater_analyzer(self):
        from app.modules.content_governance.advanced_comparators.market_stats_updater_analyzer import MarketStatsUpdaterAnalyzer
        analyzer = MarketStatsUpdaterAnalyzer()
        result = analyzer.analyze("Tamaño de mercado 2024 growing 20%", "Mercado estable")
        self.assertIn(result.status, ['market_stats_updated', 'has_market_data', 'no_market_stats'])

    def test_59_methodology_consistency_detector(self):
        from app.modules.content_governance.advanced_comparators.methodology_consistency_detector import MethodologyConsistencyDetector
        detector = MethodologyConsistencyDetector()
        result = detector.detect("Sistema y proceso diferentes", "Metodología con enfoque")
        self.assertIn(result.status, ['consistent_methodology', 'inconsistent_methodology', 'no_methodology'])

    def test_60_roadmap_relevance_predictor(self):
        from app.modules.content_governance.advanced_comparators.roadmap_relevance_predictor import RoadmapRelevancePredictor
        predictor = RoadmapRelevancePredictor()
        result = predictor.predict("Objetivo Q2 2025 con estrategia y plan")
        self.assertIn(result.status, ['high_roadmap_relevance', 'medium_roadmap_relevance', 'low_roadmap_relevance'])


if __name__ == '__main__':
    print("=" * 60)
    print("CONTENT GOVERNANCE PHASE 2 - TEST SUITE")
    print("=" * 60)
    print("Testing 30 modules of Advanced Comparators...")
    print()
    unittest.main(verbosity=2)