"""
Tests para Módulos FASE 5 - IMPORTANTES
========================================

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestConfigRollback(unittest.TestCase):
    """Tests para ConfigRollback"""

    def test_creation(self):
        from app.modules.surveillance import ConfigRollback
        with tempfile.TemporaryDirectory() as tmpdir:
            r = ConfigRollback(tmpdir)
            self.assertIsNotNone(r)

    def test_save_snapshot(self):
        from app.modules.surveillance import ConfigRollback
        with tempfile.TemporaryDirectory() as tmpdir:
            r = ConfigRollback(tmpdir)
            version = r.save_snapshot({"key": "value"}, "test")
            self.assertIsNotNone(version)

    def test_get_versions(self):
        from app.modules.surveillance import ConfigRollback
        with tempfile.TemporaryDirectory() as tmpdir:
            r = ConfigRollback(tmpdir)
            r.save_snapshot({"a": 1})
            r.save_snapshot({"b": 2})
            versions = r.get_versions()
            self.assertEqual(len(versions), 2)


class TestNetworkPerformanceGraph(unittest.TestCase):
    """Tests para NetworkPerformanceGraph"""

    def test_creation(self):
        from app.modules.surveillance import NetworkPerformanceGraph
        g = NetworkPerformanceGraph()
        self.assertIsNotNone(g)

    def test_add_sample(self):
        from app.modules.surveillance import NetworkPerformanceGraph
        g = NetworkPerformanceGraph()
        sample = g.add_sample(1000, 500, 50)
        self.assertIsNotNone(sample)

    def test_get_stats(self):
        from app.modules.surveillance import NetworkPerformanceGraph
        g = NetworkPerformanceGraph()
        g.add_sample(1000, 500, 50)
        stats = g.get_stats()
        self.assertTrue(hasattr(stats, 'avg_download'))
        self.assertGreaterEqual(stats.avg_download, 0)


class TestJSONResponseValidator(unittest.TestCase):
    """Tests para JSONResponseValidator"""

    def test_creation(self):
        from app.modules.surveillance import JSONResponseValidator
        v = JSONResponseValidator()
        self.assertIsNotNone(v)

    def test_valid_json(self):
        from app.modules.surveillance import JSONResponseValidator, JSONValidationStatus
        v = JSONResponseValidator()
        result = v.validate('{"key": "value"}')
        self.assertEqual(result.status, JSONValidationStatus.VALID)

    def test_invalid_json(self):
        from app.modules.surveillance import JSONResponseValidator, JSONValidationStatus
        v = JSONResponseValidator()
        result = v.validate('not json')
        self.assertEqual(result.status, JSONValidationStatus.INVALID)

    def test_required_fields(self):
        from app.modules.surveillance import JSONResponseValidator, JSONValidationStatus
        v = JSONResponseValidator()
        result = v.validate('{"a": 1}', required_fields=['a', 'b'])
        self.assertEqual(result.status, JSONValidationStatus.MISSING_FIELDS)
        self.assertIn('b', result.missing_fields)


class TestConfigBackup(unittest.TestCase):
    """Tests para ConfigBackup"""

    def test_creation(self):
        from app.modules.surveillance import ConfigBackup
        with tempfile.TemporaryDirectory() as tmpdir:
            b = ConfigBackup(tmpdir)
            self.assertIsNotNone(b)

    def test_backup_dict(self):
        from app.modules.surveillance import ConfigBackup
        with tempfile.TemporaryDirectory() as tmpdir:
            b = ConfigBackup(tmpdir)
            path = b.backup_dict({"test": "data"}, "test")
            self.assertIsNotNone(path)
            self.assertTrue(os.path.exists(path))


class TestCPUUsageMonitor(unittest.TestCase):
    """Tests para CPUUsageMonitor"""

    def test_creation(self):
        from app.modules.surveillance import CPUUsageMonitor
        m = CPUUsageMonitor()
        self.assertIsNotNone(m)

    def test_record_sample(self):
        from app.modules.surveillance import CPUUsageMonitor
        m = CPUUsageMonitor()
        sample = m.record_sample()
        self.assertIsNotNone(sample.cpu_percent)

    def test_get_stats(self):
        from app.modules.surveillance import CPUUsageMonitor
        m = CPUUsageMonitor()
        m.record_sample()
        stats = m.get_stats()
        self.assertIn("current", stats)


class TestIOManager(unittest.TestCase):
    """Tests para IOManager"""

    def test_creation(self):
        from app.modules.surveillance import IOManager
        m = IOManager()
        self.assertIsNotNone(m)

    def test_read_nonexistent(self):
        from app.modules.surveillance import IOManager
        m = IOManager()
        result = m.read_file("/nonexistent/file.txt")
        self.assertIsNone(result)

    def test_write_and_read(self):
        from app.modules.surveillance import IOManager
        with tempfile.TemporaryDirectory() as tmpdir:
            m = IOManager()
            filepath = os.path.join(tmpdir, "test.txt")
            success = m.write_file(filepath, "test content")
            self.assertTrue(success)
            content = m.read_file(filepath)
            self.assertEqual(content, "test content")

    def test_get_stats(self):
        from app.modules.surveillance import IOManager, IOErrorType
        m = IOManager()
        m.read_file("/nonexistent.txt")
        stats = m.get_error_stats()
        self.assertIn("total_operations", stats)


if __name__ == '__main__':
    unittest.main(verbosity=2)