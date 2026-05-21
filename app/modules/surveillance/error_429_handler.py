"""
Error 429 Handler Module for KDP_MASTER Surveillance
Handles rate limiting errors (HTTP 429) and implements appropriate backoff strategies.
"""

import time
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Callable, Any
import threading
import logging


logger = logging.getLogger(__name__)


class RateLimitState(Enum):
    """State of rate limiting."""
    NORMAL = "normal"
    WARNING = "warning"  # Approaching limit
    LIMITED = "limited"  # Currently rate limited
    BACKOFF = "backoff"  # In backoff period


@dataclass
class RateLimitInfo:
    """Information about rate limiting."""
    state: RateLimitState
    requests_made: int = 0
    requests_remaining: int = 0
    reset_time: float = 0.0  # When rate limit resets
    retry_after: float = 0.0  # How long to wait before retrying
    limit: int = 0  # Total requests allowed
    window: float = 0.0  # Time window for rate limit


@dataclass
class Error429HandlerConfig:
    """Configuration for 429 error handling."""
    max_retries: int = 5
    base_delay: float = 1.0
    max_delay: float = 300.0
    exponential_base: float = 2.0
    jitter: bool = True
    respect_retry_after: bool = True
    warning_threshold: float = 0.8  # 80% of limit triggers warning


class Error429Handler:
    """Handles HTTP 429 Too Many Requests errors."""

    def __init__(self, config: Optional[Error429HandlerConfig] = None):
        self.config = config or Error429HandlerConfig()
        self._state = RateLimitState.NORMAL
        self._retry_count = 0
        self._last_request_time = 0.0
        self._requests_in_window = 0
        self._lock = threading.RLock()
        self._rate_limit_info: Optional[RateLimitInfo] = None

    def is_limited(self, host: str = "") -> bool:
        """Check if we are currently rate limited."""
        return self._state in [RateLimitState.LIMITED, RateLimitState.BACKOFF]

    def handle_429(self, response_headers: Optional[Dict[str, str]] = None) -> RateLimitInfo:
        """Handle a 429 Too Many Requests response."""
        with self._lock:
            self._state = RateLimitState.LIMITED
            self._retry_count += 1
            
            # Parse rate limit headers if available
            retry_after = 0.0
            reset_time = 0.0
            limit = 0
            remaining = 0
            
            if response_headers:
                # Retry-After header (seconds)
                if 'Retry-After' in response_headers:
                    try:
                        retry_after = float(response_headers['Retry-After'])
                    except (ValueError, TypeError):
                        pass
                
                # X-RateLimit headers
                if 'X-RateLimit-Limit' in response_headers:
                    try:
                        limit = int(response_headers['X-RateLimit-Limit'])
                    except (ValueError, TypeError):
                        pass
                        
                if 'X-RateLimit-Remaining' in response_headers:
                    try:
                        remaining = int(response_headers['X-RateLimit-Remaining'])
                    except (ValueError, TypeError):
                        pass
                        
                if 'X-RateLimit-Reset' in response_headers:
                    try:
                        reset_time = float(response_headers['X-RateLimit-Reset'])
                    except (ValueError, TypeError):
                        pass
            
            # Calculate delay
            if self.config.respect_retry_after and retry_after > 0:
                delay = retry_after
            else:
                # Exponential backoff
                delay = min(
                    self.config.base_delay * (self.config.exponential_base ** self._retry_count),
                    self.config.max_delay
                )
                
                # Add jitter if enabled
                if self.config.jitter:
                    import random
                    delay *= (0.5 + random.random() * 0.5)
            
            # Update rate limit info
            self._rate_limit_info = RateLimitInfo(
                state=self._state,
                requests_made=self._requests_in_window,
                requests_remaining=remaining,
                reset_time=reset_time,
                retry_after=delay,
                limit=limit,
                window=0.0
            )
            
            logger.warning(f"Rate limited. Retry after {delay:.1f}s (attempt {self._retry_count})")
            return self._rate_limit_info

    def record_request(self):
        """Record a successful request."""
        with self._lock:
            self._last_request_time = time.time()
            self._requests_in_window += 1
            
            # Check if we're approaching the limit
            if self._rate_limit_info and self._rate_limit_info.limit > 0:
                usage_ratio = self._requests_in_window / self._rate_limit_info.limit
                if usage_ratio >= self.config.warning_threshold:
                    self._state = RateLimitState.WARNING
                    logger.debug(f"Approaching rate limit: {self._requests_in_window}/{self._rate_limit_info.limit}")

    def should_retry(self) -> bool:
        """Check if we should retry the request."""
        return self._retry_count < self.config.max_retries

    def get_delay(self) -> float:
        """Get the delay before next retry."""
        if self._rate_limit_info:
            return self._rate_limit_info.retry_after
        return 0.0

    def reset(self):
        """Reset rate limiting state."""
        with self._lock:
            self._state = RateLimitState.NORMAL
            self._retry_count = 0
            self._requests_in_window = 0
            self._rate_limit_info = None

    def get_state(self) -> RateLimitState:
        """Get current rate limit state."""
        return self._state

    def get_info(self) -> Optional[RateLimitInfo]:
        """Get current rate limit information."""
        return self._rate_limit_info


def create_429_handler(config: Optional[Error429HandlerConfig] = None) -> Error429Handler:
    """Factory function to create a 429 error handler."""
    return Error429Handler(config)