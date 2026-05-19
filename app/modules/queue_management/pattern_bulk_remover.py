"""
PatternBulkRemover - Módulo 25
==============================
Eliminación masiva de elementos por patrón/criterios.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class MatchType(Enum):
    REGEX = "regex"
    EXACT = "exact"
    CONTAINS = "contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"


@dataclass
class RemovalPattern:
    field: str
    match_type: MatchType
    value: str
    case_sensitive: bool = False


class PatternBulkRemover:
    """
    Gestor de eliminación masiva por patrones.
    Permite eliminar múltiples elementos según criterios.
    """

    def __init__(self):
        self._last_removal_count = 0

    def build_pattern(
        self,
        field: str,
        match_type: MatchType,
        value: str,
        case_sensitive: bool = False
    ) -> RemovalPattern:
        """Construye un patrón de eliminación."""
        return RemovalPattern(
            field=field,
            match_type=match_type,
            value=value,
            case_sensitive=case_sensitive
        )

    def match_item(self, item: Dict[str, Any], pattern: RemovalPattern) -> bool:
        """
        Verifica si un item coincide con el patrón.

        Args:
            item: Diccionario del item
            pattern: Patrón de eliminación

        Returns:
            True si coincide
        """
        field_value = item.get(pattern.field, "")

        if not isinstance(field_value, str):
            field_value = str(field_value)

        if not pattern.case_sensitive:
            field_value = field_value.lower()
            pattern_value = pattern.value.lower() if isinstance(pattern.value, str) else str(pattern.value).lower()
        else:
            pattern_value = pattern.value

        if pattern.match_type == MatchType.EXACT:
            return field_value == pattern_value

        elif pattern.match_type == MatchType.CONTAINS:
            return pattern_value in field_value

        elif pattern.match_type == MatchType.STARTS_WITH:
            return field_value.startswith(pattern_value)

        elif pattern.match_type == MatchType.ENDS_WITH:
            return field_value.endswith(pattern_value)

        elif pattern.match_type == MatchType.REGEX:
            flags = 0 if pattern.case_sensitive else re.IGNORECASE
            return bool(re.search(pattern.value, field_value, flags))

        return False

    def filter_items(
        self,
        items: List[Dict[str, Any]],
        patterns: List[RemovalPattern]
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Filtra items que coinciden con los patrones.

        Args:
            items: Lista de items a filtrar
            patterns: Lista de patrones

        Returns:
            (items_a_eliminar, items_a_conservar)
        """
        to_remove = []
        to_keep = []

        for item in items:
            matches = any(self.match_item(item, p) for p in patterns)
            if matches:
                to_remove.append(item)
            else:
                to_keep.append(item)

        self._last_removal_count = len(to_remove)
        logger.info(f"Pattern matching: {len(to_remove)} to remove, {len(to_keep)} to keep")

        return to_remove, to_keep

    def remove_by_url_pattern(
        self,
        items: List[Dict[str, Any]],
        pattern: str,
        regex: bool = False
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Elimina items cuyo URL coincide con el patrón.

        Args:
            items: Lista de items
            pattern: Patrón a buscar
            regex: Si True, usa regex

        Returns:
            (eliminados, conservados)
        """
        match_type = MatchType.REGEX if regex else MatchType.CONTAINS
        pattern_obj = self.build_pattern("url", match_type, pattern)
        return self.filter_items(items, [pattern_obj])

    def remove_by_status(
        self,
        items: List[Dict[str, Any]],
        status: str
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Elimina items por estado.

        Args:
            items: Lista de items
            status: Estado a eliminar

        Returns:
            (eliminados, conservados)
        """
        pattern_obj = self.build_pattern("status", MatchType.EXACT, status)
        return self.filter_items(items, [pattern_obj])

    def remove_by_channel(
        self,
        items: List[Dict[str, Any]],
        channel_pattern: str,
        case_sensitive: bool = False
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Elimina items de un canal específico.

        Args:
            items: Lista de items
            channel_pattern: Patrón del nombre del canal
            case_sensitive: Si es sensible a mayúsculas

        Returns:
            (eliminados, conservados)
        """
        pattern_obj = self.build_pattern(
            "channel", MatchType.CONTAINS, channel_pattern, case_sensitive
        )
        return self.filter_items(items, [pattern_obj])

    def remove_failed_by_error(
        self,
        items: List[Dict[str, Any]],
        error_pattern: str
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Elimina items que fallaron por un error específico.

        Args:
            items: Lista de items
            error_pattern: Patrón del error

        Returns:
            (eliminados, conservados)
        """
        status_pattern = self.build_pattern("status", MatchType.EXACT, "failed")
        error_pattern_obj = self.build_pattern("error", MatchType.CONTAINS, error_pattern)
        return self.filter_items(items, [status_pattern, error_pattern_obj])

    def get_last_removal_count(self) -> int:
        """Retorna número de items eliminados en última operación."""
        return self._last_removal_count


_singleton: Optional[PatternBulkRemover] = None


def get_pattern_bulk_remover() -> PatternBulkRemover:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = PatternBulkRemover()
    return _singleton