"""
Format Validator Module for KDP_MASTER Surveillance
Validates format of transcription files (SRT, VTT, etc.).
"""

import re
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Pattern
import logging


logger = logging.getLogger(__name__)


class FormatStatus(Enum):
    """Status of format validation."""
    VALID = "valid"
    INVALID_FORMAT = "invalid_format"
    EMPTY_FILE = "empty_file"
    UNSUPPORTED_FORMAT = "unsupported_format"
    ERROR = "error"


@dataclass
class FormatValidationResult:
    """Result of format validation."""
    status: FormatStatus
    format_type: str = ""  # 'srt', 'vtt', 'txt', etc.
    line_count: int = 0
    error_lines: List[int] = None
    error_message: str = ""
    suggestions: List[str] = None

    def __post_init__(self):
        if self.error_lines is None:
            self.error_lines = []
        if self.suggestions is None:
            self.suggestions = []


@dataclass
class FormatConfig:
    """Configuration for format validation."""
    allowed_formats: List[str] = None
    max_line_length: int = 1000
    require_timestamps: bool = True
    ignore_whitespace_lines: bool = True

    def __post_init__(self):
        if self.allowed_formats is None:
            self.allowed_formats = ['srt', 'vtt', 'txt']


class FormatValidator:
    """Validates transcription file formats."""

    def __init__(self, config: Optional[FormatConfig] = None):
        self.config = config or FormatConfig()
        self._format_patterns = self._compile_patterns()

    def _compile_patterns(self) -> dict:
        """Compile regex patterns for each format."""
        patterns = {}
        # SRT pattern: number, timestamp, text, blank line
        patterns['srt'] = re.compile(
            r'^\d+\s*$'  # sequence number
            r'|^\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*$'  # timestamp
            r'|^.+$'  # text lines (non-empty)
            r'|^\s*$'  # blank line
        , re.MULTILINE)
        
        # VTT pattern: optional header, then timestamp lines
        patterns['vtt'] = re.compile(
            r'^WEBVTT.*$'  # header
            r'|^\d{2}:\d{2}:\d{2}[.\.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[.\.]\d{3}\s*$'  # timestamp
            r'|^.+$'  # text
            r'|^\s*$'  # blank
        , re.MULTILINE)
        
        # TXT pattern: just lines of text
        patterns['txt'] = re.compile(r'.*', re.MULTILINE)
        
        return patterns

    def validate_format(self, content: str, filename: Optional[str] = None) -> FormatValidationResult:
        """Validate the format of transcription content."""
        if not content or not content.strip():
            return FormatValidationResult(
                status=FormatStatus.EMPTY_FILE,
                format_type="",
                line_count=0,
                error_message="File is empty",
                suggestions=["Provide a non-empty transcription file"]
            )
        
        # Detect format from filename or content
        format_type = self._detect_format(content, filename)
        
        if format_type not in self.config.allowed_formats:
            return FormatValidationResult(
                status=FormatStatus.UNSUPPORTED_FORMAT,
                format_type=format_type,
                line_count=len(content.splitlines()),
                error_message=f"Format '{format_type}' is not supported",
                suggestions=[f"Allowed formats: {', '.join(self.config.allowed_formats)}"]
            )
        
        # Validate content against format pattern
        try:
            return self._validate_content(content, format_type)
        except Exception as e:
            logger.error(f"Error validating format: {e}")
            return FormatValidationResult(
                status=FormatStatus.ERROR,
                format_type=format_type,
                line_count=len(content.splitlines()),
                error_message=f"Validation error: {str(e)}",
                suggestions=["Check file content and try again"]
            )

    def _detect_format(self, content: str, filename: Optional[str]) -> str:
        """Detect format from filename extension or content."""
        if filename:
            ext = filename.lower().split('.')[-1] if '.' in filename else ''
            if ext in ['srt', 'vtt', 'txt']:
                return ext
        
        # Detect from content
        lines = content.splitlines()
        if not lines:
            return 'txt'
            
        # Check for SRT pattern (starts with number)
        if lines[0].strip().isdigit() and len(lines) > 1:
            # Look for timestamp pattern in second or third line
            for line in lines[1:min(4, len(lines))]:
                if re.match(r'\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,\.]\d{3}', line):
                    return 'srt'
        
        # Check for VTT pattern
        if content.startswith('WEBVTT'):
            return 'vtt'
            
        # Default to txt
        return 'txt'

    def _validate_content(self, content: str, format_type: str) -> FormatValidationResult:
        """Validate content against format-specific rules."""
        lines = content.splitlines()
        line_count = len(lines)
        error_lines = []
        suggestions = []
        
        pattern = self._format_patterns.get(format_type)
        if not pattern:
            return FormatValidationResult(
                status=FormatStatus.UNSUPPORTED_FORMAT,
                format_type=format_type,
                line_count=line_count,
                error_message=f"No validation pattern for format {format_type}",
                suggestions=[]
            )
        
        # For SRT and VTT, do more specific validation
        if format_type in ['srt', 'vtt']:
            i = 0
            while i < line_count:
                line = lines[i].rstrip('\n\r')
                
                # Skip empty lines if configured
                if self.config.ignore_whitespace_lines and not line.strip():
                    i += 1
                    continue
                
                # Expect sequence number (SRT only) or timestamp
                if format_type == 'srt':
                    # Expect a number line
                    if not line.strip().isdigit():
                        error_lines.append(i + 1)
                        suggestions.append(f"Line {i+1}: Expected sequence number")
                    else:
                        # Move to timestamp line
                        i += 1
                        if i >= line_count:
                            error_lines.append(i)
                            suggestions.append("Missing timestamp after sequence number")
                            break
                        timestamp_line = lines[i].rstrip('\n\r')
                        if not re.match(r'\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,\.]\d{3}', timestamp_line):
                            error_lines.append(i + 1)
                            suggestions.append(f"Line {i+1}: Invalid timestamp format")
                        else:
                            # Skip to text lines
                            i += 1
                            # Collect text lines until empty line or end
                            while i < line_count and lines[i].rstrip('\n\r').strip():
                                i += 1
                            # Expect empty line after text (optional at end)
                            if i < line_count and lines[i].rstrip('\n\r').strip():
                                error_lines.append(i + 1)
                                suggestions.append(f"Line {i+1}: Expected empty line after text block")
                            i += 1  # Move past empty line or continue
                else:  # VTT
                    # Similar but without sequence numbers
                    if re.match(r'\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,\.]\d{3}', line):
                        # Timestamp line, skip to text
                        i += 1
                        while i < line_count and lines[i].rstrip('\n\r').strip():
                            i += 1
                        # Expect empty line after text
                        if i < line_count and lines[i].rstrip('\n\r').strip():
                            error_lines.append(i + 1)
                            suggestions.append(f"Line {i+1}: Expected empty line after text block")
                        i += 1
                    elif line.strip() and not line.startswith('WEBVTT'):
                        # Unexpected text line
                        error_lines.append(i + 1)
                        suggestions.append(f"Line {i+1}: Unexpected text outside of cue")
                        i += 1
                    else:
                        i += 1
        else:
            # For TXT, just check line length if configured
            for i, line in enumerate(lines):
                if len(line) > self.config.max_line_length:
                    error_lines.append(i + 1)
                    suggestions.append(f"Line {i+1}: Exceeds maximum line length of {self.config.max_line_length}")
        
        # Determine status
        if error_lines:
            status = FormatStatus.INVALID_FORMAT
            error_message = f"Found {len(error_lines)} formatting error(s)"
        else:
            status = FormatStatus.VALID
            error_message = ""
        
        return FormatValidationResult(
            status=status,
            format_type=format_type,
            line_count=line_count,
            error_lines=error_lines,
            error_message=error_message,
            suggestions=suggestions
        )

    def is_valid(self, content: str, filename: Optional[str] = None) -> bool:
        """Check if content is valid format."""
        result = self.validate_format(content, filename)
        return result.status == FormatStatus.VALID


def create_format_validator(config: Optional[FormatConfig] = None) -> FormatValidator:
    """Factory function to create a format validator."""
    return FormatValidator(config)