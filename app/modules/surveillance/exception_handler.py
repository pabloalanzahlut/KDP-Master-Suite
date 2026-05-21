"""
Exception Handler Module for KDP_MASTER Surveillance
Handles and categorizes different types of exceptions that occur during surveillance.
"""

import socket
import ssl
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable, Dict, Any
import time
import logging


logger = logging.getLogger(__name__)


class ExceptionType(Enum):
    """Types of exceptions that can occur."""
    SOCKET_TIMEOUT = "socket_timeout"
    SOCKET_ERROR = "socket_error"
    CONNECTION_REFUSED = "connection_refused"
    DNS_RESOLUTION_ERROR = "dns_resolution_error"
    SSL_ERROR = "ssl_error"
    HTTP_ERROR = "http_error"
    TIMEOUT_ERROR = "timeout_error"
    TIMEOUT = "timeout"
    NETWORK = "network"
    UNKNOWN_ERROR = "unknown_error"


@dataclass
class ExceptionRecord:
    """Record of an exception that occurred."""
    exception_type: ExceptionType
    message: str
    timestamp: float = 0.0
    host: str = ""
    port: int = 0
    retry_suggested: bool = False
    delay_seconds: float = 0.0

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


@dataclass
class ExceptionHandlerConfig:
    """Configuration for exception handling."""
    max_retries: int = 3
    base_delay: float = 1.0  # Base delay for exponential backoff
    max_delay: float = 60.0  # Maximum delay between retries
    exponential_base: float = 2.0  # Base for exponential backoff
    jitter: bool = True  # Add random jitter to delay
    socket_timeout: float = 30.0
    connection_timeout: float = 10.0


class ExceptionHandler:
    """Handles exceptions and determines appropriate responses."""

    def __init__(self, config: Optional[ExceptionHandlerConfig] = None):
        self.config = config or ExceptionHandlerConfig()
        self._exception_counts: Dict[ExceptionType, int] = {}
        self._last_exception_time: Dict[ExceptionType, float] = {}

    def classify_exception(self, exc: Exception) -> ExceptionType:
        """Classify an exception into one of the known types."""
        return self._classify_exception(exc)

    def handle_exception(self, exc: Exception, host: str = "", port: int = 0) -> ExceptionRecord:
        """Handle an exception and return an ExceptionRecord."""
        exc_type = self._classify_exception(exc)
        
        # Update counters
        self._exception_counts[exc_type] = self._exception_counts.get(exc_type, 0) + 1
        self._last_exception_time[exc_type] = time.time()
        
        # Determine if retry is suggested and calculate delay
        retry_suggested, delay_seconds = self._should_retry(exc_type)
        
        record = ExceptionRecord(
            exception_type=exc_type,
            message=str(exc),
            host=host,
            port=port,
            retry_suggested=retry_suggested,
            delay_seconds=delay_seconds
        )
        
        logger.debug(f"Handled exception: {exc_type.value} - {exc}")
        return record

    def _classify_exception(self, exc: Exception) -> ExceptionType:
        """Classify an exception into one of the known types."""
        exc_str = str(exc).lower()
        exc_type = type(exc).__name__.lower()
        
        # Timeout errors - check for generic TimeoutError first
        if isinstance(exc, TimeoutError) or exc_type == 'timeouterror':
            return ExceptionType.TIMEOUT
        
        # Socket timeout errors
        if isinstance(exc, socket.timeout) or 'timeout' in exc_str or 'timed out' in exc_str:
            return ExceptionType.SOCKET_TIMEOUT
        
        # Connection refused
        if isinstance(exc, ConnectionRefusedError) or 'connection refused' in exc_str:
            return ExceptionType.CONNECTION_REFUSED
        
        # DNS resolution errors
        if isinstance(exc, socket.gaierror) or 'nodename nor servname provided' in exc_str or \
           'hostname nor servname provided' in exc_str or 'temporary failure in name resolution' in exc_str:
            return ExceptionType.DNS_RESOLUTION_ERROR
        
        # SSL errors
        if isinstance(exc, ssl.SSLError) or 'ssl' in exc_str or 'tls' in exc_str:
            return ExceptionType.SSL_ERROR
        
        # Other socket errors
        if isinstance(exc, socket.error) or 'socket' in exc_type or 'connection' in exc_str and 'refused' not in exc_str:
            return ExceptionType.SOCKET_ERROR
        
        # HTTP errors (would typically come from requests library, but we catch general cases)
        if 'http' in exc_str or '4xx' in exc_str or '5xx' in exc_str:
            return ExceptionType.HTTP_ERROR
        
        # Generic timeout
        if 'timeout' in exc_str:
            return ExceptionType.TIMEOUT_ERROR
        
        # Default to unknown
        return ExceptionType.UNKNOWN_ERROR

    def _should_retry(self, exc_type: ExceptionType) -> tuple[bool, float]:
        """Determine if a retry should be attempted and calculate delay."""
        # Don't retry certain types of errors
        no_retry_types = {
            ExceptionType.CONNECTION_REFUSED,  # Usually indicates service not available
            ExceptionType.DNS_RESOLUTION_ERROR,  # Usually indicates configuration issue
        }
        
        if exc_type in no_retry_types:
            return False, 0.0
        
        # Check if we've exceeded max retries for this exception type
        count = self._exception_counts.get(exc_type, 0)
        if count >= self.config.max_retries:
            return False, 0.0
        
        # Calculate delay with exponential backoff
        delay = min(
            self.config.base_delay * (self.config.exponential_base ** (count - 1)),
            self.config.max_delay
        )
        
        # Add jitter if enabled
        if self.config.jitter:
            import random
            delay *= (0.5 + random.random() * 0.5)  # Jitter between 0.5x and 1.0x
        
        return True, delay

    def get_exception_count(self, exc_type: ExceptionType) -> int:
        """Get the count of exceptions of a specific type."""
        return self._exception_counts.get(exc_type, 0)

    def get_last_exception_time(self, exc_type: ExceptionType) -> float:
        """Get the timestamp of the last exception of a specific type."""
        return self._last_exception_time.get(exc_type, 0.0)

    def reset_counts(self):
        """Reset all exception counters."""
        self._exception_counts.clear()
        self._last_exception_time.clear()

    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay for a given attempt number."""
        delay = min(
            self.config.base_delay * (self.config.exponential_base ** attempt),
            self.config.max_delay
        )
        if self.config.jitter:
            import random
            delay *= (0.5 + random.random() * 0.5)
        return delay

    def should_retry(self, exc_type_or_exc: ExceptionType | Exception, attempt: int = 0) -> bool:
        """Check if we should retry based on exception type and attempt count."""
        return attempt < self.config.max_retries


def create_exception_handler(config: Optional[ExceptionHandlerConfig] = None) -> ExceptionHandler:
    """Factory function to create an exception handler."""
    return ExceptionHandler(config)