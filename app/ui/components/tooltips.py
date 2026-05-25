import tkinter as tk

# Importar sistema de diseño UI/UX Phase 4
try:
    from app.core.design_system import design_tokens
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False

class ToolTip:
    """Clase para mostrar ayuda contextual (Tooltips)"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind("<Enter>", self.show_tip)
        widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        tw = tk.Toplevel(self.widget)
        self.tip_window = tw
        tw.wm_overrideredirect(True)
        # Posicionar el tooltip cerca del cursor
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20
        tw.wm_geometry(f"+{x}+{y}")
        # Use Design Tokens for styling if available
        if DESIGN_SYSTEM_AVAILABLE:
            bg_color = design_tokens.get_color("light")
            fg_color = design_tokens.get_color("dark")
            font_family = design_tokens.FONT_FAMILY
            font_size = design_tokens.get_font("s")[1]  # Get the size from the font tuple
            pad_x = design_tokens.get_spacing("xs")
            pad_y = design_tokens.get_spacing("xs")
            border_width = design_tokens.get_spacing("xs") // 2  # Half of xs for subtle border
        else:
            # Fallback to original colors
            bg_color = "#ffffe0"
            fg_color = "#000000"
            font_family = "Segoe UI"
            font_size = 9
            pad_x = 5
            pad_y = 3
            border_width = 1
        
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                        background=bg_color, fg=fg_color,
                        relief=tk.SOLID, borderwidth=border_width,
                        font=(font_family, font_size, "normal"), 
                        padx=pad_x, pady=pad_y)
        label.pack()

    def hide_tip(self, event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None
