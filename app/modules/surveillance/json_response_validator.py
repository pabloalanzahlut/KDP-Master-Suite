"""
KDP_MASTER - Surveillance Module: JSON Response Validator
==========================================================
Parsea y valida respuestas JSON de APIs.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import json
import logging
from typing import Optional, Dict, List, Any, Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class JSONValidationStatus(Enum):
    VALID = "valid"
    INVALID = "invalid"
    PARTIAL = "partial"
    MISSING_FIELDS = "missing_fields"
    TYPE_MISMATCH = "type_mismatch"


@dataclass
class ValidationError:
    path: str
    expected: str
    actual: str
    message: str


@dataclass
class JSONValidationResult:
    status: JSONValidationStatus
    is_valid: bool
    parsed_data: Optional[Dict]
    errors: List[ValidationError]
    missing_fields: List[str]
    timestamp: datetime


@dataclass
class JSONSchema:
    fields: Dict[str, type]
    required: List[str] = None
    validators: Dict[str, Callable] = None


class JSONResponseValidator:
    """
    Validador de respuestas JSON de APIs.
    """

    def __init__(self):
        self._schemas: Dict[str, JSONSchema] = {}

    def register_schema(self, name: str, schema: JSONSchema) -> None:
        """Registra un schema para validación."""
        self._schemas[name] = schema

    def validate(
        self,
        json_string: str,
        schema_name: Optional[str] = None,
        required_fields: Optional[List[str]] = None,
        expected_types: Optional[Dict[str, type]] = None
    ) -> JSONValidationResult:
        """Valida un JSON string."""
        errors = []
        missing_fields = []
        parsed_data = None

        try:
            parsed_data = json.loads(json_string)
        except json.JSONDecodeError as e:
            return JSONValidationResult(
                status=JSONValidationStatus.INVALID,
                is_valid=False,
                parsed_data=None,
                errors=[ValidationError("$", "valid JSON", str(type(e)), str(e))],
                missing_fields=[],
                timestamp=datetime.now()
            )

        if schema_name and schema_name in self._schemas:
            schema = self._schemas[schema_name]
            required_fields = schema.fields.keys()
            expected_types = schema.fields

        if required_fields:
            for field in required_fields:
                if field not in parsed_data:
                    missing_fields.append(field)

        if expected_types:
            for field, expected_type in expected_types.items():
                if field in parsed_data:
                    actual_value = parsed_data[field]
                    if actual_value is not None and not isinstance(actual_value, expected_type):
                        type_name = expected_type.__name__
                        actual_type = type(actual_value).__name__
                        errors.append(ValidationError(
                            path=field,
                            expected=type_name,
                            actual=actual_type,
                            message=f"Type mismatch for '{field}': expected {type_name}, got {actual_type}"
                        ))

        status = JSONValidationStatus.VALID
        if errors or missing_fields:
            if missing_fields:
                status = JSONValidationStatus.MISSING_FIELDS
            elif errors:
                status = JSONValidationStatus.TYPE_MISMATCH

        is_valid = len(errors) == 0 and len(missing_fields) == 0

        return JSONValidationResult(
            status=status,
            is_valid=is_valid,
            parsed_data=parsed_data,
            errors=errors,
            missing_fields=missing_fields,
            timestamp=datetime.now()
        )

    def validate_response(
        self,
        response: Any,
        expected_status: int = 200,
        required_fields: Optional[List[str]] = None
    ) -> JSONValidationResult:
        """Valida respuesta de requests."""
        if not hasattr(response, 'status_code'):
            return JSONValidationResult(
                status=JSONValidationStatus.INVALID,
                is_valid=False,
                parsed_data=None,
                errors=[ValidationError("response", "requests.Response", str(type(response)), "Not a response object")],
                missing_fields=[],
                timestamp=datetime.now()
            )

        if response.status_code != expected_status:
            return JSONValidationResult(
                status=JSONValidationStatus.INVALID,
                is_valid=False,
                parsed_data=None,
                errors=[ValidationError("$.status_code", str(expected_status), str(response.status_code), "Status code mismatch")],
                missing_fields=[],
                timestamp=datetime.now()
            )

        return self.validate(response.text, required_fields=required_fields)

    def extract_field(self, data: Dict, path: str, default: Any = None) -> Any:
        """Extrae campo usando path con notación dot."""
        keys = path.split('.')
        value = data
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return default
            if value is None:
                return default
        return value


def create_json_validator() -> JSONResponseValidator:
    return JSONResponseValidator()