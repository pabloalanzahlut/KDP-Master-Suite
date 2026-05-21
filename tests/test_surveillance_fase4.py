"""
Tests para Módulos FASE 4 - ESENCIALES
=====================================

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestNTPSynchronizer(unittest.TestCase):
    """Tests para NTPSynchronizer"""

    def test_creation(self):
        from app.modules.surveillance import NTPSynchronizer
        n = NTPSynchronizer()
        self.assertIsNotNone(n)

    def test_get_status(self):
        from app.modules.surveillance import NTPSynchronizer
        n = NTPSynchronizer()
        status = n.get_status()
        self.assertIn("status", status)


class TestFallbackDNS(unittest.TestCase):
    """Tests para FallbackDNSResolver"""

    def test_creation(self):
        from app.modules.surveillance import FallbackDNSResolver
        d = FallbackDNSResolver()
        self.assertIsNotNone(d)

    def test_stats(self):
        from app.modules.surveillance import FallbackDNSResolver
        d = FallbackDNSResolver()
        stats = d.get_stats()
        self.assertIn("primary_servers", stats)


class TestCertificateChainValidator(unittest.TestCase):
    """Tests para CertificateChainValidator"""

    def test_creation(self):
        from app.modules.surveillance import CertificateChainValidator
        v = CertificateChainValidator()
        self.assertIsNotNone(v)


class TestRequestPrioritizer(unittest.TestCase):
    """Tests para RequestPrioritizer"""

    def test_creation(self):
        from app.modules.surveillance import RequestPrioritizer, RequestType
        p = RequestPrioritizer()
        self.assertIsNotNone(p)

    def test_add_request(self):
        from app.modules.surveillance import RequestPrioritizer, RequestType
        p = RequestPrioritizer()
        p.add("req1", "http://test.com/video.vtt", RequestType.SUBTITLE)
        sizes = p.get_queue_sizes()
        self.assertGreaterEqual(sizes["HIGH"], 0)

    def test_priority_detection(self):
        from app.modules.surveillance import RequestPrioritizer, RequestType, RequestPriority
        p = RequestPrioritizer()
        p.add("req1", "http://test.com/video.vtt", RequestType.SUBTITLE)
        req = p.get_next()
        self.assertEqual(req.priority, RequestPriority.HIGH)


class TestConfigPersister(unittest.TestCase):
    """Tests para ConfigPersister"""

    def test_creation(self):
        from app.modules.surveillance import ConfigPersister
        p = ConfigPersister()
        self.assertIsNotNone(p)

    def test_set_get(self):
        from app.modules.surveillance import ConfigPersister
        p = ConfigPersister()
        p.set("test_key", "test_value")
        self.assertEqual(p.get("test_key"), "test_value")


class TestError429Handler(unittest.TestCase):
    """Tests para Error429Handler"""

    def test_creation(self):
        from app.modules.surveillance import Error429Handler
        h = Error429Handler()
        self.assertIsNotNone(h)

    def test_handle_429(self):
        from app.modules.surveillance import Error429Handler
        h = Error429Handler()
        result = h.handle_429("test.com")
        self.assertTrue(result)

    def test_is_limited(self):
        from app.modules.surveillance import Error429Handler
        h = Error429Handler()
        h.handle_429("test.com")
        self.assertTrue(h.is_limited("test.com"))


class TestURLValidator(unittest.TestCase):
    """Tests para URLValidator"""

    def test_creation(self):
        from app.modules.surveillance import URLValidator
        v = URLValidator()
        self.assertIsNotNone(v)

    def test_validate_valid(self):
        from app.modules.surveillance import URLValidator, URLStatus
        v = URLValidator()
        result = v.validate("https://www.youtube.com")
        self.assertEqual(result.status, URLStatus.VALID)

    def test_validate_invalid(self):
        from app.modules.surveillance import URLValidator, URLStatus
        v = URLValidator()
        result = v.validate("not_a_url")
        self.assertEqual(result.status, URLStatus.INVALID)


class TestStatusNotifier(unittest.TestCase):
    """Tests para StatusNotifier"""

    def test_creation(self):
        from app.modules.surveillance import StatusNotifier, NotificationLevel
        n = StatusNotifier()
        self.assertIsNotNone(n)

    def test_notify(self):
        from app.modules.surveillance import StatusNotifier, NotificationLevel
        n = StatusNotifier()
        n.notify(NotificationLevel.INFO, "Test", "Test message")
        self.assertGreater(len(n.get_history()), 0)


class TestHotConfigReloader(unittest.TestCase):
    """Tests para HotConfigReloader"""

    def test_creation(self):
        from app.modules.surveillance import HotConfigReloader
        h = HotConfigReloader()
        self.assertIsNotNone(h)

    def test_set_get(self):
        from app.modules.surveillance import HotConfigReloader
        h = HotConfigReloader()
        h.set("key", "value")
        self.assertEqual(h.get("key"), "value")


class TestServiceAvailabilityValidator(unittest.TestCase):
    """Tests para ServiceAvailabilityValidator"""

    def test_creation(self):
        from app.modules.surveillance import ServiceAvailabilityValidator
        v = ServiceAvailabilityValidator()
        self.assertIsNotNone(v)

    def test_add_service(self):
        from app.modules.surveillance import ServiceAvailabilityValidator
        v = ServiceAvailabilityValidator()
        v.add_service("test", "google.com", 443)
        stats = v.get_stats()
        self.assertEqual(stats["total_services"], 1)


class TestThreadStabilityMonitor(unittest.TestCase):
    """Tests para ThreadStabilityMonitor"""

    def test_creation(self):
        from app.modules.surveillance import ThreadStabilityMonitor
        m = ThreadStabilityMonitor()
        self.assertIsNotNone(m)

    def test_stats(self):
        from app.modules.surveillance import ThreadStabilityMonitor
        m = ThreadStabilityMonitor()
        stats = m.get_stats()
        self.assertIn("total_threads", stats)


class TestRotatingLogManager(unittest.TestCase):
    """Tests para RotatingLogManager"""

    def test_creation(self):
        from app.modules.surveillance import RotatingLogManager
        l = RotatingLogManager()
        self.assertIsNotNone(l)

    def test_stats(self):
        from app.modules.surveillance import RotatingLogManager
        l = RotatingLogManager()
        stats = l.get_stats()
        self.assertIn("current_log", stats)


class TestPermissionValidator(unittest.TestCase):
    """Tests para PermissionValidator"""

    def test_creation(self):
        from app.modules.surveillance import PermissionValidator
        p = PermissionValidator()
        self.assertIsNotNone(p)

    def test_can_read(self):
        from app.modules.surveillance import PermissionValidator
        p = PermissionValidator()
        self.assertTrue(p.can_read(__file__))

    def test_stats(self):
        from app.modules.surveillance import PermissionValidator
        p = PermissionValidator()
        stats = p.get_stats()
        self.assertIn("total_checks", stats)


if __name__ == '__main__':
    unittest.main(verbosity=2)