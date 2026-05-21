"""
Tests para Módulos FASE 3 - CRÍTICOS
=====================================

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestLoadBalancer(unittest.TestCase):
    """Tests para LoadBalancer"""

    def test_creation(self):
        from app.modules.surveillance import LoadBalancer, LoadBalancerConfig
        lb = LoadBalancer()
        self.assertIsNotNone(lb)

    def test_add_node(self):
        from app.modules.surveillance import LoadBalancer
        lb = LoadBalancer()
        lb.add_node("node1", "http://proxy1.com:8080")
        stats = lb.get_stats()
        self.assertEqual(stats["total_nodes"], 1)

    def test_rotate_round_robin(self):
        from app.modules.surveillance import LoadBalancer, LoadBalanceStrategy, LoadBalancerConfig
        config = LoadBalancerConfig(strategy=LoadBalanceStrategy.ROUND_ROBIN)
        lb = LoadBalancer(config)
        lb.add_node("n1", "http://n1.com")
        lb.add_node("n2", "http://n2.com")
        r1 = lb.get_next_node()
        r2 = lb.get_next_node()
        self.assertNotEqual(r1.node.id, r2.node.id)


class TestDiskSpaceMonitor(unittest.TestCase):
    """Tests para DiskSpaceMonitor"""

    def test_creation(self):
        from app.modules.surveillance import DiskSpaceMonitor
        m = DiskSpaceMonitor()
        self.assertIsNotNone(m)

    def test_disk_info(self):
        from app.modules.surveillance import DiskSpaceMonitor, DiskHealthStatus
        m = DiskSpaceMonitor()
        info = m.get_disk_info(".")
        self.assertIsInstance(info.percent_used, float)
        self.assertIsInstance(info.status, DiskHealthStatus)

    def test_can_write(self):
        from app.modules.surveillance import DiskSpaceMonitor
        m = DiskSpaceMonitor()
        self.assertTrue(m.can_write(1000))


class TestDataIntegrityChecker(unittest.TestCase):
    """Tests para DataIntegrityChecker"""

    def test_creation(self):
        from app.modules.surveillance import DataIntegrityChecker
        c = DataIntegrityChecker()
        self.assertIsNotNone(c)

    def test_checksum(self):
        from app.modules.surveillance import DataIntegrityChecker
        c = DataIntegrityChecker()
        checksum = c.calculate_checksum(b"test content")
        self.assertEqual(len(checksum), 64)

    def test_check_file_not_found(self):
        from app.modules.surveillance import DataIntegrityChecker, IntegrityStatus
        c = DataIntegrityChecker()
        result = c.check_file("/nonexistent/file.txt")
        self.assertEqual(result.status, IntegrityStatus.CORRUPTED)


class TestDNSCacheCleaner(unittest.TestCase):
    """Tests para DNSCacheCleaner"""

    def test_creation(self):
        from app.modules.surveillance import DNSCacheCleaner
        c = DNSCacheCleaner()
        self.assertIsNotNone(c)

    def test_stats(self):
        from app.modules.surveillance import DNSCacheCleaner
        c = DNSCacheCleaner()
        stats = c.get_stats()
        self.assertIn("total_lookups", stats)


class TestMemoryManager(unittest.TestCase):
    """Tests para MemoryManager"""

    def test_creation(self):
        from app.modules.surveillance import MemoryManager
        m = MemoryManager()
        self.assertIsNotNone(m)

    def test_get_memory_info(self):
        from app.modules.surveillance import MemoryManager
        m = MemoryManager()
        info = m.get_memory_info()
        self.assertIn("rss_mb", info)

    def test_cleanup(self):
        from app.modules.surveillance import MemoryManager
        m = MemoryManager()
        freed = m.cleanup()
        self.assertGreaterEqual(freed, 0)


class TestPersistentConnectionManager(unittest.TestCase):
    """Tests para PersistentConnectionManager"""

    def test_creation(self):
        from app.modules.surveillance import PersistentConnectionManager
        m = PersistentConnectionManager()
        self.assertIsNotNone(m)

    def test_get_stats(self):
        from app.modules.surveillance import PersistentConnectionManager
        m = PersistentConnectionManager()
        stats = m.get_stats()
        self.assertIn("active_sessions", stats)


class TestMetadataHeaderValidator(unittest.TestCase):
    """Tests para MetadataHeaderValidator"""

    def test_creation(self):
        from app.modules.surveillance import MetadataHeaderValidator
        v = MetadataHeaderValidator()
        self.assertIsNotNone(v)

    def test_validate_response(self):
        from app.modules.surveillance import MetadataHeaderValidator
        v = MetadataHeaderValidator()
        result = v.validate_response("http://test.com", 200, {"content-type": "text/html", "content-length": "100"})
        self.assertTrue(result.overall_valid)


class TestAlarmSystem(unittest.TestCase):
    """Tests para AlarmSystem"""

    def test_creation(self):
        from app.modules.surveillance import AlarmSystem
        a = AlarmSystem()
        self.assertIsNotNone(a)

    def test_record_failure(self):
        from app.modules.surveillance import AlarmSystem, AlarmSystemConfig
        a = AlarmSystem(AlarmSystemConfig(consecutive_failure_threshold=2))
        a.record_failure("test_source")
        a.record_failure("test_source")
        alarm = a.record_failure("test_source")
        self.assertIsNotNone(alarm)

    def test_record_success(self):
        from app.modules.surveillance import AlarmSystem
        a = AlarmSystem()
        a.record_success("test_source")
        self.assertEqual(a._failure_counters.get("test_source", 0), 0)


class TestExceptionHandler(unittest.TestCase):
    """Tests para ExceptionHandler"""

    def test_creation(self):
        from app.modules.surveillance import ExceptionHandler
        h = ExceptionHandler()
        self.assertIsNotNone(h)

    def test_classify_timeout(self):
        from app.modules.surveillance import ExceptionHandler, ExceptionType
        h = ExceptionHandler()
        result = h.classify_exception(TimeoutError("timeout"))
        self.assertEqual(result, ExceptionType.TIMEOUT)

    def test_should_retry(self):
        from app.modules.surveillance import ExceptionHandler, ExceptionType
        h = ExceptionHandler()
        self.assertTrue(h.should_retry(ExceptionType.NETWORK))

    def test_calculate_delay(self):
        from app.modules.surveillance import ExceptionHandler
        h = ExceptionHandler()
        delay = h.calculate_delay(3)
        self.assertGreater(delay, 0)


class TestTCPOptimizer(unittest.TestCase):
    """Tests para TCPOptimizer"""

    def test_creation(self):
        from app.modules.surveillance import TCPOptimizer
        o = TCPOptimizer()
        self.assertIsNotNone(o)

    def test_get_current_parameters(self):
        from app.modules.surveillance import TCPOptimizer
        o = TCPOptimizer()
        params = o.get_current_parameters()
        self.assertIsInstance(params, dict)


if __name__ == '__main__':
    unittest.main(verbosity=2)