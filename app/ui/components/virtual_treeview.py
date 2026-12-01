"""
Virtual Treeview - Lazy rendering for large datasets.
Only renders visible rows, dynamically inserting/removing items on scroll.
"""
import tkinter as tk
from tkinter import ttk


class VirtualTreeview:
    """
    Envuelve un ttk.Treeview con scroll virtual.

    Almacena todos los datos en un buffer interno y solo inserta
    en el widget los elementos visibles seg\u00fan la posici\u00f3n del scroll.

    Uso:
        vt = VirtualTreeview(treeview_widget, row_height=35)
        vt.set_data(all_data)  # Lista de tuplas (iid, values)
        vt.render()  # renderiza la ventana visible inicial
    """

    def __init__(self, treeview: ttk.Treeview, row_height: int = 35, page_buffer: int = 5):
        self.treeview = treeview
        self.row_height = row_height
        self.page_buffer = page_buffer
        self._data = []
        self._visible_start = 0
        self._visible_end = 0
        self._selection_cache = set()
        self._scrollbar = None
        self._bound = False

    def set_data(self, data: list):
        self._data = data
        self._visible_start = 0
        self._visible_end = 0
        self._selection_cache = set()
        self._update_scroll_region()
        if not self._bound:
            self._bind_events()
            self._bound = True

    def render(self):
        self._selection_cache = set(self.treeview.selection())
        self.treeview.delete(*self.treeview.get_children())
        if not self._data:
            return
        height = self._get_visible_height()
        total_visible = max(10, height // self.row_height)
        self._visible_start = 0
        self._visible_end = min(total_visible, len(self._data))
        self._insert_items(self._visible_start, self._visible_end)
        self._restore_selection()

    def _get_visible_height(self):
        try:
            return self.treeview.winfo_height()
        except tk.TclError:
            return 400

    def _update_scroll_region(self):
        total_rows = max(1, len(self._data))
        self.treeview.configure(height=min(30, total_rows))

    def _bind_events(self):
        self.treeview.bind("<MouseWheel>", self._on_scroll, add="+")
        self.treeview.bind("<Button-4>", self._on_scroll, add="+")
        self.treeview.bind("<Button-5>", self._on_scroll, add="+")
        self.treeview.bind("<<TreeviewSelect>>", self._on_select, add="+")

    def _on_scroll(self, event):
        if not self._data:
            return
        if event.num == 4 or event.delta > 0:
            delta = -max(1, len(self._data) // 50)
        else:
            delta = max(1, len(self._data) // 50)
        new_start = max(0, min(self._visible_start + delta, len(self._data) - 1))
        if new_start == self._visible_start:
            return
        visible_count = self._visible_end - self._visible_start
        new_end = min(new_start + visible_count, len(self._data))
        self._selection_cache = set(self.treeview.selection())
        self.treeview.delete(*self.treeview.get_children())
        self._visible_start = new_start
        self._visible_end = new_end
        self._insert_items(new_start, new_end)
        self._restore_selection()

    def _insert_items(self, start, end):
        for i in range(start, end):
            if i < len(self._data):
                iid, values = self._data[i]
                tag = "even" if i % 2 == 0 else "odd"
                self.treeview.insert("", tk.END, iid=iid, values=values, tags=(tag,))

    def _restore_selection(self):
        if self._selection_cache:
            valid = [iid for iid in self._selection_cache if self.treeview.exists(iid)]
            if valid:
                self.treeview.selection_set(valid)

    def _on_select(self, event):
        self._selection_cache = set(self.treeview.selection())

    def refresh_data(self, data: list):
        self.set_data(data)
        self.render()

    def scroll_to(self, index: int):
        if index < 0 or index >= len(self._data):
            return
        visible_count = self._visible_end - self._visible_start
        new_start = max(0, index - visible_count // 2)
        new_end = min(new_start + visible_count, len(self._data))
        self.treeview.delete(*self.treeview.get_children())
        self._visible_start = new_start
        self._visible_end = new_end
        self._insert_items(new_start, new_end)
