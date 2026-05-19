"""
KDP_MASTER - Surveillance Module 20: User Agent Rotator
======================================================
Gestor de User-Agent: Rota identificadores de navegador para simular 
comportamiento humano y evitar detección como bot.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import threading
import random
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class UserAgentStrategy(Enum):
    RANDOM = "random"
    ROUND_ROBIN = "round_robin"
    WEIGHTED = "weighted"
    BASED_ON_SITE = "based_on_site"


@dataclass
class UserAgentInfo:
    string: str
    browser: str
    version: str
    os: str
    weight: float = 1.0  # For weighted selection
    last_used: Optional[datetime] = None
    usage_count: int = 0


@dataclass
class UserAgentConfig:
    rotation_strategy: UserAgentStrategy = UserAgentStrategy.RANDOM
    rotation_interval_seconds: int = 300  # 5 minutes
    custom_agents: List[str] = None
    update_from_web: bool = False
    mobile_ratio: float = 0.3  # Ratio of mobile agents


class UserAgentRotator:
    """
    Gestor de User-Agent
    Rota identificadores de navegador para simular comportamiento humano.
    """

    DEFAULT_CONFIG = UserAgentConfig()

    def __init__(self, config: Optional[UserAgentConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.RLock()
        self._user_agents: List[UserAgentInfo] = []
        self._current_index = 0
        self._last_rotation: Optional[datetime] = None
        self._stats = {
            'total_rotations': 0,
            'by_browser': {},
            'by_os': {}
        }
        
        # Initialize with common user agents
        self._initialize_default_agents()
        
        # Add custom agents if provided
        if self.config.custom_agents:
            self._add_custom_agents(self.config.custom_agents)

    def _initialize_default_agents(self) -> None:
        """Inicializa con agentes de usuario comunes."""
        default_agents = [
            # Chrome Windows
            UserAgentInfo(
                string="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                browser="Chrome",
                version="120.0.0.0",
                os="Windows 10",
                weight=1.0
            ),
            # Chrome Mac
            UserAgentInfo(
                string="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                browser="Chrome",
                version="120.0.0.0",
                os="macOS 10.15.7",
                weight=0.8
            ),
            # Firefox Windows
            UserAgentInfo(
                string="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
                browser="Firefox",
                version="120.0",
                os="Windows 10",
                weight=0.8
            ),
            # Safari Mac
            UserAgentInfo(
                string="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
                browser="Safari",
                version="17.0",
                os="macOS 10.15.7",
                weight=0.6
            ),
            # Edge Windows
            UserAgentInfo(
                string="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
                browser="Edge",
                version="120.0.0.0",
                os="Windows 10",
                weight=0.6
            ),
            # Mobile Chrome Android
            UserAgentInfo(
                string="Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
                browser="Chrome",
                version="120.0.0.0",
                os="Android 10",
                weight=0.4
            ),
            # Mobile Safari iOS
            UserAgentInfo(
                string="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/605.1.15",
                browser="Safari",
                version="17.0",
                os="iOS 17.0",
                weight=0.4
            )
        ]
        
        self._user_agents.extend(default_agents)

    def _add_custom_agents(self, agents: List[str]) -> None:
        """Agrega agentes personalizados."""
        for agent_string in agents:
            # Simple parsing - in reality would parse properly
            self._user_agents.append(UserAgentInfo(
                string=agent_string,
                browser="Custom",
                version="Unknown",
                os="Unknown",
                weight=1.0
            ))

    def get_user_agent(self) -> str:
        """
        Obtiene el próximo User-Agent según la estrategia configurada.

        Returns:
            String de User-Agent
        """
        with self._lock:
            if not self._user_agents:
                return "Mozilla/5.0 (compatible; KDP_Master/1.0)"
            
            selected_agent = None
            
            if self.config.rotation_strategy == UserAgentStrategy.RANDOM:
                # Weighted random selection
                weights = [ua.weight for ua in self._user_agents]
                selected_agent = random.choices(self._user_agents, weights=weights)[0]
                
            elif self.config.rotation_strategy == UserAgentStrategy.ROUND_ROBIN:
                selected_agent = self._user_agents[self._current_index]
                self._current_index = (self._current_index + 1) % len(self._user_agents)
                
            elif self.config.rotation_strategy == UserAgentStrategy.WEIGHTED:
                # Same as random for now
                weights = [ua.weight for ua in self._user_agents]
                selected_agent = random.choices(self._user_agents, weights=weights)[0]
                
            else:
                # Default to first agent
                selected_agent = self._user_agents[0]
            
            if selected_agent:
                selected_agent.last_used = datetime.now()
                selected_agent.usage_count += 1
                self._last_rotation = datetime.now()
                self._stats['total_rotations'] += 1
                
                # Update stats
                browser = selected_agent.browser
                os_name = selected_agent.os
                self._stats['by_browser'][browser] = self._stats['by_browser'].get(browser, 0) + 1
                self._stats['by_os'][os_name] = self._stats['by_os'].get(os_name, 0) + 1
                
                logger.debug(f"Selected User-Agent: {selected_agent.browser} on {selected_agent.os}")
                return selected_agent.string
            
            return self._user_agents[0].string

    def get_user_agent_for_site(self, site: str) -> str:
        """
        Obtiene User-Agent apropiado para un sitio específico.
        (Simplified implementation - would be more sophisticated in practice)

        Args:
            site: Dominio del sitio (ej: youtube.com)

        Returns:
            String de User-Agent apropiado
        """
        # For now, just return a random agent
        # In a real implementation, this would match site patterns to appropriate agents
        return self.get_user_agent()

    def add_user_agent(self, agent_string: str, browser: str = "Custom", 
                       version: str = "Unknown", os: str = "Unknown", 
                       weight: float = 1.0) -> None:
        """
        Agrega un nuevo User-Agent a la rotación.

        Args:
            agent_string: String completo del User-Agent
            browser: Nombre del navegador
            version: Versión del navegador
            os: Sistema operativo
            weight: Peso para selección (mayor = más probabilidad)
        """
        with self._lock:
            self._user_agents.append(UserAgentInfo(
                string=agent_string,
                browser=browser,
                version=version,
                os=os,
                weight=weight
            ))
            logger.info(f"Added User-Agent: {browser} ({os})")

    def remove_user_agent(self, agent_string: str) -> bool:
        """Remueve un User-Agent de la rotación."""
        with self._lock:
            for i, ua in enumerate(self._user_agents):
                if ua.string == agent_string:
                    del self._user_agents[i]
                    # Adjust current index if needed
                    if self._current_index >= len(self._user_agents):
                        self._current_index = 0
                    logger.info(f"Removed User-Agent: {agent_string}")
                    return True
        return False

    def get_stats(self) -> Dict:
        """Obtiene estadísticas del rotador."""
        with self._lock:
            return {
                **self._stats,
                'total_agents': len(self._user_agents),
                'current_index': self._current_index,
                'last_rotation': self._last_rotation.isoformat() if self._last_rotation else None
            }

    def reset(self) -> None:
        """Resetea el rotador a agentes por defecto."""
        with self._lock:
            self._user_agents.clear()
            self._initialize_default_agents()
            self._current_index = 0
            self._last_rotation = None
            self._stats = {
                'total_rotations': 0,
                'by_browser': {},
                'by_os': {}
            }
            logger.info("User agent rotator reset to defaults")


def create_user_agent_rotator(config: Optional[UserAgentConfig] = None) -> UserAgentRotator:
    """Factory function para crear UserAgentRotator."""
    return UserAgentRotator(config=config)