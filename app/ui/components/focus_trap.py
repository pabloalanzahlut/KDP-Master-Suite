"""
Focus Trap Utility for modal windows.
Traps keyboard focus within a Toplevel until closed.
"""
import tkinter as tk


class FocusTrap:
    """
    Gesti\u00f3n de foco para ventanas modales.

    Atrapa la navegaci\u00f3n Tab/Shift+Tab dentro del di\u00e1logo,
    establece grab_set y restaura el foco al cerrar.
    """

    def __init__(self, dialog: tk.Toplevel, close_on_escape: bool = True):
        self.dialog = dialog
        self.close_on_escape = close_on_escape
        self._previous_focus = None

    def activate(self):
        self._previous_focus = self.dialog.focus_get()
        self.dialog.grab_set()
        self.dialog.focus_set()
        if self.close_on_escape:
            self.dialog.bind("<Escape>", lambda e: self.deactivate())
        self._trap_tab()

    def deactivate(self):
        if self.dialog.grab_current() == self.dialog:
            self.dialog.grab_release()
        try:
            if self._previous_focus and self._previous_focus.winfo_exists():
                self._previous_focus.focus_set()
        except tk.TclError:
            pass
        self.dialog.destroy()

    def _trap_tab(self):
        focusable_widgets = self._get_focusable_widgets(self.dialog)
        if not focusable_widgets:
            return

        def on_tab(event):
            widgets = self._get_focusable_widgets(self.dialog)
            if not widgets:
                return "break"
            try:
                idx = widgets.index(event.widget)
            except ValueError:
                idx = -1
            if event.state & 0x1:
                idx = idx - 1 if idx > 0 else len(widgets) - 1
            else:
                idx = idx + 1 if idx < len(widgets) - 1 else 0
            widgets[idx].focus_set()
            return "break"

        self.dialog.bind("<Tab>", on_tab, add="+")
        self.dialog.bind("<Shift-Tab>", on_tab, add="+")

    @staticmethod
    def _get_focusable_widgets(parent):
        widgets = []
        for child in parent.winfo_children():
            if isinstance(child, (tk.Toplevel, tk.Tk)):
                continue
            if isinstance(child, (tk.Entry, tk.Button, tk.Listbox, tk.Text, tk.Spinbox)):
                widgets.append(child)
            elif isinstance(child, tk.Canvas):
                widgets.append(child)
            elif hasattr(child, 'winfo_class'):
                cls = child.winfo_class()
                if cls in ('TEntry', 'TButton', 'TSpinbox', 'TCombobox', 'Treeview', 'TListbox'):
                    widgets.append(child)
            if child.winfo_children():
                widgets.extend(FocusTrap._get_focusable_widgets(child))
        return widgets
