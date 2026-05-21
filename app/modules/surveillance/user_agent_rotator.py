"""
User Agent Rotator Module for KDP_MASTER Surveillance
Rotates user agent strings to avoid detection and blocking.
"""

import random
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional
import time


class UserAgentStrategy(Enum):
    """Strategy for rotating user agents."""
    ROUND_ROBIN = "round_robin"
    RANDOM = "random"
    WEIGHTED = "weighted"


@dataclass
class UserAgentInfo:
    """Information about a user agent string."""
    string: str
    weight: int = 1
    last_used: float = 0.0
    usage_count: int = 0


@dataclass
class UserAgentConfig:
    """Configuration for user agent rotation."""
    strategy: UserAgentStrategy = UserAgentStrategy.ROUND_ROBIN
    user_agents: List[str] = None
    min_rotation_interval: float = 0.0  # Minimum seconds between rotations

    def __post_init__(self):
        if self.user_agents is None:
            self.user_agents = [
                # Common browsers
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0",
                "Mozilla/5.0 (X11; Linux i686; rv:89.0) Gecko/20100101 Firefox/89.0",
                "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1",
                "Mozilla/5.0 (iPad; CPU OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1",
                "Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36",
                "Mozilla/5.0 (Linux; Android 10; SM-A205U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.72 Mobile Safari/537.36"
            ]


class UserAgentRotator:
    """Rotates user agent strings for HTTP requests."""

    def __init__(self, config: Optional[UserAgentConfig] = None):
        self.config = config or UserAgentConfig()
        self._user_agents: List[UserAgentInfo] = []
        self._current_index = 0
        self._last_rotation_time = 0.0
        self._initialize_user_agents()

    def _initialize_user_agents(self):
        """Initialize the user agent list with weights."""
        if isinstance(self.config.user_agents[0], str):
            # Convert strings to UserAgentInfo objects
            self._user_agents = [
                UserAgentInfo(string=ua, weight=1)
                for ua in self.config.user_agents
            ]
        else:
            # Assume already UserAgentInfo objects
            self._user_agents = self.config.user_agents

    def get_user_agent(self) -> str:
        """Get the next user agent based on the strategy."""
        # Check if we need to rotate based on time interval
        current_time = time.time()
        if (current_time - self._last_rotation_time) < self.config.min_rotation_interval:
            # Return current agent if not time to rotate
            if self._user_agents:
                return self._user_agents[self._current_index].string
            return self.config.user_agents[0] if self.config.user_agents else ""

        # Select next user agent based on strategy
        if self.config.strategy == UserAgentStrategy.ROUND_ROBIN:
            ua_info = self._user_agents[self._current_index]
            self._current_index = (self._current_index + 1) % len(self._user_agents)
        elif self.config.strategy == UserAgentStrategy.RANDOM:
            ua_info = random.choice(self._user_agents)
        elif self.config.strategy == UserAgentStrategy.WEIGHTED:
            # Weighted selection
            total_weight = sum(ua.weight for ua in self._user_agents)
            if total_weight == 0:
                ua_info = random.choice(self._user_agents)
            else:
                r = random.uniform(0, total_weight)
                upto = 0
                for ua_info in self._user_agents:
                    if upto + ua.weight >= r:
                        break
                    upto += ua.weight
        else:
            ua_info = self._user_agents[0] if self._user_agents else None

        if ua_info:
            ua_info.last_used = current_time
            ua_info.usage_count += 1
            self._last_rotation_time = current_time
            return ua_info.string
        
        return self.config.user_agents[0] if self.config.user_agents else ""

    def get_current_user_agent(self) -> str:
        """Get the current user agent without rotating."""
        if self._user_agents:
            return self._user_agents[self._current_index].string
        return self.config.user_agents[0] if self.config.user_agents else ""

    def update_user_agents(self, user_agents: List[str]):
        """Update the list of user agents."""
        self.config.user_agents = user_agents
        self._initialize_user_agents()
        self._current_index = 0

    def get_stats(self) -> dict:
        """Get rotation statistics."""
        total_usage = sum(ua.usage_count for ua in self._user_agents)
        return {
            "total_rotations": total_usage,
            "current_agent": self.get_current_user_agent(),
            "agent_usage": [
                {
                    "string": ua.string[:50] + "..." if len(ua.string) > 50 else ua.string,
                    "usage_count": ua.usage_count,
                    "last_used": ua.last_used,
                    "weight": ua.weight
                }
                for ua in self._user_agents
            ]
        }


def create_user_agent_rotator(config: Optional[UserAgentConfig] = None) -> UserAgentRotator:
    """Factory function to create a user agent rotator."""
    return UserAgentRotator(config)