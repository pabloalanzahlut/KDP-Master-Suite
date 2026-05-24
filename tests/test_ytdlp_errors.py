"""
Tests para el sistema de manejo de errores de yt-dlp:
yt_dlp_errors.py, error_mapper.py, retry_decorator.py
"""

import os
import sys
import time
import unittest
from unittest.mock import MagicMock, patch, Mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestYTDLPErrorClasses(unittest.TestCase):
    """Tests para yt_dlp_errors.py - clases de error tipadas"""

    def test_base_error(self):
        from app.services.yt_dlp_errors import YTDLPBaseError
        exc = YTDLPBaseError("test error", url="http://test.com", raw_error=ValueError("orig"))
        self.assertEqual(str(exc), "test error")
        self.assertEqual(exc.url, "http://test.com")
        self.assertIsInstance(exc.raw_error, ValueError)

    def test_video_unavailable(self):
        from app.services.yt_dlp_errors import VideoUnavailableError
        exc = VideoUnavailableError("Video not found")
        self.assertIsInstance(exc, Exception)

    def test_rate_limit(self):
        from app.services.yt_dlp_errors import RateLimitError
        exc = RateLimitError("Too many requests")
        self.assertIsNotNone(exc)

    def test_auth_required(self):
        from app.services.yt_dlp_errors import AuthRequiredError
        exc = AuthRequiredError("Sign in required")
        self.assertIsNotNone(exc)

    def test_network_error(self):
        from app.services.yt_dlp_errors import NetworkError
        exc = NetworkError("Connection refused")
        self.assertIsNotNone(exc)

    def test_subtitle_missing(self):
        from app.services.yt_dlp_errors import SubtitleMissingError
        exc = SubtitleMissingError("No subtitles found")
        self.assertIsNotNone(exc)

    def test_extractor_not_supported(self):
        from app.services.yt_dlp_errors import ExtractorNotSupportedError
        exc = ExtractorNotSupportedError("Unsupported URL")
        self.assertIsNotNone(exc)

    def test_live_stream_error(self):
        from app.services.yt_dlp_errors import LiveStreamError
        exc = LiveStreamError("Stream is live")
        self.assertIsNotNone(exc)

    def test_unknown_error(self):
        from app.services.yt_dlp_errors import UnknownYTDLPError
        exc = UnknownYTDLPError("Unknown error")
        self.assertIsNotNone(exc)

    def test_is_native_ytdlp_exception(self):
        from app.services.yt_dlp_errors import is_native_ytdlp_exception
        result = is_native_ytdlp_exception(ValueError("test"))
        self.assertIsInstance(result, bool)

    def test_native_to_custom_map(self):
        from app.services.yt_dlp_errors import NATIVE_TO_CUSTOM
        self.assertIsInstance(NATIVE_TO_CUSTOM, dict)


class TestErrorMapper(unittest.TestCase):
    """Tests para error_mapper.py - mapeo de errores"""

    def test_map_video_unavailable_by_regex(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import VideoUnavailableError
        exc = ValueError("HTTP Error 410: Gone")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, VideoUnavailableError)

    def test_map_rate_limit_by_regex(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import RateLimitError
        exc = ValueError("HTTP Error 429: Too Many Requests")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, RateLimitError)

    def test_map_auth_by_regex(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import AuthRequiredError
        exc = ValueError("Sign in required to access this content")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, AuthRequiredError)

    def test_map_network_by_regex(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import NetworkError
        exc = ValueError("Connection refused to 127.0.0.1")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, NetworkError)

    def test_map_subtitle_missing_by_regex(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import SubtitleMissingError
        exc = ValueError("No subtitles available for this video")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, SubtitleMissingError)

    def test_map_unknown_to_unknown(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import UnknownYTDLPError
        exc = ValueError("Some random error that doesn't match any pattern")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, UnknownYTDLPError)

    def test_map_preserves_context(self):
        from app.services.error_mapper import map_yt_dlp_error
        exc = ValueError("HTTP Error 403")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com/video"})
        self.assertEqual(mapped.url, "http://test.com/video")
        self.assertIs(mapped.raw_error, exc)

    def test_map_extractor_not_supported(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import ExtractorNotSupportedError
        exc = ValueError("Unsupported URL: the protocol is not supported")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, ExtractorNotSupportedError)

    def test_map_live_stream(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import LiveStreamError
        exc = ValueError("This video is a live stream")
        mapped = map_yt_dlp_error(exc, {"url": "http://test.com"})
        self.assertIsInstance(mapped, LiveStreamError)

    def test_map_with_native_exception_in_cause(self):
        from app.services.error_mapper import map_yt_dlp_error
        from app.services.yt_dlp_errors import VideoUnavailableError
        native = ValueError("geo-restricted")
        native.__cause__ = type("GeoRestrictedError", (Exception,), {})()
        mapped = map_yt_dlp_error(native, {"url": "http://test.com"})
        self.assertIsNotNone(mapped)


class TestRetryDecorator(unittest.TestCase):
    """Tests para retry_decorator.py - reintentos inteligentes"""

    def test_success_first_attempt(self):
        from app.services.retry_decorator import retry_yt_dlp
        mock_fn = MagicMock(return_value="success")
        decorated = retry_yt_dlp(max_attempts=3)(mock_fn)
        result = decorated("url")
        self.assertEqual(result, "success")
        self.assertEqual(mock_fn.call_count, 1)

    def test_fail_fast_on_auth(self):
        from app.services.retry_decorator import retry_yt_dlp
        from app.services.yt_dlp_errors import AuthRequiredError
        mock_fn = MagicMock(side_effect=ValueError("Sign in required"))
        decorated = retry_yt_dlp(max_attempts=3)(mock_fn)
        with self.assertRaises(AuthRequiredError):
            decorated("url")
        self.assertEqual(mock_fn.call_count, 1)

    def test_fail_fast_on_unavailable(self):
        from app.services.retry_decorator import retry_yt_dlp
        from app.services.yt_dlp_errors import VideoUnavailableError
        mock_fn = MagicMock(side_effect=ValueError("HTTP Error 410"))
        decorated = retry_yt_dlp(max_attempts=3)(mock_fn)
        with self.assertRaises(VideoUnavailableError):
            decorated("url")
        self.assertEqual(mock_fn.call_count, 1)

    def test_fail_fast_on_subtitle_missing(self):
        from app.services.retry_decorator import retry_yt_dlp
        from app.services.yt_dlp_errors import SubtitleMissingError
        mock_fn = MagicMock(side_effect=ValueError("No subtitles available"))
        decorated = retry_yt_dlp(max_attempts=3)(mock_fn)
        with self.assertRaises(SubtitleMissingError):
            decorated("url")
        self.assertEqual(mock_fn.call_count, 1)

    def test_retry_on_rate_limit_then_success(self):
        from app.services.retry_decorator import retry_yt_dlp
        mock_fn = MagicMock(side_effect=[
            ValueError("HTTP Error 429"),
            ValueError("HTTP Error 429"),
            "success"
        ])
        decorated = retry_yt_dlp(max_attempts=3, base_delay=0.01)(mock_fn)
        result = decorated("url")
        self.assertEqual(result, "success")
        self.assertEqual(mock_fn.call_count, 3)

    def test_retry_on_network_error_then_success(self):
        from app.services.retry_decorator import retry_yt_dlp
        mock_fn = MagicMock(side_effect=[
            ValueError("Connection refused"),
            "success"
        ])
        decorated = retry_yt_dlp(max_attempts=3, base_delay=0.01)(mock_fn)
        result = decorated("url")
        self.assertEqual(result, "success")
        self.assertEqual(mock_fn.call_count, 2)

    def test_exhaust_retries_on_rate_limit(self):
        from app.services.retry_decorator import retry_yt_dlp
        from app.services.yt_dlp_errors import RateLimitError
        mock_fn = MagicMock(side_effect=ValueError("HTTP Error 429"))
        decorated = retry_yt_dlp(max_attempts=2, base_delay=0.01)(mock_fn)
        with self.assertRaises(RateLimitError):
            decorated("url")
        self.assertEqual(mock_fn.call_count, 2)

    def test_context_preserved_in_retry(self):
        from app.services.retry_decorator import retry_yt_dlp
        context_extractor = lambda *a, **kw: {"url": a[0]}
        mock_fn = MagicMock(side_effect=[
            ValueError("HTTP Error 429"),
            "success"
        ])
        decorated = retry_yt_dlp(max_attempts=3, base_delay=0.01, get_context=context_extractor)(mock_fn)
        result = decorated("http://test.com/video")
        self.assertEqual(result, "success")


class TestConfigRepairYtdlpCheck(unittest.TestCase):
    """Tests para el version-check de yt-dlp en config_repair_engine.py"""

    def test_check_ytdlp_version_returns_dict(self):
        from app.core.config_repair_engine import DependencyIntegrityValidator
        result = DependencyIntegrityValidator.check_ytdlp_version()
        self.assertIsInstance(result, dict)
        self.assertIn("installed", result)
        self.assertIn("version", result)
        self.assertIn("valid", result)

    def test_check_ytdlp_has_api_compatible_key(self):
        from app.core.config_repair_engine import DependencyIntegrityValidator
        result = DependencyIntegrityValidator.check_ytdlp_version()
        self.assertIn("api_compatible", result)


class TestAgentLoaderDeleted(unittest.TestCase):
    """Verificar que agent_loader.py fue eliminado"""

    def test_agent_loader_not_importable(self):
        with self.assertRaises(ImportError):
            import app.core.agent_loader

    def test_agent_loader_file_not_exists(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "app", "core", "agent_loader.py")
        self.assertFalse(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
