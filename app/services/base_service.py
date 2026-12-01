"""
Abstract Base Service + Service Factory (FASE 6 - OCP).
Define interfaces para todos los servicios core y
proporciona un Factory Pattern para creaci\u00f3n centralizada.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Type


class AbstractService(ABC):
    """Base abstracta para todos los servicios de KDP_MASTER."""

    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        ...

    @abstractmethod
    def reset_stats(self):
        ...


class AbstractEngine(AbstractService):
    """Base abstracta para motores de orquestaci\u00f3n core."""

    @abstractmethod
    def process_text(self, text: str, source_format: str = "auto") -> Dict[str, Any]:
        ...

    @abstractmethod
    def process_file(self, filepath: str) -> Dict[str, Any]:
        ...


class ServiceFactory:
    """
    Factory para creaci\u00f3n centralizada de servicios.
    Mantiene un registro de clases de servicio y las instancia bajo demanda.
    """

    _registry: Dict[str, Type[AbstractService]] = {}

    @classmethod
    def register(cls, name: str, service_class: Type[AbstractService]):
        cls._registry[name] = service_class

    @classmethod
    def create(cls, name: str, **kwargs) -> Optional[AbstractService]:
        service_class = cls._registry.get(name)
        if service_class is None:
            return None
        return service_class(**kwargs)

    @classmethod
    def list_available(cls) -> list:
        return list(cls._registry.keys())

    @classmethod
    def clear(cls):
        cls._registry.clear()
