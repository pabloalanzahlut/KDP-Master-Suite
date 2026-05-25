"""
KDP_MASTER - Idempotency Guard Tab
===================================
Guardia de idempotencia para evitar procesamiento duplicado de videos.
"""

try:
    from app.core.design_system import design_tokens, get_font, get_color, get_spacing
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
