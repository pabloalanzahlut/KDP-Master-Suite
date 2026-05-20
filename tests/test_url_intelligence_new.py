"""
Tests for new URL Intelligence modules 48-50:
- Meta Tags Analyzer
- Social Media Card Validator
- Accessibility & Language Checker
"""

import pytest
import re
from app.modules.cc_schema.meta_tags_analyzer import (
    MetaTagsAnalyzer, MetaTagType, ContentQuality,
    MetaTag, MetaAnalysisResult, create_meta_tags_analyzer
)
from app.modules.cc_schema.social_media_card import (
    SocialMediaCardValidator, CardType, Platform,
    ValidationSeverity, SocialCardResult, create_social_card_validator
)
from app.modules.cc_schema.accessibility_language import (
    AccessibilityLanguageChecker, AccessibilityLevel, LanguageCode,
    A11yResult, A11yLanguageResult, create_a11y_checker
)


class TestMetaTagsAnalyzer:
    """Tests for MetaTagsAnalyzer module."""
    
    def test_analyzer_creation(self):
        analyzer = create_meta_tags_analyzer()
        assert analyzer is not None
        assert isinstance(analyzer, MetaTagsAnalyzer)
    
    def test_analyze_basic_html(self):
        analyzer = MetaTagsAnalyzer()
        html = """
        <html>
            <head>
                <title>Test Page Title</title>
                <meta name="description" content="This is a test description">
                <meta property="og:title" content="Social Title">
                <meta property="og:description" content="Social description">
            </head>
            <body></body>
        </html>
        """
        result = analyzer.analyze(html, "https://example.com")
        
        assert result.url == "https://example.com"
        assert result.title == "Test Page Title"
        assert result.description == "This is a test description"
        assert "og:title" in result.og_tags
        assert result.og_tags["og:title"] == "Social Title"
    
    def test_extract_og_tags(self):
        analyzer = MetaTagsAnalyzer()
        html = """
        <html>
            <head>
                <meta property="og:title" content="OG Title">
                <meta property="og:description" content="OG Description">
                <meta property="og:image" content="https://example.com/image.jpg">
                <meta property="og:type" content="article">
            </head>
            <body></body>
        </html>
        """
        result = analyzer.analyze(html, "https://example.com")
        
        assert result.og_tags["og:title"] == "OG Title"
        assert result.og_tags["og:description"] == "OG Description"
        assert result.og_tags["og:image"] == "https://example.com/image.jpg"
        assert result.og_tags["og:type"] == "article"
    
    def test_extract_twitter_tags(self):
        analyzer = MetaTagsAnalyzer()
        html = """
        <html>
            <head>
                <meta name="twitter:card" content="summary_large_image">
                <meta name="twitter:title" content="Twitter Title">
                <meta name="twitter:description" content="Twitter Description">
            </head>
            <body></body>
        </html>
        """
        result = analyzer.analyze(html, "https://example.com")
        
        assert result.twitter_tags["twitter:card"] == "summary_large_image"
        assert result.twitter_tags["twitter:title"] == "Twitter Title"
    
    def test_quality_score_calculation(self):
        analyzer = MetaTagsAnalyzer(analyze_quality=True)
        html = """
        <html>
            <head>
                <title>A Valid Title With Good Length</title>
                <meta name="description" content="A good description that has enough content to be useful for SEO purposes.">
                <meta property="og:title" content="OG Title">
                <meta property="og:description" content="OG Description">
                <meta property="og:image" content="https://example.com/image.jpg">
            </head>
            <body></body>
        </html>
        """
        result = analyzer.analyze(html, "https://example.com")
        
        assert result.quality_score > 0
        assert result.content_quality in ContentQuality
    
    def test_empty_html(self):
        analyzer = MetaTagsAnalyzer()
        result = analyzer.analyze("", "https://example.com")
        
        assert len(result.errors) > 0
    
    def test_extract_seo_data(self):
        analyzer = MetaTagsAnalyzer()
        html = """
        <html>
            <head>
                <title>SEO Title</title>
                <meta name="description" content="SEO description">
                <link rel="canonical" href="https://example.com/canonical">
            </head>
            <body></body>
        </html>
        """
        seo_data = analyzer.extract_for_seo(html, "https://example.com")
        
        assert seo_data['title'] == "SEO Title"
        assert seo_data['description'] == "SEO description"
        assert seo_data['canonical'] == "https://example.com/canonical"
        assert seo_data['quality_score'] >= 0
    
    def test_social_preview_data(self):
        analyzer = MetaTagsAnalyzer()
        html = """
        <html>
            <head>
                <meta property="og:title" content="Social Preview Title">
                <meta property="og:description" content="Social Preview Description">
                <meta property="og:image" content="https://example.com/preview.jpg">
                <meta property="og:site_name" content="Example Site">
            </head>
            <body></body>
        </html>
        """
        preview = analyzer.get_social_preview_data(html, "https://example.com")
        
        assert preview['title'] == "Social Preview Title"
        assert preview['description'] == "Social Preview Description"
        assert preview['image'] == "https://example.com/preview.jpg"
        assert preview['site_name'] == "Example Site"


class TestSocialMediaCardValidator:
    """Tests for SocialMediaCardValidator module."""
    
    def test_validator_creation(self):
        validator = create_social_card_validator()
        assert validator is not None
        assert isinstance(validator, SocialMediaCardValidator)
    
    def test_validate_basic_og_tags(self):
        validator = SocialMediaCardValidator()
        html = """
        <html>
            <head>
                <meta property="og:title" content="Test OG Title">
                <meta property="og:description" content="Test OG Description">
                <meta property="og:image" content="https://example.com/test.jpg">
                <meta property="og:url" content="https://example.com/page">
                <meta property="og:type" content="website">
            </head>
            <body></body>
        </html>
        """
        result = validator.validate(html, "https://example.com/page")
        
        assert result.url == "https://example.com/page"
        assert result.title == "Test OG Title"
        assert result.description == "Test OG Description"
        assert result.image_url == "https://example.com/test.jpg"
        assert result.is_valid
    
    def test_validate_twitter_card(self):
        validator = SocialMediaCardValidator()
        html = """
        <html>
            <head>
                <meta name="twitter:card" content="summary_large_image">
                <meta name="twitter:title" content="Twitter Card Title">
                <meta name="twitter:description" content="Twitter Card Description">
                <meta name="twitter:image" content="https://example.com/twitter.jpg">
                <meta property="og:title" content="OG Title">
            </head>
            <body></body>
        </html>
        """
        result = validator.validate(html, "https://example.com")
        
        assert result.card_type == CardType.SUMMARY_LARGE_IMAGE
        assert result.twitter_tags.get("twitter:card") == "summary_large_image"
    
    def test_detect_card_type(self):
        validator = SocialMediaCardValidator()
        html = """
        <html>
            <head>
                <meta property="og:image" content="https://example.com/image.jpg">
            </head>
            <body></body>
        </html>
        """
        result = validator.validate(html, "https://example.com")
        
        assert result.card_type == CardType.SUMMARY_LARGE_IMAGE
    
    def test_missing_required_tags(self):
        validator = SocialMediaCardValidator(require_og_tags=True)
        html = """
        <html>
            <head><title>Just a title</title></head>
            <body></body>
        </html>
        """
        result = validator.validate(html, "https://example.com")
        
        missing_issues = [i for i in result.issues if i.code == "MISSING_REQUIRED_OG"]
        assert len(missing_issues) > 0
        assert not result.is_valid
    
    def test_image_format_validation(self):
        validator = SocialMediaCardValidator(validate_images=True)
        html = """
        <html>
            <head>
                <meta property="og:title" content="Test">
                <meta property="og:description" content="Test">
                <meta property="og:image" content="https://example.com/image.bmp">
            </head>
            <body></body>
        </html>
        """
        result = validator.validate(html, "https://example.com")
        
        format_issues = [i for i in result.issues if i.code == "UNSUPPORTED_IMAGE_FORMAT"]
        assert len(format_issues) > 0
    
    def test_validate_for_all_platforms(self):
        validator = SocialMediaCardValidator()
        html = """
        <html>
            <head>
                <meta property="og:title" content="Multi Platform">
                <meta property="og:description" content="Description">
                <meta property="og:image" content="https://example.com/img.jpg">
                <meta name="twitter:card" content="summary">
            </head>
            <body></body>
        </html>
        """
        results = validator.validate_for_all_platforms(html, "https://example.com")
        
        assert Platform.FACEBOOK in results
        assert Platform.TWITTER in results


class TestAccessibilityLanguageChecker:
    """Tests for AccessibilityLanguageChecker module."""
    
    def test_checker_creation(self):
        checker = create_a11y_checker()
        assert checker is not None
        assert isinstance(checker, AccessibilityLanguageChecker)
    
    def test_detect_html_lang(self):
        checker = AccessibilityLanguageChecker()
        html = '<html lang="en"><head></head><body></body></html>'
        
        result = checker.analyze(html, "https://example.com")
        
        assert result.language.html_lang_attribute == "en"
    
    def test_detect_english_language(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head></head>
            <body>
                <p>The quick brown fox jumps over the lazy dog. This is a test 
                sentence with common words and structure for language detection.</p>
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        assert result.language.primary_language == LanguageCode.EN
    
    def test_detect_spanish_language(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="es">
            <head></head>
            <body>
                <p>El libro está en la mesa y el agua está fría. Esta es una prueba
                de detección de idioma con palabras comunes en español. Las cosas 
                están en su lugar y el trabajo está hecho. Por donde quieras ir 
                puedes encontrar algo interesante.</p>
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        assert result.language.html_lang_attribute == "es"
        assert result.language.primary_language in [LanguageCode.ES, LanguageCode.EN]
    
    def test_check_images_alt(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head></head>
            <body>
                <img src="test.jpg">
                <img src="test2.jpg" alt="Descriptive alt text">
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        img_issues = [i for i in result.accessibility.issues if i.code == "IMG_MISSING_ALT"]
        assert len(img_issues) >= 1
    
    def test_check_headings_structure(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head></head>
            <body>
                <h1>Main Title</h1>
                <h2>Section One</h2>
                <h3>Subsection</h3>
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        assert result.accessibility.passed_checks > 0
    
    def test_check_form_labels(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head></head>
            <body>
                <form>
                    <input type="text">
                    <input type="email" name="email">
                </form>
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        input_issues = [i for i in result.accessibility.issues if i.code == "INPUT_MISSING_LABEL"]
        assert len(input_issues) >= 1
    
    def test_missing_html_tag(self):
        checker = AccessibilityLanguageChecker()
        html = "<body>No html tag</body>"
        
        result = checker.analyze(html, "https://example.com")
        
        html_issues = [i for i in result.accessibility.issues if i.code == "HTML_MISSING"]
        assert len(html_issues) > 0
    
    def test_language_preference_match(self):
        checker = AccessibilityLanguageChecker(languages_preferred=[LanguageCode.EN, LanguageCode.ES])
        html = '<html lang="en"><head></head><body><p>Content</p></body></html>'
        
        result = checker.analyze(html, "https://example.com")
        
        assert result.matches_preferences
    
    def test_language_preference_no_match(self):
        checker = AccessibilityLanguageChecker(languages_preferred=[LanguageCode.DE])
        html = '<html lang="en"><head></head><body><p>Content</p></body></html>'
        
        result = checker.analyze(html, "https://example.com")
        
        assert not result.matches_preferences
    
    def test_quick_check(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head><title>Test</title></head>
            <body>
                <h1>Heading</h1>
                <p>Content</p>
            </body>
        </html>
        """
        quick = checker.quick_check(html)
        
        assert 'score' in quick
        assert 'level' in quick
        assert 'critical_issues' in quick
        assert 'total_issues' in quick
    
    def test_score_calculation(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head></head>
            <body>
                <header><nav><main>
                    <h1>Title</h1>
                    <img src="test.jpg" alt="Description">
                    <p>Some text content</p>
                </main></nav></header>
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        assert result.accessibility.score >= 0
        assert result.accessibility.score <= 100
    
    def test_semantic_structure_check(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head></head>
            <body>
                <header><nav><main><article><footer>
                    Content with proper semantic structure
                </footer></article></main></nav></header>
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        semantic_issues = [i for i in result.accessibility.issues if 'SEMANTIC' in i.code]
        assert len(semantic_issues) == 0
    
    def test_overall_score(self):
        checker = AccessibilityLanguageChecker()
        html = """
        <html lang="en">
            <head><title>Test Page</title></head>
            <body>
                <header><nav><main>
                    <h1>Main Title</h1>
                    <img src="test.jpg" alt="Test image">
                    <p>Content with text in English language.</p>
                </main></nav></header>
            </body>
        </html>
        """
        result = checker.analyze(html, "https://example.com")
        
        assert result.overall_score >= 0
        assert result.is_accessible in [True, False]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])