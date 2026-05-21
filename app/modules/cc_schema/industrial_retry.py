"""
Industrial Retry Protocol Module for KDP_MASTER CC Schema
Provides robust retry mechanisms with configurable strategies for network operations.
"""

import logging
import time
import random
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Callable


logger = logging.getLogger(__name__)


class RetryStrategy(Enum):
    """Retry strategy types."""
    FIXED = "fixed"
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    EXPONENTIAL_BACKOFF = "exponential_backoff"
    AGGRESSIVE = "aggressive"
    CONSERVATIVE = "conservative"


class ErrorType(Enum):
    """Types of errors that can trigger retries."""
    NETWORK_ERROR = "network_error"
    TIMEOUT = "timeout"
    RATE_LIMIT = "rate_limit"
    SERVER_ERROR = "server_error"
    CLIENT_ERROR = "client_error"
    CONNECTION_REFUSED = "connection_refused"
    DNS_ERROR = "dns_error"
    SSL_ERROR = "ssl_error"


@dataclass
class RetryAttempt:
    """A single retry attempt."""
    attempt_number: int
    timestamp: float
    error_type: Optional[ErrorType] = None
    error_message: Optional[str] = None
    delay_ms: float = 0.0
    success: bool = False


@dataclass
class RetryResult:
    """Result of a retry operation."""
    success: bool
    total_attempts: int
    max_attempts: int
    total_duration_ms: float
    attempts: List[RetryAttempt]
    final_error: Optional[str] = None


@dataclass
class RetryContext:
    """Context for a retry operation."""
    operation_name: str
    max_attempts: int = 3
    base_delay_ms: float = 1000.0
    max_delay_ms: float = 30000.0
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF
    retryable_errors: List[ErrorType] = None
    jitter: bool = True

    def __post_init__(self):
        if self.retryable_errors is None:
            self.retryable_errors = [
                ErrorType.NETWORK_ERROR,
                ErrorType.TIMEOUT,
                ErrorType.RATE_LIMIT,
                ErrorType.SERVER_ERROR
            ]


@dataclass
class RetryConfig:
    """Configuration for retry protocol."""
    default_max_attempts: int = 3
    default_base_delay_ms: float = 1000.0
    default_max_delay_ms: float = 30000.0
    default_strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF
    enable_jitter: bool = True
    log_retries: bool = True


class IndustrialRetryProtocol:
    """Industrial-grade retry protocol with configurable strategies."""

    def __init__(self, config: Optional[RetryConfig] = None):
        self.config = config or RetryConfig()
        self._history: List[RetryResult] = []

    def execute(self, operation: Callable, context: Optional[RetryContext] = None) -> RetryResult:
        """Execute an operation with retry logic."""
        if context is None:
            context = RetryContext(
                operation_name=operation.__name__,
                max_attempts=self.config.default_max_attempts,
                base_delay_ms=self.config.default_base_delay_ms,
                max_delay_ms=self.config.default_max_delay_ms,
                strategy=self.config.default_strategy
            )

        start_time = time.time()
        attempts = []

        for attempt_num in range(1, context.max_attempts + 1):
            attempt = RetryAttempt(
                attempt_number=attempt_num,
                timestamp=time.time()
            )

            try:
                result = operation()
                attempt.success = True
                attempts.append(attempt)
                
                retry_result = RetryResult(
                    success=True,
                    total_attempts=attempt_num,
                    max_attempts=context.max_attempts,
                    total_duration_ms=(time.time() - start_time) * 1000,
                    attempts=attempts
                )
                self._history.append(retry_result)
                return retry_result

            except Exception as e:
                error_type = self._classify_error(e)
                attempt.error_type = error_type
                attempt.error_message = str(e)
                attempts.append(attempt)

                if error_type not in context.retryable_errors:
                    break

                if attempt_num < context.max_attempts:
                    delay = self._calculate_delay(attempt_num, context)
                    attempt.delay_ms = delay
                    time.sleep(delay / 1000.0)

        retry_result = RetryResult(
            success=False,
            total_attempts=len(attempts),
            max_attempts=context.max_attempts,
            total_duration_ms=(time.time() - start_time) * 1000,
            attempts=attempts,
            final_error=attempts[-1].error_message if attempts else "Unknown error"
        )
        self._history.append(retry_result)
        return retry_result

    def _calculate_delay(self, attempt: int, context: RetryContext) -> float:
        """Calculate delay for next retry based on strategy."""
        if context.strategy == RetryStrategy.FIXED:
            delay = context.base_delay_ms
        elif context.strategy == RetryStrategy.LINEAR:
            delay = context.base_delay_ms * attempt
        elif context.strategy == RetryStrategy.EXPONENTIAL:
            delay = context.base_delay_ms * (2 ** (attempt - 1))
        elif context.strategy == RetryStrategy.EXPONENTIAL_BACKOFF:
            delay = context.base_delay_ms * (2 ** (attempt - 1))
        elif context.strategy == RetryStrategy.AGGRESSIVE:
            delay = context.base_delay_ms * 0.5 * (2 ** (attempt - 1))
        elif context.strategy == RetryStrategy.CONSERVATIVE:
            delay = context.base_delay_ms * 2 * (2 ** (attempt - 1))
        else:
            delay = context.base_delay_ms

        # Apply jitter
        if context.jitter:
            delay = delay * (0.5 + random.random() * 0.5)

        return min(delay, context.max_delay_ms)

    def _classify_error(self, error: Exception) -> ErrorType:
        """Classify an exception into an error type."""
        error_msg = str(error).lower()
        if 'timeout' in error_msg:
            return ErrorType.TIMEOUT
        elif 'rate limit' in error_msg or '429' in error_msg:
            return ErrorType.RATE_LIMIT
        elif 'connection' in error_msg:
            return ErrorType.CONNECTION_REFUSED
        elif 'dns' in error_msg:
            return ErrorType.DNS_ERROR
        elif 'ssl' in error_msg:
            return ErrorType.SSL_ERROR
        else:
            return ErrorType.NETWORK_ERROR

    def get_history(self, limit: int = 20) -> List[RetryResult]:
        """Get retry history."""
        return self._history[-limit:]


def create_retry_protocol(config: Optional[RetryConfig] = None) -> IndustrialRetryProtocol:
    """Factory function to create a retry protocol."""
    return IndustrialRetryProtocol(config)


def create_aggressive_retry() -> IndustrialRetryProtocol:
    """Create an aggressive retry protocol (shorter delays, more attempts)."""
    config = RetryConfig(
        default_max_attempts=5,
        default_base_delay_ms=500.0,
        default_max_delay_ms=10000.0,
        default_strategy=RetryStrategy.AGGRESSIVE
    )
    return IndustrialRetryProtocol(config)


def create_conservative_retry() -> IndustrialRetryProtocol:
    """Create a conservative retry protocol (longer delays, fewer attempts)."""
    config = RetryConfig(
        default_max_attempts=2,
        default_base_delay_ms=5000.0,
        default_max_delay_ms=60000.0,
        default_strategy=RetryStrategy.CONSERVATIVE
    )
    return IndustrialRetryProtocol(config)
