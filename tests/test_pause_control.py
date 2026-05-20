"""
Tests for Pause Control Modules
================================
Tests for atomic connection closer and related pause functionality.
"""

import unittest
import time
from unittest.mock import Mock, patch

from app.modules.pause_control.atomic_connection_closer import (
    AtomicConnectionCloser,
    ConnectionState,
    ConnectionMetrics,
    get_atomic_connection_closer,
    reset_atomic_connection_closer
)


class TestAtomicConnectionCloser(unittest.TestCase):
    """Test suite for AtomicConnectionCloser."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.closer = AtomicConnectionCloser()

    def tearDown(self):
        """Tear down test fixtures after each test method."""
        reset_atomic_connection_closer()

    def test_initialization(self):
        """Test proper initialization of AtomicConnectionCloser."""
        self.assertIsInstance(self.closer, AtomicConnectionCloser)
        self.assertEqual(len(self.closer._connections), 0)
        self.assertEqual(len(self.closer._close_callbacks), 0)
        self.assertIsInstance(self.closer._lock, type(__import__('threading').RLock()))

    def test_register_connection(self):
        """Test registering a new connection."""
        conn_id = "test_conn_1"
        url = "https://example.com/video1"

        self.closer.register_connection(conn_id, url)

        self.assertIn(conn_id, self.closer._connections)
        conn = self.closer._connections[conn_id]
        self.assertEqual(conn.connection_id, conn_id)
        self.assertEqual(conn.url, url)
        self.assertEqual(conn.state, ConnectionState.IDLE)
        self.assertGreaterEqual(conn.start_time, 0)
        self.assertGreaterEqual(conn.last_activity, 0)

    def test_register_duplicate_connection(self):
        """Test registering a connection with existing ID overwrites."""
        conn_id = "test_conn_dup"
        url1 = "https://example.com/video1"
        url2 = "https://example.com/video2"

        self.closer.register_connection(conn_id, url1)
        self.closer.register_connection(conn_id, url2)

        self.assertEqual(len(self.closer._connections), 1)
        conn = self.closer._connections[conn_id]
        self.assertEqual(conn.url, url2)  # Should be updated to second URL

    def test_update_connection_state(self):
        """Test updating connection state."""
        conn_id = "test_conn_update"
        url = "https://example.com/video"

        self.closer.register_connection(conn_id, url)
        self.closer.update_connection_state(
            conn_id, 
            ConnectionState.ACTIVE, 
            bytes_received=1024, 
            bytes_sent=512
        )

        conn = self.closer._connections[conn_id]
        self.assertEqual(conn.state, ConnectionState.ACTIVE)
        self.assertEqual(conn.bytes_received, 1024)
        self.assertEqual(conn.bytes_sent, 512)
        self.assertGreaterEqual(conn.last_activity, conn.start_time)

    def test_update_connection_with_error(self):
        """Test updating connection state with error."""
        conn_id = "test_conn_error"
        url = "https://example.com/video"
        error_msg = "Network timeout"

        self.closer.register_connection(conn_id, url)
        self.closer.update_connection_state(
            conn_id, 
            ConnectionState.ACTIVE,
            error_message=error_msg
        )

        conn = self.closer._connections[conn_id]
        self.assertEqual(conn.state, ConnectionState.ERROR)
        self.assertEqual(conn.error_message, error_msg)

    def test_unregister_connection(self):
        """Test unregistering a connection."""
        conn_id = "test_conn_unreg"
        url = "https://example.com/video"

        self.closer.register_connection(conn_id, url)
        self.assertIn(conn_id, self.closer._connections)

        self.closer.unregister_connection(conn_id)
        self.assertNotIn(conn_id, self.closer._connections)

    def test_unregister_nonexistent_connection(self):
        """Test unregistering a non-existent connection logs warning."""
        conn_id = "nonexistent_conn"
        # Should not raise exception
        self.closer.unregister_connection(conn_id)
        # Just verify it doesn't crash

    def test_close_all_connections_empty(self):
        """Test closing connections when none are registered."""
        result = self.closer.close_all_connections()
        self.assertEqual(result, {})

    def test_close_all_connections_single(self):
        """Test closing a single connection."""
        conn_id = "test_single_close"
        url = "https://example.com/video"

        self.closer.register_connection(conn_id, url)
        self.closer.update_connection_state(conn_id, ConnectionState.ACTIVE)

        result = self.closer.close_all_connections(timeout=1.0)

        self.assertIn(conn_id, result)
        self.assertTrue(result[conn_id])  # Should succeed
        conn = self.closer._connections[conn_id]
        self.assertEqual(conn.state, ConnectionState.CLOSED)

    def test_close_all_connections_multiple(self):
        """Test closing multiple connections."""
        connections = [
            ("conn1", "https://example.com/video1"),
            ("conn2", "https://example.com/video2"),
            ("conn3", "https://example.com/video3")
        ]

        for conn_id, url in connections:
            self.closer.register_connection(conn_id, url)
            self.closer.update_connection_state(conn_id, ConnectionState.ACTIVE)

        result = self.closer.close_all_connections(timeout=2.0)

        self.assertEqual(len(result), 3)
        for conn_id, _ in connections:
            self.assertIn(conn_id, result)
            self.assertTrue(result[conn_id])  # All should succeed

        # Verify all connections are marked as closed
        for conn_id, _ in connections:
            conn = self.closer._connections[conn_id]
            self.assertEqual(conn.state, ConnectionState.CLOSED)

    def test_close_all_connections_with_callbacks(self):
        """Test closing connections with registered callbacks."""
        conn_id = "test_callback_conn"
        url = "https://example.com/video"

        callback_mock = Mock()
        self.closer.register_close_callback(callback_mock)
        self.closer.register_connection(conn_id, url)

        result = self.closer.close_all_connections(timeout=1.0)

        self.assertIn(conn_id, result)
        self.assertTrue(result[conn_id])
        callback_mock.assert_called_once_with(conn_id)

    def test_close_all_connections_callback_exception(self):
        """Test that callback exceptions don't break the closing process."""
        conn_id = "test_callback_error"
        url = "https://example.com/video"

        def faulty_callback(conn_id):
            raise ValueError("Callback error")

        self.closer.register_close_callback(faulty_callback)
        self.closer.register_connection(conn_id, url)

        result = self.closer.close_all_connections(timeout=1.0)

        # Should still mark connection as closed despite callback error
        self.assertIn(conn_id, result)
        self.assertFalse(result[conn_id])  # Should fail due to callback exception
        conn = self.closer._connections[conn_id]
        self.assertEqual(conn.state, ConnectionState.CLOSED)  # Connection still closed

    def test_get_active_connections(self):
        """Test getting active connections."""
        # Register connections in different states
        self.closer.register_connection("idle_conn", "https://example.com/idle")
        self.closer.register_connection("active_conn", "https://example.com/active")
        self.closer.register_connection("closed_conn", "https://example.com/closed")
        self.closer.register_connection("error_conn", "https://example.com/error")

        self.closer.update_connection_state("active_conn", ConnectionState.ACTIVE)
        self.closer.update_connection_state("closed_conn", ConnectionState.CLOSED)
        self.closer.update_connection_state("error_conn", ConnectionState.ERROR)
        # idle_conn remains IDLE

        active = self.closer.get_active_connections()

        self.assertIn("idle_conn", active)
        self.assertIn("active_conn", active)
        self.assertNotIn("closed_conn", active)
        self.assertNotIn("error_conn", active)

        self.assertEqual(active["idle_conn"].state, ConnectionState.IDLE)
        self.assertEqual(active["active_conn"].state, ConnectionState.ACTIVE)

    def test_get_connection_stats(self):
        """Test getting connection statistics."""
        connections = [
            ("conn1", ConnectionState.IDLE),
            ("conn2", ConnectionState.ACTIVE),
            ("conn3", ConnectionState.ACTIVE),
            ("conn4", ConnectionState.CLOSING),
            ("conn5", ConnectionState.CLOSED),
            ("conn6", ConnectionState.ERROR)
        ]

        for conn_id, state in connections:
            self.closer.register_connection(conn_id, f"https://example.com/{conn_id}")
            if state != ConnectionState.IDLE:  # IDLE is default
                self.closer.update_connection_state(conn_id, state)

        stats = self.closer.get_connection_stats()

        self.assertEqual(stats[ConnectionState.IDLE.value], 1)
        self.assertEqual(stats[ConnectionState.ACTIVE.value], 2)
        self.assertEqual(stats[ConnectionState.CLOSING.value], 1)
        self.assertEqual(stats[ConnectionState.CLOSED.value], 1)
        self.assertEqual(stats[ConnectionState.ERROR.value], 1)

    def test_register_close_callback(self):
        """Test registering close callbacks."""
        initial_count = len(self.closer._close_callbacks)
        callback = Mock()

        self.closer.register_close_callback(callback)

        self.assertEqual(len(self.closer._close_callbacks), initial_count + 1)
        self.assertIn(callback, self.closer._close_callbacks)

    def test_force_close_connection(self):
        """Test forcing close of a specific connection."""
        conn_id = "test_force_close"
        url = "https://example.com/video"

        self.closer.register_connection(conn_id, url)
        self.closer.update_connection_state(conn_id, ConnectionState.ACTIVE)

        result = self.closer.force_close_connection(conn_id)

        self.assertTrue(result)
        conn = self.closer._connections[conn_id]
        self.assertEqual(conn.state, ConnectionState.CLOSING)

    def test_force_close_nonexistent_connection(self):
        """Test forcing close of non-existent connection."""
        conn_id = "nonexistent_conn"
        result = self.closer.force_close_connection(conn_id)
        self.assertFalse(result)  # Should return False

    def test_global_instance_singleton(self):
        """Test that get_atomic_connection_closer returns singleton."""
        closer1 = get_atomic_connection_closer()
        closer2 = get_atomic_connection_closer()

        self.assertIs(closer1, closer2)
        self.assertIsInstance(closer1, AtomicConnectionCloser)

    def test_global_instance_reset(self):
        """Test resetting the global instance."""
        closer1 = get_atomic_connection_closer()
        closer1.register_connection("test", "https://example.com")

        reset_atomic_connection_closer()
        closer2 = get_atomic_connection_closer()

        self.assertIsNot(closer1, closer2)
        self.assertEqual(len(closer2._connections), 0)  # New instance should be empty

    def test_thread_safety(self):
        """Test basic thread safety of connection operations."""
        import threading
        import concurrent.futures

        def register_connections(thread_id, count):
            for i in range(count):
                conn_id = f"thread{thread_id}_conn{i}"
                url = f"https://example.com/video{thread_id}_{i}"
                self.closer.register_connection(conn_id, url)

        # Register connections from multiple threads
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [
                executor.submit(register_connections, thread_id, 10)
                for thread_id in range(5)
            ]
            concurrent.futures.wait(futures)

        # Should have 5 * 10 = 50 connections
        self.assertEqual(len(self.closer._connections), 50)

    def test_connection_metrics_dataclass(self):
        """Test ConnectionMetrics dataclass."""
        metrics = ConnectionMetrics(
            connection_id="test",
            url="https://example.com",
            state=ConnectionState.ACTIVE,
            bytes_received=100,
            bytes_sent=50,
            start_time=1000.0,
            last_activity=1050.0,
            error_message="Test error"
        )

        self.assertEqual(metrics.connection_id, "test")
        self.assertEqual(metrics.url, "https://example.com")
        self.assertEqual(metrics.state, ConnectionState.ACTIVE)
        self.assertEqual(metrics.bytes_received, 100)
        self.assertEqual(metrics.bytes_sent, 50)
        self.assertEqual(metrics.start_time, 1000.0)
        self.assertEqual(metrics.last_activity, 1050.0)
        self.assertEqual(metrics.error_message, "Test error")

    def test_connection_state_enum(self):
        """Test ConnectionState enum values."""
        self.assertEqual(ConnectionState.IDLE.value, "idle")
        self.assertEqual(ConnectionState.CONNECTING.value, "connecting")
        self.assertEqual(ConnectionState.ACTIVE.value, "active")
        self.assertEqual(ConnectionState.CLOSING.value, "closing")
        self.assertEqual(ConnectionState.CLOSED.value, "closed")
        self.assertEqual(ConnectionState.ERROR.value, "error")


if __name__ == '__main__':
    unittest.main()