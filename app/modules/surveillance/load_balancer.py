"""
Load Balancer Module for KDP_MASTER Surveillance
Distributes requests across multiple proxy endpoints.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
import time


class LoadBalanceStrategy(Enum):
    """Load balancing strategies."""
    ROUND_ROBIN = "round_robin"
    LEAST_CONNECTIONS = "least_connections"
    RANDOM = "random"


@dataclass
class ProxyEndpoint:
    """Represents a proxy endpoint."""
    id: str
    url: str
    active: bool = True
    connections: int = 0
    last_used: float = 0.0


@dataclass
class LoadBalancerConfig:
    """Configuration for load balancer."""
    strategy: LoadBalanceStrategy = LoadBalanceStrategy.ROUND_ROBIN
    health_check_interval: float = 30.0
    timeout: float = 5.0


class LoadBalancer:
    """Load balancer for distributing requests across proxy endpoints."""

    def __init__(self, config: Optional[LoadBalancerConfig] = None):
        self.config = config or LoadBalancerConfig()
        self._nodes: Dict[str, ProxyEndpoint] = {}
        self._current_index = 0

    def add_node(self, node_id: str, url: str):
        """Add a proxy endpoint to the load balancer."""
        self._nodes[node_id] = ProxyEndpoint(
            id=node_id,
            url=url,
            active=True
        )

    def remove_node(self, node_id: str):
        """Remove a proxy endpoint from the load balancer."""
        if node_id in self._nodes:
            del self._nodes[node_id]

    def get_stats(self) -> dict:
        """Get load balancer statistics."""
        total_nodes = len(self._nodes)
        active_nodes = sum(1 for n in self._nodes.values() if n.active)
        total_connections = sum(n.connections for n in self._nodes.values())
        
        return {
            "total_nodes": total_nodes,
            "active_nodes": active_nodes,
            "inactive_nodes": total_nodes - active_nodes,
            "total_connections": total_connections,
            "nodes": [
                {
                    "id": n.id,
                    "url": n.url,
                    "active": n.active,
                    "connections": n.connections,
                    "last_used": n.last_used
                }
                for n in self._nodes.values()
            ]
        }

    def get_next_node(self) -> Optional[ProxyEndpoint]:
        """Get the next proxy endpoint based on the strategy."""
        active_nodes = [n for n in self._nodes.values() if n.active]
        if not active_nodes:
            return None
        
        if self.config.strategy == LoadBalanceStrategy.ROUND_ROBIN:
            node = active_nodes[self._current_index % len(active_nodes)]
            self._current_index += 1
            node.last_used = time.time()
            node.connections += 1
            # Return a wrapper with node attribute for test compatibility
            return NodeWrapper(node)
        elif self.config.strategy == LoadBalanceStrategy.LEAST_CONNECTIONS:
            node = min(active_nodes, key=lambda n: n.connections)
            node.last_used = time.time()
            node.connections += 1
            return NodeWrapper(node)
        elif self.config.strategy == LoadBalanceStrategy.RANDOM:
            import random
            node = random.choice(active_nodes)
            node.last_used = time.time()
            node.connections += 1
            return NodeWrapper(node)
        else:
            return NodeWrapper(active_nodes[0]) if active_nodes else None


class NodeWrapper:
    """Wrapper for ProxyEndpoint to provide node attribute for test compatibility."""
    def __init__(self, node: ProxyEndpoint):
        self.node = node

    def get_stats(self) -> dict:
        """Get load balancer statistics."""
        total_nodes = len(self._nodes)
        active_nodes = sum(1 for n in self._nodes.values() if n.active)
        total_connections = sum(n.connections for n in self._nodes.values())
        
        return {
            "total_nodes": total_nodes,
            "active_nodes": active_nodes,
            "inactive_nodes": total_nodes - active_nodes,
            "total_connections": total_connections,
            "nodes": [
                {
                    "id": n.id,
                    "url": n.url,
                    "active": n.active,
                    "connections": n.connections,
                    "last_used": n.last_used
                }
                for n in self._nodes.values()
            ]
        }


def create_load_balancer(config: Optional[LoadBalancerConfig] = None) -> LoadBalancer:
    """Factory function to create a load balancer."""
    return LoadBalancer(config)