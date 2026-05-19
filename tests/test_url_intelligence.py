"""
Test Suite para URL Intelligence Modules - Módulos 1-10
=========================================================
Tests para validar:
- Módulo 1: URLSyntaxValidator
- Módulo 2: VideoIDExtractor
- Módulo 3: DomainWhitelist
- Módulo 4: DNSResolver
- Módulo 5: HTTPHeadValidator
- Módulo 6: SSLValidator
- Módulo 7: HTTPStatusInterpreter
- Módulo 8: RedirectChain
- Módulo 9: UserAgentRotator
- Módulo 10: ConnectionPool

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import sys
import unittest
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestURLSyntaxValidator(unittest.TestCase):
    """Tests para Módulo 1: URLSyntaxValidator"""

    def test_validator_creation(self):
        """Test de creación del validador."""
        from app.modules.cc_schema import URLSyntaxValidator
        validator = URLSyntaxValidator()
        self.assertIsNotNone(validator)

    def test_valid_https_url(self):
        """Test de URL HTTPS válida."""
        from app.modules.cc_schema import URLSyntaxValidator
        validator = URLSyntaxValidator()
        result = validator.validate("https://www.youtube.com/watch?v=abc123")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.scheme, "https")

    def test_valid_http_url(self):
        """Test de URL HTTP válida."""
        from app.modules.cc_schema import URLSyntaxValidator
        validator = URLSyntaxValidator()
        result = validator.validate("http://example.com/video")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.scheme, "http")

    def test_invalid_missing_scheme(self):
        """Test de URL sin esquema."""
        from app.modules.cc_schema import URLSyntaxValidator
        validator = URLSyntaxValidator()
        result = validator.validate("www.youtube.com/watch?v=abc")
        self.assertFalse(result.is_valid)
        self.assertIn("esquema", result.errors[0].lower())

    def test_invalid_unsupported_scheme(self):
        """Test de esquema no soportado."""
        from app.modules.cc_schema import URLSyntaxValidator
        validator = URLSyntaxValidator()
        result = validator.validate("ftp://example.com/file")
        self.assertFalse(result.is_valid)

    def test_normalize_url(self):
        """Test de normalización de URL."""
        from app.modules.cc_schema import URLSyntaxValidator
        validator = URLSyntaxValidator()
        normalized = validator.normalize("HTTPS://WWW.YOUTUBE.COM/WATCH?V=ABC123")
        self.assertIn("youtube.com", normalized.lower())
        self.assertTrue(normalized.startswith("https://"))


class TestVideoIDExtractor(unittest.TestCase):
    """Tests para Módulo 2: VideoIDExtractor"""

    def test_extractor_creation(self):
        """Test de creación del extractor."""
        from app.modules.cc_schema import VideoIDExtractor
        extractor = VideoIDExtractor()
        self.assertIsNotNone(extractor)

    def test_extract_standard_youtube(self):
        """Test de extracción de YouTube estándar."""
        from app.modules.cc_schema import VideoIDExtractor
        extractor = VideoIDExtractor()
        result = extractor.extract("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.video_id, "dQw4w9WgXcQ")
        self.assertEqual(result.platform.value, "youtube")

    def test_extract_youtu_be(self):
        """Test de extracción de youtu.be."""
        from app.modules.cc_schema import VideoIDExtractor
        extractor = VideoIDExtractor()
        result = extractor.extract("https://youtu.be/dQw4w9WgXcQ")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.video_id, "dQw4w9WgXcQ")

    def test_extract_vimeo(self):
        """Test de extracción de Vimeo."""
        from app.modules.cc_schema import VideoIDExtractor
        extractor = VideoIDExtractor()
        result = extractor.extract("https://vimeo.com/123456789")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.platform.value, "vimeo")

    def test_extract_invalid_url(self):
        """Test de URL inválida."""
        from app.modules.cc_schema import VideoIDExtractor
        extractor = VideoIDExtractor()
        result = extractor.extract("not-a-valid-url")
        self.assertFalse(result.is_valid)
        self.assertIsNone(result.video_id)

    def test_is_video_url(self):
        """Test de verificación de URL de video."""
        from app.modules.cc_schema import VideoIDExtractor
        extractor = VideoIDExtractor()
        self.assertTrue(extractor.is_video_url("https://www.youtube.com/watch?v=abc123"))
        self.assertFalse(extractor.is_video_url("https://example.com"))


class TestDomainWhitelist(unittest.TestCase):
    """Tests para Módulo 3: DomainWhitelist"""

    def test_whitelist_creation(self):
        """Test de creación del validador."""
        from app.modules.cc_schema import DomainWhitelist
        wl = DomainWhitelist()
        self.assertIsNotNone(wl)

    def test_allow_youtube(self):
        """Test de YouTube en whitelist."""
        from app.modules.cc_schema import DomainWhitelist
        wl = DomainWhitelist()
        result = wl.validate("https://www.youtube.com/watch?v=abc")
        self.assertTrue(result.is_allowed)
        self.assertEqual(result.status.value, "allowed")

    def test_allow_youtu_be(self):
        """Test de youtu.be en whitelist."""
        from app.modules.cc_schema import DomainWhitelist
        wl = DomainWhitelist()
        result = wl.validate("https://youtu.be/abc123")
        self.assertTrue(result.is_allowed)

    def test_allow_vimeo(self):
        """Test de Vimeo en whitelist."""
        from app.modules.cc_schema import DomainWhitelist
        wl = DomainWhitelist()
        result = wl.validate("https://vimeo.com/123456")
        self.assertTrue(result.is_allowed)

    def test_block_unknown_domain(self):
        """Test de dominio desconocido."""
        from app.modules.cc_schema import DomainWhitelist
        wl = DomainWhitelist()
        result = wl.validate("https://unknown-domain.xyz/video")
        self.assertFalse(result.is_allowed)
        self.assertEqual(result.status.value, "blocked")

    def test_custom_whitelist(self):
        """Test de whitelist personalizada."""
        from app.modules.cc_schema import DomainWhitelist
        wl = DomainWhitelist(whitelist={'example.com'})
        result = wl.validate("https://example.com/video")
        self.assertTrue(result.is_allowed)


class TestDNSResolver(unittest.TestCase):
    """Tests para Módulo 4: DNSResolver"""

    def test_resolver_creation(self):
        """Test de creación del resolvedor."""
        from app.modules.cc_schema import DNSResolver
        resolver = DNSResolver()
        self.assertIsNotNone(resolver)

    def test_resolve_google(self):
        """Test de resolución de google.com."""
        from app.modules.cc_schema import DNSResolver
        resolver = DNSResolver(timeout=5)
        result = resolver.resolve("google.com")
        self.assertEqual(result.status.value, "resolved")
        self.assertTrue(len(result.ip_addresses) > 0)

    def test_resolve_youtube(self):
        """Test de resolución de youtube.com."""
        from app.modules.cc_schema import DNSResolver
        resolver = DNSResolver()
        result = resolver.resolve("youtube.com")
        self.assertEqual(result.status.value, "resolved")

    def test_resolve_invalid_domain(self):
        """Test de dominio inválido."""
        from app.modules.cc_schema import DNSResolver
        resolver = DNSResolver()
        result = resolver.resolve("this-domain-does-not-exist-12345.com")
        self.assertEqual(result.status.value, "nxdomain")

    def test_is_resolvable(self):
        """Test de verificación de resolubilidad."""
        from app.modules.cc_schema import DNSResolver
        resolver = DNSResolver()
        self.assertTrue(resolver.is_resolvable("google.com"))
        self.assertFalse(resolver.is_resolvable("nonexistent-xyz-12345.com"))

    def test_clear_cache(self):
        """Test de limpieza de cache."""
        from app.modules.cc_schema import DNSResolver
        resolver = DNSResolver()
        resolver.resolve("google.com")
        resolver.clear_cache()
        self.assertEqual(len(resolver._cache), 0)


class TestHTTPHeadValidator(unittest.TestCase):
    """Tests para Módulo 5: HTTPHeadValidator"""

    def test_validator_creation(self):
        """Test de creación del validador."""
        from app.modules.cc_schema import HTTPHeadValidator
        validator = HTTPHeadValidator()
        self.assertIsNotNone(validator)

    def test_validate_google(self):
        """Test de validación de google.com."""
        from app.modules.cc_schema import HTTPHeadValidator
        validator = HTTPHeadValidator()
        result = validator.validate("https://www.google.com")
        self.assertIn(result.status.value, ["available", "unavailable"])

    def test_validate_nonexistent(self):
        """Test de URL inexistente."""
        from app.modules.cc_schema import HTTPHeadValidator
        validator = HTTPHeadValidator(timeout=5)
        result = validator.validate("https://this-domain-does-not-exist-xyz.com")
        self.assertEqual(result.status.value, "error")

    def test_is_available(self):
        """Test de verificación de disponibilidad."""
        from app.modules.cc_schema import HTTPHeadValidator
        validator = HTTPHeadValidator()
        is_available = validator.is_available("https://www.google.com")
        self.assertIsInstance(is_available, bool)

    def test_response_time_recorded(self):
        """Test de que response time es registrado."""
        from app.modules.cc_schema import HTTPHeadValidator
        validator = HTTPHeadValidator(timeout=10)
        result = validator.validate("https://www.google.com")
        self.assertGreater(result.response_time_ms, 0)

    def test_close_session(self):
        """Test de cierre de sesión."""
        from app.modules.cc_schema import HTTPHeadValidator
        validator = HTTPHeadValidator()
        validator.close()


class TestSSLValidator(unittest.TestCase):
    """Tests para Módulo 6: SSLValidator"""

    def test_validator_creation(self):
        """Test de creación del validador."""
        from app.modules.cc_schema import SSLValidator
        validator = SSLValidator()
        self.assertIsNotNone(validator)

    def test_validate_google_ssl(self):
        """Test de validación SSL de google.com."""
        from app.modules.cc_schema import SSLValidator
        validator = SSLValidator()
        result = validator.validate("https://www.google.com")
        self.assertIn(result.status.value, ["valid", "invalid", "error"])

    def test_validate_youtube_ssl(self):
        """Test de validación SSL de youtube.com."""
        from app.modules.cc_schema import SSLValidator
        validator = SSLValidator()
        result = validator.validate("https://www.youtube.com")
        self.assertIn(result.status.value, ["valid", "invalid"])

    def test_validate_http_fails(self):
        """Test de que HTTP falla para SSL."""
        from app.modules.cc_schema import SSLValidator
        validator = SSLValidator()
        result = validator.validate("http://www.example.com")
        self.assertEqual(result.status.value, "invalid")

    def test_is_valid_method(self):
        """Test del método is_valid."""
        from app.modules.cc_schema import SSLValidator
        validator = SSLValidator()
        is_valid = validator.is_valid("https://www.google.com")
        self.assertIsInstance(is_valid, bool)

    def test_extract_domain(self):
        """Test de extracción de dominio."""
        from app.modules.cc_schema import SSLValidator
        validator = SSLValidator()
        domain = validator._extract_domain("https://www.youtube.com/watch?v=abc")
        self.assertEqual(domain, "www.youtube.com")


class TestHTTPStatusInterpreter(unittest.TestCase):
    """Tests para Módulo 7: HTTPStatusInterpreter"""

    def test_interpreter_creation(self):
        """Test de creación del intérprete."""
        from app.modules.cc_schema import HTTPStatusInterpreter
        interpreter = HTTPStatusInterpreter()
        self.assertIsNotNone(interpreter)

    def test_interpret_200(self):
        """Test de código 200."""
        from app.modules.cc_schema import HTTPStatusInterpreter
        interpreter = HTTPStatusInterpreter()
        result = interpreter.interpret(200)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.category.value, "success")

    def test_interpret_404(self):
        """Test de código 404."""
        from app.modules.cc_schema import HTTPStatusInterpreter
        interpreter = HTTPStatusInterpreter()
        result = interpreter.interpret(404)
        self.assertEqual(result.status_code, 404)
        self.assertTrue(result.is_blocking)

    def test_interpret_403(self):
        """Test de código 403."""
        from app.modules.cc_schema import HTTPStatusInterpreter
        interpreter = HTTPStatusInterpreter()
        result = interpreter.interpret(403)
        self.assertEqual(result.status_code, 403)
        self.assertTrue(result.is_blocking)

    def test_interpret_429(self):
        """Test de código 429 (rate limit)."""
        from app.modules.cc_schema import HTTPStatusInterpreter
        interpreter = HTTPStatusInterpreter()
        result = interpreter.interpret(429)
        self.assertEqual(result.status_code, 429)

    def test_should_proceed(self):
        """Test de should_proceed."""
        from app.modules.cc_schema import HTTPStatusInterpreter
        interpreter = HTTPStatusInterpreter()
        self.assertTrue(interpreter.should_proceed(200))
        self.assertFalse(interpreter.should_proceed(404))

    def test_is_blocking(self):
        """Test de is_blocking."""
        from app.modules.cc_schema import HTTPStatusInterpreter
        interpreter = HTTPStatusInterpreter()
        self.assertFalse(interpreter.is_blocking(200))
        self.assertTrue(interpreter.is_blocking(404))
        self.assertTrue(interpreter.is_blocking(500))


class TestRedirectChain(unittest.TestCase):
    """Tests para Módulo 8: RedirectChain"""

    def test_chain_creation(self):
        """Test de creación del follower."""
        from app.modules.cc_schema import RedirectChain
        chain = RedirectChain()
        self.assertIsNotNone(chain)

    def test_no_redirect_google(self):
        """Test de URL sin redirect."""
        from app.modules.cc_schema import RedirectChain
        chain = RedirectChain()
        result = chain.follow("https://www.google.com")
        self.assertEqual(result.total_hops, 1)
        self.assertFalse(result.is_circular)

    def test_follow_youtu_be(self):
        """Test de seguimiento de youtu.be."""
        from app.modules.cc_schema import RedirectChain
        chain = RedirectChain(max_hops=5)
        result = chain.follow("https://youtu.be/dQw4w9WgXcQ")
        self.assertIsNotNone(result)

    def test_has_redirect(self):
        """Test de detección de redirects."""
        from app.modules.cc_schema import RedirectChain
        chain = RedirectChain()
        has_redirect = chain.has_redirect("https://youtu.be/abc123")
        self.assertIsInstance(has_redirect, bool)

    def test_resolve_short_url(self):
        """Test de resolución de URL corta."""
        from app.modules.cc_schema import RedirectChain
        chain = RedirectChain()
        result = chain.resolve_short_url("https://youtu.be/abc123")
        self.assertIsNotNone(result)

    def test_close(self):
        """Test de cierre."""
        from app.modules.cc_schema import RedirectChain
        chain = RedirectChain()
        chain.close()


class TestUserAgentRotator(unittest.TestCase):
    """Tests para Módulo 9: UserAgentRotator"""

    def test_rotator_creation(self):
        """Test de creación del rotator."""
        from app.modules.cc_schema import UserAgentRotator
        rotator = UserAgentRotator()
        self.assertIsNotNone(rotator)

    def test_get_user_agent(self):
        """Test de obtención de User-Agent."""
        from app.modules.cc_schema import UserAgentRotator
        rotator = UserAgentRotator()
        ua = rotator.get()
        self.assertIsInstance(ua, str)
        self.assertTrue(len(ua) > 0)

    def test_get_desktop(self):
        """Test de obtención de User-Agent de escritorio."""
        from app.modules.cc_schema import UserAgentRotator
        rotator = UserAgentRotator()
        ua = rotator.get_desktop()
        self.assertIn("Mozilla", ua)

    def test_get_mobile(self):
        """Test de obtención de User-Agent móvil."""
        from app.modules.cc_schema import UserAgentRotator
        rotator = UserAgentRotator()
        ua = rotator.get_mobile()
        self.assertIn("Mobile", ua)

    def test_get_info(self):
        """Test de extracción de información."""
        from app.modules.cc_schema import UserAgentRotator
        rotator = UserAgentRotator()
        ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0"
        info = rotator.get_info(ua)
        self.assertEqual(info.browser, "Chrome")
        self.assertEqual(info.os, "Windows")
        self.assertFalse(info.is_mobile)

    def test_history(self):
        """Test de historial."""
        from app.modules.cc_schema import UserAgentRotator
        rotator = UserAgentRotator()
        rotator.get()
        rotator.get()
        history = rotator.get_history()
        self.assertEqual(len(history), 2)

    def test_clear_history(self):
        """Test de limpieza de historial."""
        from app.modules.cc_schema import UserAgentRotator
        rotator = UserAgentRotator()
        rotator.get()
        rotator.clear_history()
        self.assertEqual(len(rotator.get_history()), 0)


class TestConnectionPool(unittest.TestCase):
    """Tests para Módulo 10: ConnectionPool"""

    def test_pool_creation(self):
        """Test de creación del pool."""
        from app.modules.cc_schema import ConnectionPool
        pool = ConnectionPool()
        self.assertIsNotNone(pool)

    def test_get_session(self):
        """Test de obtención de sesión."""
        from app.modules.cc_schema import ConnectionPool
        pool = ConnectionPool()
        session = pool.get_session()
        self.assertIsNotNone(session)

    def test_session_reuse(self):
        """Test de reutilización de sesión."""
        from app.modules.cc_schema import ConnectionPool
        pool = ConnectionPool()
        session1 = pool.get_session()
        session2 = pool.get_session()
        self.assertEqual(id(session1), id(session2))

    def test_get_stats(self):
        """Test de obtención de estadísticas."""
        from app.modules.cc_schema import ConnectionPool
        pool = ConnectionPool()
        pool.get_session()
        stats = pool.get_stats()
        self.assertEqual(stats.total_connections, 10)
        self.assertGreater(stats.connections_created, 0)

    def test_context_manager(self):
        """Test de uso como context manager."""
        from app.modules.cc_schema import ConnectionPool
        with ConnectionPool() as pool:
            session = pool.get_session()
            self.assertIsNotNone(session)

    def test_close(self):
        """Test de cierre del pool."""
        from app.modules.cc_schema import ConnectionPool
        pool = ConnectionPool()
        pool.get_session()
        pool.close()


class TestCookieJar(unittest.TestCase):
    """Tests para Módulo 31: CookieJar"""

    def test_jar_creation(self):
        """Test de creación del cookie jar."""
        from app.modules.cc_schema import CookieJar
        jar = CookieJar()
        self.assertIsNotNone(jar)

    def test_add_cookie(self):
        """Test de añadir cookie."""
        from app.modules.cc_schema import CookieJar
        jar = CookieJar()
        result = jar.add_cookie(
            name="session_id",
            value="abc123",
            domain="youtube.com",
            path="/"
        )
        self.assertTrue(result.success)
        self.assertEqual(result.cookies_count, 1)

    def test_get_cookie(self):
        """Test de obtener cookie."""
        from app.modules.cc_schema import CookieJar
        jar = CookieJar()
        jar.add_cookie("test", "value", "example.com", "/")
        result = jar.get_cookie("test", "example.com", "/")
        self.assertTrue(result.success)
        self.assertEqual(result.cookie.value, "value")

    def test_clear_cookies(self):
        """Test de limpiar cookies."""
        from app.modules.cc_schema import CookieJar
        jar = CookieJar()
        jar.add_cookie("test1", "val1", "example.com", "/")
        jar.add_cookie("test2", "val2", "example.com", "/")
        self.assertEqual(jar.get_cookies_count(), 2)
        
        result = jar.clear_cookies()
        self.assertTrue(result.success)
        self.assertEqual(jar.get_cookies_count(), 0)


class TestRequestQueue(unittest.TestCase):
    """Tests para Módulo 32: RequestQueue"""

    def test_queue_creation(self):
        """Test de creación de la cola."""
        from app.modules.cc_schema import RequestQueue
        queue = RequestQueue()
        self.assertIsNotNone(queue)

    def test_enqueue_request(self):
        """Test de encolar request."""
        from app.modules.cc_schema import RequestQueue
        queue = RequestQueue()
        result = queue.enqueue(
            url="https://example.com",
            method="GET",
            priority=1
        )
        self.assertTrue(result.success)
        self.assertEqual(result.queue_size, 1)

    def test_dequeue_request(self):
        """Test de desencolar request."""
        from app.modules.cc_schema import RequestQueue
        queue = RequestQueue()
        queue.enqueue("https://example.com", "GET", 1)
        result = queue.dequeue()
        self.assertTrue(result.success)
        self.assertIsNotNone(result.request)
        self.assertEqual(result.request.url, "https://example.com")

    def test_priority_ordering(self):
        """Test de ordenamiento por prioridad."""
        from app.modules.cc_schema import RequestQueue, RequestPriority
        queue = RequestQueue()
        
        # Encolar con diferentes prioridades
        queue.enqueue("low", "GET", RequestPriority.LOW.value)
        queue.enqueue("high", "GET", RequestPriority.HIGH.value)
        queue.enqueue("normal", "GET", RequestPriority.NORMAL.value)
        
        # El primero debe ser alta prioridad
        result1 = queue.dequeue()
        self.assertEqual(result1.request.url, "high")
        
        # El segundo debe ser normal
        result2 = queue.dequeue()
        self.assertEqual(result2.request.url, "normal")
        
        # El tercero debe ser baja
        result3 = queue.dequeue()
        self.assertEqual(result3.request.url, "low")


class TestRetryLogic(unittest.TestCase):
    """Tests para Módulo 33: RetryLogic"""

    def test_retry_handler_creation(self):
        """Test de creación del retry handler."""
        from app.modules.cc_schema import SmartRetryHandler
        handler = SmartRetryHandler()
        self.assertIsNotNone(handler)

    def test_should_retry_timeout(self):
        """Test de decisión de reintento por timeout."""
        from app.modules.cc_schema import SmartRetryHandler
        handler = SmartRetryHandler()
        
        # Simular excepción de timeout
        try:
            raise TimeoutError("Request timeout")
        except TimeoutError as e:
            should_retry = handler.should_retry(e, attempt=1)
            self.assertTrue(should_retry)

    def test_should_not_retry_after_max_attempts(self):
        """Test de no reintentar después de máximo intentos."""
        from app.modules.cc_schema import SmartRetryHandler
        handler = SmartRetryHandler(max_attempts=2)
        
        try:
            raise ConnectionError("Failed")
        except ConnectionError as e:
            # Intento 1: debería reintentar
            self.assertTrue(handler.should_retry(e, attempt=1))
            # Intento 2: ya no debería reintentar (máximo alcanzado)
            self.assertFalse(handler.should_retry(e, attempt=2))


class TestTimeoutConfig(unittest.TestCase):
    """Tests para Módulo 34: TimeoutConfig"""

    def test_config_creation(self):
        """Test de creación de configuración de timeout."""
        from app.modules.cc_schema import TimeoutConfig
        config = TimeoutConfig()
        self.assertIsNotNone(config)

    def test_get_timeout_for_profile(self):
        """Test de obtener timeout según perfil."""
        from app.modules.cc_schema import TimeoutConfig, TimeoutProfile
        config = TimeoutConfig()
        
        timeout = config.get_timeout(TimeoutProfile.FAST)
        self.assertIsInstance(timeout, float)
        self.assertGreater(timeout, 0)
        
        timeout = config.get_timeout(TimeoutProfile.SLOW)
        self.assertIsInstance(timeout, float)
        self.assertGreater(timeout, 0)

    def test_is_timeout_exceeded(self):
        """Test de verificar si timeout fue excedido."""
        from app.modules.cc_schema import TimeoutConfig
        config = TimeoutConfig(total_timeout=5.0)
        
        # No excedido
        self.assertFalse(config.is_timeout_exceeded(3.0))
        # Excedido
        self.assertTrue(config.is_timeout_exceeded(6.0))


class TestBandwidthThrottler(unittest.TestCase):
    """Tests para Módulo 35: BandwidthThrottler"""

    def test_throttler_creation(self):
        """Test de creación del throttler."""
        from app.modules.cc_schema import BandwidthThrottler
        throttler = BandwidthThrottler()
        self.assertIsNotNone(throttler)

    def test_set_rate(self):
        """Test de establecer tasa de throttling."""
        from app.modules.cc_schema import BandwidthThrottler
        throttler = BandwidthThrottler()
        result = throttler.set_rate(1000)  # 1 KB/s
        self.assertTrue(result.success)
        self.assertEqual(throttler.get_current_rate(), 1000)

    def test_should_throttle(self):
        """Test de determinar si debe throttlear."""
        from app.modules.cc_schema import BandwidthThrottler
        throttler = BandwidthThrottler()
        throttler.set_rate(1000)  # 1 KB/s
        
        # Sin uso reciente, no debería throttlear inicialmente
        should_throttle = throttler.should_throttle(500)  # 500 bytes
        self.assertIsInstance(should_throttle, bool)


class TestResponseCache(unittest.TestCase):
    """Tests para Módulo 36: ResponseCache"""

    def test_cache_creation(self):
        """Test de creación del cache."""
        from app.modules.cc_schema import ResponseCache
        cache = ResponseCache()
        self.assertIsNotNone(cache)

    def test_put_and_get(self):
        """Test de poner y obtener del cache."""
        from app.modules.cc_schema import ResponseCache
        cache = ResponseCache()
        
        # Put
        result = cache.put(
            key="test_key",
            value={"data": "test"},
            ttl=60
        )
        self.assertTrue(result.success)
        
        # Get
        result = cache.get("test_key")
        self.assertTrue(result.success)
        self.assertEqual(result.value["data"], "test")

    def test_cache_miss(self):
        """Test de cache miss."""
        from app.modules.cc_schema import ResponseCache
        cache = ResponseCache()
        result = cache.get("nonexistent_key")
        self.assertFalse(result.success)
        self.isNone(result.value)


class TestVerificationReport(unittest.TestCase):
    """Tests para Módulo 37: VerificationReport"""

    def test_report_creation(self):
        """Test de creación del reporte."""
        from app.modules.cc_schema import VerificationReport
        report = VerificationReport()
        self.assertIsNotNone(report)

    def test_add_check(self):
        """Test de añadir verificación."""
        from app.modules.cc_schema import VerificationReport, VerificationStatus
        report = VerificationReport()
        result = report.add_check(
            name="ssl_check",
            status=VerificationStatus.PASSED,
            details={"certificate_valid": True}
        )
        self.assertTrue(result.success)
        self.assertEqual(report.get_checks_count(), 1)

    def test_get_summary(self):
        """Test de obtener resumen."""
        from app.modules.cc_schema import VerificationReport, VerificationStatus
        report = VerificationReport()
        report.add_check("check1", VerificationStatus.PASSED, {})
        report.add_check("check2", VerificationStatus.FAILED, {})
        
        summary = report.get_summary()
        self.assertEqual(summary["total_checks"], 2)
        self.assertEqual(summary["passed"], 1)
        self.assertEqual(summary["failed"], 1)


class TestBatchURLValidator(unittest.TestCase):
    """Tests para Módulo 38: BatchURLValidator"""

    def test_validator_creation(self):
        """Test de creación del validador de lotes."""
        from app.modules.cc_schema import BatchURLValidator
        validator = BatchURLValidator()
        self.assertIsNotNone(validator)

    def test_validate_empty_batch(self):
        """Test de validar lote vacío."""
        from app.modules.cc_schema import BatchURLValidator
        validator = BatchURLValidator()
        result = validator.validate_batch([])
        self.assertEqual(result.total_urls, 0)
        self.assertEqual(result.valid_urls, 0)
        self.assertEqual(result.invalid_urls, 0)

    def test_add_validator(self):
        """Test de añadir validador."""
        from app.modules.cc_schema import BatchURLValidator
        validator = BatchURLValidator()
        
        def dummy_validator(url):
            return {"valid": True, "message": "OK"}
        
        validator.add_validator(dummy_validator)
        self.assertEqual(len(validator.validators), 1)


class TestURLNormalizationEngine(unittest.TestCase):
    """Tests para Módulo 39: URLNormalizationEngine"""

    def test_engine_creation(self):
        """Test de creación del motor de normalización."""
        from app.modules.cc_schema import URLNormalizationEngine
        engine = URLNormalizationEngine()
        self.assertIsNotNone(engine)

    def test_normalize_https(self):
        """Test de normalización a HTTPS."""
        from app.modules.cc_schema import URLNormalizationEngine
        engine = URLNormalizationEngine(force_https=True)
        result = engine.normalize("http://youtube.com/watch?v=abc")
        self.assertTrue(result.is_changed)
        self.assertEqual(result.normalized_url, "https://youtube.com/watch?v=abc")

    def test_normalize_case(self):
        """Test de normalización de caso."""
        from app.modules.cc_schema import URLNormalizationEngine
        engine = URLNormalizationEngine()
        result = engine.normalize("HTTPS://YOUTUBE.COM/WATCH?V=ABC")
        self.assertTrue(result.is_changed)
        self.assertEqual(result.normalized_url, "https://youtube.com/watch?v=ABC")

    def test_remove_fragment(self):
        """Test de remover fragment."""
        from app.modules.cc_schema import URLNormalizationEngine
        engine = URLNormalizationEngine(remove_fragment=True)
        result = engine.normalize("https://youtube.com/watch?v=abc#t=10s")
        self.assertTrue(result.is_changed)
        self.assertEqual(result.normalized_url, "https://youtube.com/watch?v=abc")
        self.assertEqual(result.fragment, "")


class TestURLBlacklistChecker(unittest.TestCase):
    """Tests para Módulo 40: URLBlacklistChecker"""

    def test_checker_creation(self):
        """Test de creación del checker de blacklist."""
        from app.modules.cc_schema import URLBlacklistChecker
        checker = URLBlacklistChecker()
        self.assertIsNotNone(checker)

    def test_check_clean_url(self):
        """Test de verificar URL limpia."""
        from app.modules.cc_schema import URLBlacklistChecker
        checker = URLBlacklistChecker()
        result = checker.check_blacklist("https://youtube.com/watch?v=abc")
        self.assertFalse(result.is_blacklisted)
        self.assertEqual(result.reason, "not_found_in_blacklists")

    def test_check_blacklisted_url(self):
        """Test de verificar URL en blacklist."""
        from app.modules.cc_schema import URLBlacklistChecker
        checker = URLBlacklistChecker()
        # Usar un dominio de la blacklist interna
        result = checker.check_blacklist("http://malware-site.com/bad")
        self.assertTrue(result.is_blacklisted)
        self.assertIn("domain_in_internal", result.reason)


class TestNetworkConnectivityChecker(unittest.TestCase):
    """Tests para Módulo 41: NetworkConnectivityChecker"""

    def test_checker_creation(self):
        """Test de creación del checker de conectividad."""
        from app.modules.cc_schema import NetworkConnectivityChecker
        checker = NetworkConnectivityChecker()
        self.assertIsNotNone(checker)

    def test_is_reachable_method(self):
        """Test del método is_reachable."""
        from app.modules.cc_schema import NetworkConnectivityChecker
        checker = NetworkConnectivityChecker()
        # Este test puede variar según conectividad de red
        # Solo verificamos que retorna boolean
        result = checker.is_reachable("https://www.google.com")
        self.assertIsInstance(result, bool)


if __name__ == '__main__':
    unittest.main()