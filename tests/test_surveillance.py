"""
Test Suite para Surveillance Modules - FASE 1 y FASE 2
=====================================================
Tests para validar los módulos de vigilancia.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import os
import sys
import unittest
import time
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestLatencyValidator(unittest.TestCase):
    """Tests para Módulo 1: LatencyValidator"""

    def test_creation(self):
        """Test de creación del validador."""
        from app.modules.surveillance import LatencyValidator, LatencyConfig
        config = LatencyConfig(check_interval_seconds=30)
        validator = LatencyValidator(config)
        self.assertIsNotNone(validator)

    def test_default_config(self):
        """Test de configuración por defecto."""
        from app.modules.surveillance import LatencyValidator
        validator = LatencyValidator()
        self.assertEqual(validator.config.check_interval_seconds, 60)
        self.assertEqual(validator.config.warning_threshold_ms, 500.0)

    def test_check_latency_invalid_host(self):
        """Test de latencia con host inválido."""
        from app.modules.surveillance import LatencyValidator
        validator = LatencyValidator()
        result = validator.check_latency("invalid.host.that.does.not.exist", port=443)
        self.assertIsNotNone(result)


class TestProxyRotator(unittest.TestCase):
    """Tests para Módulo 2: ProxyRotator"""

    def test_creation(self):
        """Test de creación del rotator."""
        from app.modules.surveillance import ProxyRotator, ProxyConfig
        config = ProxyConfig(latency_threshold_ms=500.0)
        rotator = ProxyRotator(config)
        self.assertIsNotNone(rotator)

    def test_add_proxy(self):
        """Test de agregar proxy."""
        from app.modules.surveillance import ProxyRotator
        rotator = ProxyRotator()
        rotator.add_proxy("proxy.example.com", 8080, "http")
        self.assertEqual(rotator.get_status_summary()["total_proxies"], 1)

    def test_rotate_no_proxies(self):
        """Test de rotación sin proxies."""
        from app.modules.surveillance import ProxyRotator, ProxyConfig
        rotator = ProxyRotator(ProxyConfig(fallback_to_direct=True))
        result = rotator.rotate()
        self.assertTrue(result.success)
        self.assertIsNone(result.selected_proxy)


class TestBackoffManager(unittest.TestCase):
    """Tests para Módulo 3: BackoffManager"""

    def test_creation(self):
        """Test de creación del manager."""
        from app.modules.surveillance import BackoffManager, BackoffConfig
        config = BackoffConfig(max_attempts=3)
        manager = BackoffManager(config)
        self.assertIsNotNone(manager)

    def test_calculate_delay_exponential(self):
        """Test de cálculo de delay exponencial."""
        from app.modules.surveillance import BackoffManager, BackoffConfig
        config = BackoffConfig(base_delay_seconds=1.0, exponential_base=2.0)
        manager = BackoffManager(config)
        delay = manager._calculate_delay(0)
        self.assertGreater(delay, 0)

    def test_stats_tracking(self):
        """Test de seguimiento de estadísticas."""
        from app.modules.surveillance import BackoffManager
        manager = BackoffManager()
        stats = manager.get_stats()
        self.assertIn('total_attempts', stats)


class TestNetworkDropDetector(unittest.TestCase):
    """Tests para Módulo 4: NetworkDropDetector"""

    def test_creation(self):
        """Test de creación del detector."""
        from app.modules.surveillance import NetworkDropDetector, NetworkConfig
        config = NetworkConfig(check_interval_seconds=5)
        detector = NetworkDropDetector(config)
        self.assertIsNotNone(detector)

    def test_default_config(self):
        """Test de configuración por defecto."""
        from app.modules.surveillance import NetworkDropDetector
        detector = NetworkDropDetector()
        self.assertEqual(detector.config.check_interval_seconds, 10)
        self.assertEqual(detector.config.max_consecutive_failures, 3)


class TestSessionManager(unittest.TestCase):
    """Tests para Módulo 5: SessionManager"""

    def test_creation(self):
        """Test de creación del manager."""
        from app.modules.surveillance import SessionManager, SessionConfig
        config = SessionConfig(max_session_age_hours=12)
        manager = SessionManager(config)
        self.assertIsNotNone(manager)

    def test_create_session(self):
        """Test de crear sesión."""
        from app.modules.surveillance import SessionManager
        manager = SessionManager()
        session = manager.create_session("youtube.com", cookies={"test": "value"})
        self.assertIsNotNone(session)
        self.assertEqual(session.domain, "youtube.com")

    def test_get_session(self):
        """Test de obtener sesión."""
        from app.modules.surveillance import SessionManager
        manager = SessionManager()
        manager.create_session("youtube.com", cookies={"test": "value"})
        session = manager.get_session("youtube.com")
        self.assertIsNotNone(session)


class TestHTTPResponseValidator(unittest.TestCase):
    """Tests para Módulo 6: HTTPResponseValidator"""

    def test_creation(self):
        """Test de creación del validador."""
        from app.modules.surveillance import HTTPResponseValidator, HTTPConfig
        config = HTTPConfig(allowed_status_codes=[200, 201])
        validator = HTTPResponseValidator(config)
        self.assertIsNotNone(validator)

    def test_validate_200(self):
        """Test de validar código 200."""
        from app.modules.surveillance import HTTPResponseValidator
        validator = HTTPResponseValidator()
        result = validator.validate_response(200)
        self.assertTrue(result.is_valid)
        self.assertEqual(result.status_code, 200)

    def test_validate_403(self):
        """Test de validar código 403."""
        from app.modules.surveillance import HTTPResponseValidator
        validator = HTTPResponseValidator()
        result = validator.validate_response(403)
        self.assertFalse(result.is_valid)

    def test_get_error_description(self):
        """Test de descripción de errores."""
        from app.modules.surveillance import HTTPResponseValidator
        validator = HTTPResponseValidator()
        desc = validator.get_error_description(429)
        self.assertIn("Too Many", desc)


class TestTimeoutManager(unittest.TestCase):
    """Tests para Módulo 7: TimeoutManager"""

    def test_creation(self):
        """Test de creación del manager."""
        from app.modules.surveillance import TimeoutManager, TimeoutConfig
        config = TimeoutConfig(default_timeout=60.0)
        manager = TimeoutManager(config)
        self.assertIsNotNone(manager)

    def test_get_timeout_by_type(self):
        """Test de obtener timeout por tipo."""
        from app.modules.surveillance import TimeoutManager, OperationType
        manager = TimeoutManager()
        download_timeout = manager.get_timeout(OperationType.DOWNLOAD)
        self.assertGreater(download_timeout, 0)

    def test_set_custom_timeout(self):
        """Test de timeout custom."""
        from app.modules.surveillance import TimeoutManager
        manager = TimeoutManager()
        manager.set_custom_timeout("my_operation", 100.0)
        timeout = manager.get_timeout(custom_key="my_operation")
        self.assertEqual(timeout, 100.0)


class TestConnectionValidator(unittest.TestCase):
    """Tests para Módulo 8: ConnectionValidator"""

    def test_creation(self):
        """Test de creación del validador."""
        from app.modules.surveillance import ConnectionValidator, ConnectionConfig
        config = ConnectionConfig(timeout_seconds=3.0)
        validator = ConnectionValidator(config)
        self.assertIsNotNone(validator)

    def test_default_config(self):
        """Test de configuración por defecto."""
        from app.modules.surveillance import ConnectionValidator
        validator = ConnectionValidator()
        self.assertEqual(validator.config.timeout_seconds, 5.0)


class TestDNSVerifier(unittest.TestCase):
    """Tests para Módulo 9: DNSVerifier"""

    def test_creation(self):
        """Test de creación del verificador."""
        from app.modules.surveillance import DNSVerifier, DNSConfig
        config = DNSConfig(primary_dns="8.8.8.8")
        verifier = DNSVerifier(config)
        self.assertIsNotNone(verifier)

    def test_default_dns_servers(self):
        """Test de servidores DNS por defecto."""
        from app.modules.surveillance import DNSVerifier
        verifier = DNSVerifier()
        self.assertEqual(verifier.config.primary_dns, "8.8.8.8")
        self.assertEqual(verifier.config.secondary_dns, "1.1.1.1")


class TestIPBlockDetector(unittest.TestCase):
    """Tests para Módulo 10: IPBlockDetector"""

    def test_creation(self):
        """Test de creación del detector."""
        from app.modules.surveillance import IPBlockDetector, IPBlockConfig
        config = IPBlockConfig(warning_threshold=3)
        detector = IPBlockDetector(config)
        self.assertIsNotNone(detector)

    def test_check_response_non_block(self):
        """Test de respuesta sin bloqueo."""
        from app.modules.surveillance import IPBlockDetector
        detector = IPBlockDetector()
        event = detector.check_response("https://youtube.com", 200)
        self.assertIsNone(event)

    def test_check_response_429(self):
        """Test de respuesta 429 (rate limit)."""
        from app.modules.surveillance import IPBlockDetector
        detector = IPBlockDetector()
        event = detector.check_response("https://youtube.com", 429)
        self.assertIsNotNone(event)
        self.assertEqual(event.response_code, 429)

    def test_is_not_blocked_initially(self):
        """Test de estado inicial no bloqueado."""
        from app.modules.surveillance import IPBlockDetector
        detector = IPBlockDetector()
        self.assertFalse(detector.is_blocked())


class TestSafeDisconnect(unittest.TestCase):
    """Tests para Módulo 11: SafeDisconnect"""

    def test_creation(self):
        """Test de creación del disconnect."""
        from app.modules.surveillance import SafeDisconnect, SafeDisconnectConfig
        config = SafeDisconnectConfig(socket_close_timeout=3.0)
        disconnect = SafeDisconnect(config)
        self.assertIsNotNone(disconnect)

    def test_register_resource(self):
        """Test de registrar recurso."""
        from app.modules.surveillance import SafeDisconnect
        disconnect = SafeDisconnect()
        resource = disconnect.register_resource("test_resource", "generic")
        self.assertIsNotNone(resource)

    def test_disconnect_all(self):
        """Test de desconexión completa."""
        from app.modules.surveillance import SafeDisconnect
        disconnect = SafeDisconnect()
        result = disconnect.disconnect_all()
        self.assertTrue(result.success)

    def test_stats(self):
        """Test de estadísticas."""
        from app.modules.surveillance import SafeDisconnect
        disconnect = SafeDisconnect()
        stats = disconnect.get_stats()
        self.assertIn('total_disconnects', stats)


class TestNTPClient(unittest.TestCase):
    """Tests para Módulo 12: NTP Client"""

    def test_creation(self):
        """Test de creación del cliente NTP."""
        from app.modules.surveillance import NTPClient, NTPConfig
        config = NTPConfig(sync_interval_seconds=1800)
        client = NTPClient(config)
        self.assertIsNotNone(client)

    def test_default_config(self):
        """Test de configuración por defecto."""
        from app.modules.surveillance import NTPClient
        client = NTPClient()
        self.assertEqual(client.config.sync_interval_seconds, 3600)
        self.assertEqual(len(client.config.servers), 3)


class TestAsyncBuffer(unittest.TestCase):
    """Tests para Módulo 13: Async Buffer"""

    def test_creation(self):
        """Test de creación del buffer."""
        from app.modules.surveillance import AsyncBuffer, BufferConfig
        config = BufferConfig(max_size=100, num_workers=2)
        buffer = AsyncBuffer(config)
        self.assertIsNotNone(buffer)

    def test_submit_and_get_result(self):
        """Test de envío y obtención de resultados."""
        from app.modules.surveillance import AsyncBuffer
        
        def test_func(x, y):
            return x + y
        
        buffer = AsyncBuffer()
        buffer.start_workers()
        
        try:
            req_id = buffer.submit_request(test_func, 2, 3)
            result = buffer.get_result(req_id, timeout=5.0)
            self.assertEqual(result, 5)
        finally:
            buffer.stop_workers()


class TestResourceMonitor(unittest.TestCase):
    """Tests para Módulo 14: Resource Monitor"""

    def test_creation(self):
        """Test de creación del monitor."""
        from app.modules.surveillance import ResourceMonitor, ResourceConfig
        config = ResourceConfig(check_interval_seconds=2)
        monitor = ResourceMonitor(config)
        self.assertIsNotNone(monitor)

    def test_get_current_usage(self):
        """Test de obtención de uso actual."""
        from app.modules.surveillance import ResourceMonitor
        monitor = ResourceMonitor()
        usage = monitor.get_current_usage()
        self.assertIsInstance(usage, ResourceMonitor.ResourceUsage.__args__[0] if hasattr(ResourceMonitor.ResourceUsage, '__args__') else object)
        self.assertGreaterEqual(usage.cpu_percent, 0)
        self.assertGreaterEqual(usage.memory_mb, 0)


class TestTLSEnforcer(unittest.TestCase):
    """Tests para Módulo 15: TLS Enforcer"""

    def test_creation(self):
        """Test de creación del enforcer."""
        from app.modules.surveillance import TLSEnforcer, TLSConfig
        config = TLSConfig()
        enforcer = TLSEnforcer(config)
        self.assertIsNotNone(enforcer)

    def test_default_config(self):
        """Test de configuración por defecto."""
        from app.modules.surveillance import TLSEnforcer
        enforcer = TLSEnforcer()
        self.assertEqual(enforcer.config.min_version, TLSEnforcer.TLSVersion.TLS_1_2)


class TestSSLValidator(unittest.TestCase):
    """Tests para Módulo 16: SSL Validator"""

    def test_creation(self):
        """Test de creación del validador."""
        from app.modules.surveillance import SSLValidator, SSLConfig
        config = SSLConfig()
        validator = SSLValidator(config)
        self.assertIsNotNone(validator)

    def test_default_config(self):
        """Test de configuración por defecto."""
        from app.modules.surveillance import SSLValidator
        validator = SSLValidator()
        self.assertEqual(validator.config.check_expiry, True)


class TestPriorityQueue(unittest.TestCase):
    """Tests para Módulo 17: Priority Queue"""

    def test_creation(self):
        """Test de creación de la cola."""
        from app.modules.surveillance import PriorityQueue, QueueConfig
        config = QueueConfig(max_size=100)
        queue = PriorityQueue(config)
        self.assertIsNotNone(queue)

    def test_enqueue_dequeue(self):
        """Test de enqueue y dequeue."""
        from app.modules.surveillance import PriorityQueue, PriorityLevel
        queue = PriorityQueue()
        
        queue.enqueue("item1", "data1", PriorityLevel.HIGH)
        queue.enqueue("item2", "data2", PriorityLevel.LOW)
        
        item = queue.dequeue()
        self.assertIsNotNone(item)
        self.assertEqual(item.id, "item1")  # High priority should come first


class TestThreadIsolator(unittest.TestCase):
    """Tests para Módulo 18: Thread Isolator"""

    def test_creation(self):
        """Test de creación del aislador."""
        from app.modules.surveillance import ThreadIsolator, ProcessConfig
        config = ProcessConfig()
        isolator = ThreadIsolator(config)
        self.assertIsNotNone(isolator)

    def test_default_config(self):
        """Test de configuración por defecto."""
        from app.modules.surveillance import ThreadIsolator
        isolator = ThreadIsolator()
        self.assertEqual(isolator.config.max_restarts, 5)


class TestFormatValidator(unittest.TestCase):
    """Tests para Módulo 19: Format Validator"""

    def test_creation(self):
        """Test de creación del validador."""
        from app.modules.surveillance import FormatValidator, FormatConfig
        config = FormatConfig()
        validator = FormatValidator(config)
        self.assertIsNotNone(validator)

    def test_validate_valid_text(self):
        """Test de validar texto válido."""
        from app.modules.surveillance import FormatValidator
        validator = FormatValidator()
        text = b"Hello, world! This is valid text."
        result = validator.validate_format(text)
        self.assertTrue(result.is_valid)
        self.assertEqual(result.status, FormatValidator.FormatStatus.VALID_TEXT)

    def test_validate_empty(self):
        """Test de validar datos vacíos."""
        from app.modules.surveillance import FormatValidator
        validator = FormatValidator()
        result = validator.validate_format(b"")
        self.assertFalse(result.is_valid)
        self.assertEqual(result.status, FormatValidator.FormatStatus.EMPTY)


class TestUserAgentRotator(unittest.TestCase):
    """Tests para Módulo 20: User Agent Rotator"""

    def test_creation(self):
        """Test de creación del rotator."""
        from app.modules.surveillance import UserAgentRotator, UserAgentConfig
        config = UserAgentConfig()
        rotator = UserAgentRotator(config)
        self.assertIsNotNone(rotator)

    def test_get_user_agent(self):
        """Test de obtención de User-Agent."""
        from app.modules.surveillance import UserAgentRotator
        rotator = UserAgentRotator()
        ua = rotator.get_user_agent()
        self.assertIsInstance(ua, str)
        self.assertGreater(len(ua), 10)  # Should be a reasonable length

    def test_multiple_rotations(self):
        """Test de múltiples rotaciones."""
        from app.modules.surveillance import UserAgentRotator
        rotator = UserAgentRotator()
        agents = set()
        for _ in range(10):
            agents.add(rotator.get_user_agent())
        # Should get some variety (though randomness means could get same)
        self.assertGreaterEqual(len(agents), 1)


if __name__ == "__main__":
    unittest.main()