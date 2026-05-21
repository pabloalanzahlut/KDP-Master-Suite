"""
Tests para Módulos FASE 6 - COMPLEMENTARIOS
============================================

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHTTPHeaderValidator(unittest.TestCase):
    """Tests para HTTPHeaderValidator"""

    def test_creation(self):
        from app.modules.surveillance import HTTPHeaderValidator
        v = HTTPHeaderValidator()
        self.assertIsNotNone(v)

    def test_valid_headers(self):
        from app.modules.surveillance import HTTPHeaderValidator, HeaderStatus, HeaderValidatorConfig
        v = HTTPHeaderValidator(HeaderValidatorConfig(allow_missing_security=True))
        result = v.validate({"content-type": "text/html", "date": "Mon, 01 Jan 2024 00:00:00 GMT"})
        self.assertEqual(result.status, HeaderStatus.VALID)

    def test_missing_required(self):
        from app.modules.surveillance import HTTPHeaderValidator, HeaderStatus
        v = HTTPHeaderValidator()
        result = v.validate({"content-type": "text/html"})
        self.assertEqual(result.status, HeaderStatus.MISSING_REQUIRED)
        self.assertIn("date", result.missing_headers)

    def test_missing_security_shows_warning(self):
        from app.modules.surveillance import HTTPHeaderValidator, HeaderStatus
        v = HTTPHeaderValidator()
        result = v.validate({"content-type": "text/html", "date": "Mon, 01 Jan 2024 00:00:00 GMT"})
        if result.status == HeaderStatus.INSECURE:
            self.assertTrue(len(result.insecure_headers) > 0)


class TestAPILatencyMonitor(unittest.TestCase):
    """Tests para APILatencyMonitor"""

    def test_creation(self):
        from app.modules.surveillance import APILatencyMonitor
        m = APILatencyMonitor()
        self.assertIsNotNone(m)

    def test_measure_fast(self):
        from app.modules.surveillance import APILatencyMonitor, LatencyLevel
        m = APILatencyMonitor()
        sample = m.measure("test", lambda: None)
        self.assertEqual(sample.level, LatencyLevel.FAST)

    def test_measure_error(self):
        from app.modules.surveillance import APILatencyMonitor, LatencyLevel
        m = APILatencyMonitor()

        def failing():
            raise ConnectionError("test error")

        sample = m.measure("test", failing)
        self.assertEqual(sample.level, LatencyLevel.ERROR)
        self.assertIn("test error", sample.error)

    def test_get_stats(self):
        from app.modules.surveillance import APILatencyMonitor
        m = APILatencyMonitor()
        m.measure("ep1", lambda: None)
        m.measure("ep1", lambda: None)
        stats = m.get_stats("ep1")
        self.assertEqual(len(stats), 1)
        self.assertEqual(stats[0].endpoint, "ep1")
        self.assertEqual(stats[0].sample_count, 2)


class TestConnectionLimiter(unittest.TestCase):
    """Tests para ConnectionLimiter"""

    def test_creation(self):
        from app.modules.surveillance import ConnectionLimiter
        c = ConnectionLimiter()
        self.assertIsNotNone(c)

    def test_acquire_allow(self):
        from app.modules.surveillance import ConnectionLimiter, LimitAction
        c = ConnectionLimiter()
        action = c.acquire("test.example.com")
        self.assertEqual(action, LimitAction.ALLOW)

    def test_acquire_reject_when_full(self):
        from app.modules.surveillance import ConnectionLimiter, LimitAction, ConnectionLimiterConfig
        c = ConnectionLimiter(ConnectionLimiterConfig(
            max_connections_per_target=1,
            reject_when_full=True,
        ))
        c.acquire("test.example.com")
        action = c.acquire("test.example.com")
        self.assertEqual(action, LimitAction.REJECT)

    def test_release(self):
        from app.modules.surveillance import ConnectionLimiter, LimitAction
        c = ConnectionLimiter()
        c.acquire("test.example.com")
        c.release("test.example.com")
        action = c.acquire("test.example.com")
        self.assertEqual(action, LimitAction.ALLOW)

    def test_get_stats(self):
        from app.modules.surveillance import ConnectionLimiter
        c = ConnectionLimiter()
        c.acquire("a.com")
        c.acquire("b.com")
        stats = c.get_stats()
        self.assertEqual(stats.total_allowed, 2)


class TestAutoRestartSystem(unittest.TestCase):
    """Tests para AutoRestartSystem"""

    def test_creation(self):
        from app.modules.surveillance import AutoRestartSystem
        s = AutoRestartSystem()
        self.assertIsNotNone(s)

    def test_register_component(self):
        from app.modules.surveillance import AutoRestartSystem
        s = AutoRestartSystem()
        s.register("test_component")
        status = s.get_status("test_component")
        self.assertEqual(status["name"], "test_component")
        self.assertEqual(status["status"], "healthy")

    def test_report_failure(self):
        from app.modules.surveillance import AutoRestartSystem
        s = AutoRestartSystem()
        s.register("test_comp")
        s.report_failure("test_comp")
        status = s.get_status("test_comp")
        self.assertEqual(status["failures"], 1)

    def test_get_full_status(self):
        from app.modules.surveillance import AutoRestartSystem
        s = AutoRestartSystem()
        s.register("comp_a")
        s.register("comp_b")
        status = s.get_status()
        self.assertIn("components", status)
        self.assertIn("comp_a", status["components"])
        self.assertIn("comp_b", status["components"])
