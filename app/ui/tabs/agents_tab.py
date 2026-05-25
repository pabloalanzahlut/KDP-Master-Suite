"""
KDP_MASTER - Agents Tab
=========================
Pestaña de interfaz de usuario para la ejecucion de prompts de agentes IA.
Integrada con AgentManager y GlobalProgressManager.

Reutiliza patrones de UI existentes (search_tab, process_tab).

Autor: KDP Master System
Version: 1.0.0
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import logging

try:
    from app.core.agent_manager import AgentManager
except ImportError:
    AgentManager = None

try:
    from app.core.progress_manager import GlobalProgressManager
except ImportError:
    GlobalProgressManager = None

try:
    from app.core.design_system import design_tokens, get_font, get_color, get_spacing
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False

logger = logging.getLogger(__name__)


def setup_agents_tab(self):
    """
    Configura la pestaña de Agentes IA en la interfaz principal.
    Reutiliza patrones de UI existentes del proyecto.
    """
    for widget in self.tab_agents.winfo_children():
        widget.destroy()
    
    self.agent_manager = AgentManager() if AgentManager else None
    self.progress_manager = GlobalProgressManager.get_instance() if GlobalProgressManager else None
    
    agents_main = ttk.Frame(self.tab_agents)
    agents_main.pack(fill=tk.BOTH, expand=True, padx=get_spacing("l"), pady=get_spacing("m"))
    
    header_frame = ttk.Frame(agents_main)
    header_frame.pack(fill=tk.X, pady=(0, get_spacing("l")))
    
    ttk.Label(header_frame, text="Agentes IA - KDP Master",
             font=get_font("xl", "bold")).pack(side=tk.LEFT, padx=(0, get_spacing("xl")))
    
    main_container = ttk.Frame(agents_main)
    main_container.pack(fill=tk.BOTH, expand=True)
    
    left_panel = ttk.Frame(main_container, width=350)
    left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, get_spacing("xl")))
    left_panel.pack_propagate(False)
    
    right_panel = ttk.Frame(main_container)
    right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    agent_frame = ttk.LabelFrame(left_panel, text="Seleccionar Agente", padding=get_spacing("m"))
    agent_frame.pack(fill=tk.X, pady=(0, get_spacing("l")))
    
    ttk.Label(agent_frame, text="Agente:").pack(anchor=tk.W, pady=(0, get_spacing("s")))
    
    self.agent_var = tk.StringVar()
    self.agent_combo = ttk.Combobox(agent_frame, textvariable=self.agent_var,
                                    state='readonly', font=get_font("s"))
    self.agent_combo.pack(fill=tk.X, pady=(0, get_spacing("m")))
    
    if self.agent_manager:
        agents = self.agent_manager.get_available_agents()
        self.agent_combo['values'] = [a['name'] for a in agents]
        if agents:
            self.agent_combo.current(0)
    
    self.agent_desc_text = tk.Text(agent_frame, height=3, font=get_font("xs"),
                                   wrap=tk.WORD, state=tk.DISABLED, bg="#f5f5f5")
    self.agent_desc_text.pack(fill=tk.X, pady=(get_spacing("s"), 0))
    
    self.agent_combo.bind("<<ComboboxSelected>>", self._on_agent_select)
    
    template_frame = ttk.LabelFrame(left_panel, text="Plantilla", padding=get_spacing("m"))
    template_frame.pack(fill=tk.X, pady=(0, get_spacing("l")))
    
    self.template_preview = tk.Text(template_frame, height=6, font=("Consolas", get_spacing("xs")),
                                    wrap=tk.WORD, state=tk.DISABLED, bg="#f0f0f0")
    self.template_preview.pack(fill=tk.X)
    
    history_frame = ttk.LabelFrame(left_panel, text="Estadisticas", padding=get_spacing("m"))
    history_frame.pack(fill=tk.X, pady=(0, get_spacing("l")))
    
    self.stats_label = ttk.Label(history_frame, text="Sin ejecuciones",
                                 font=get_font("s"))
    self.stats_label.pack(fill=tk.X)
    
    ttk.Button(history_frame, text="Actualizar Stats",
              command=self._update_stats, width=20).pack(pady=(get_spacing("m"), 0))
    
    ttk.Button(history_frame, text="Limpiar Historial",
              command=self._clear_history, width=20).pack(pady=(get_spacing("s"), 0))
    
    input_frame = ttk.LabelFrame(right_panel, text="Entrada", padding=get_spacing("m"))
    input_frame.pack(fill=tk.X, pady=(0, get_spacing("m")))
    
    input_toolbar = ttk.Frame(input_frame)
    input_toolbar.pack(fill=tk.X, pady=(0, get_spacing("s")))
    
    ttk.Button(input_toolbar, text="Ejecutar Agente",
              command=self._execute_agent, width=15).pack(side=tk.LEFT, padx=get_spacing("xs"))
    
    ttk.Button(input_toolbar, text="Limpiar",
              command=self._clear_input, width=10).pack(side=tk.LEFT, padx=get_spacing("xs"))
    
    ttk.Button(input_toolbar, text="Historial",
              command=self._show_history, width=10).pack(side=tk.LEFT, padx=get_spacing("xs"))
    
    self.agent_input = scrolledtext.ScrolledText(input_frame, height=6,
                                                 font=get_font("m"))
    self.agent_input.pack(fill=tk.X)
    
    output_frame = ttk.LabelFrame(right_panel, text="Respuesta de la IA", padding=get_spacing("m"))
    output_frame.pack(fill=tk.BOTH, expand=True)
    
    output_toolbar = ttk.Frame(output_frame)
    output_toolbar.pack(fill=tk.X, pady=(0, get_spacing("s")))
    
    ttk.Button(output_toolbar, text="Copiar",
              command=self._copy_response, width=10).pack(side=tk.LEFT, padx=get_spacing("xs"))
    
    ttk.Button(output_toolbar, text="Guardar",
              command=self._save_response, width=10).pack(side=tk.LEFT, padx=get_spacing("xs"))
    
    self.agent_output = scrolledtext.ScrolledText(output_frame, height=12,
                                                  font=get_font("m"),
                                                  state=tk.DISABLED, bg="#f9f9f9")
    self.agent_output.pack(fill=tk.BOTH, expand=True)
    
    self._on_agent_select(None)
    self._update_stats()


def _on_agent_select(self, event):
    """Maneja la seleccion de un agente."""
    selected = self.agent_var.get()
    
    if self.agent_manager:
        agents = self.agent_manager.get_available_agents()
        for agent in agents:
            if agent['name'] == selected:
                self.agent_desc_text.config(state=tk.NORMAL)
                self.agent_desc_text.delete("1.0", tk.END)
                self.agent_desc_text.insert("1.0", agent.get('description', ''))
                self.agent_desc_text.config(state=tk.DISABLED)
                
                self.template_preview.config(state=tk.NORMAL)
                self.template_preview.delete("1.0", tk.END)
                self.template_preview.insert("1.0", agent.get('template', ''))
                self.template_preview.config(state=tk.DISABLED)
                break


def _execute_agent(self):
    """Ejecuta el agente seleccionado con el input proporcionado."""
    prompt = self.agent_input.get("1.0", tk.END).strip()
    if not prompt:
        messagebox.showwarning("Advertencia", "Ingrese un texto para procesar")
        return
    
    agent_name = self.agent_var.get()
    if not agent_name:
        messagebox.showwarning("Advertencia", "Seleccione un agente")
        return
    
    if self.progress_manager:
        self.progress_manager.set_operation(f"Ejecutando: {agent_name}")
    
    def run_agent():
        try:
            result = self.agent_manager.execute_agent_prompt(agent_name, prompt)
            
            self.agent_output.config(state=tk.NORMAL)
            self.agent_output.delete("1.0", tk.END)
            
            if result.get("status") == "success":
                self.agent_output.insert(tk.END, result.get("response", ""))
                if self.progress_manager:
                    self.progress_manager.complete_operation("Ejecucion completada")
            else:
                self.agent_output.insert(tk.END, f"Error: {result.get('message', 'Error desconocido')}")
                if self.progress_manager:
                    self.progress_manager.set_error(result.get('message', 'Error'))
            
            self.agent_output.config(state=tk.DISABLED)
            self._update_stats()
            
        except Exception as e:
            logger.error(f"Error ejecutando agente: {e}")
            self.agent_output.config(state=tk.NORMAL)
            self.agent_output.delete("1.0", tk.END)
            self.agent_output.insert(tk.END, f"Error: {str(e)}")
            self.agent_output.config(state=tk.DISABLED)
            if self.progress_manager:
                self.progress_manager.set_error(str(e))
    
    threading.Thread(target=run_agent, daemon=True).start()


def _clear_input(self):
    """Limpia el area de entrada."""
    self.agent_input.delete("1.0", tk.END)


def _copy_response(self):
    """Copia la respuesta al portapapeles."""
    content = self.agent_output.get("1.0", tk.END).strip()
    if content:
        self.clipboard_clear()
        self.clipboard_append(content)
        messagebox.showinfo("Copiado", "Respuesta copiada al portapapeles")


def _save_response(self):
    """Guarda la respuesta en un archivo."""
    from tkinter import filedialog
    
    content = self.agent_output.get("1.0", tk.END).strip()
    if not content:
        messagebox.showwarning("Advertencia", "No hay respuesta para guardar")
        return
    
    file_path = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        initialfile="agent_response.txt"
    )
    
    if file_path:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("Guardado", f"Respuesta guardada en:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")


def _show_history(self):
    """Muestra el historial de ejecuciones en una ventana."""
    if not self.agent_manager:
        messagebox.showwarning("Advertencia", "AgentManager no disponible")
        return
    
    history = self.agent_manager.get_history(limit=20)
    
    if not history:
        messagebox.showinfo("Historial", "No hay ejecuciones en el historial")
        return
    
    history_window = tk.Toplevel(self.root)
    history_window.title("Historial de Agentes")
    history_window.geometry("700x500")
    
    tree = ttk.Treeview(history_window, columns=("Agent", "Status", "Time", "Date"),
                       show="headings")
    tree.heading("Agent", text="Agente")
    tree.heading("Status", text="Estado")
    tree.heading("Time", text="Tiempo (ms)")
    tree.heading("Date", text="Fecha")
    
    tree.column("Agent", width=150)
    tree.column("Status", width=80)
    tree.column("Time", width=100)
    tree.column("Date", width=200)
    
    for entry in history:
        tree.insert("", tk.END, values=(
            entry.get('agent_name', ''),
            entry.get('status', ''),
            entry.get('execution_time_ms', 'N/A'),
            entry.get('timestamp', '')
        ))
    
    tree.pack(fill=tk.BOTH, expand=True, padx=get_spacing("l"), pady=get_spacing("m"))
    
    def show_detail(event):
        item = tree.selection()
        if item:
            idx = tree.index(item[0])
            if idx < len(history):
                entry = history[idx]
                detail_window = tk.Toplevel(history_window)
                detail_window.title(f"Detalle - {entry.get('agent_name', '')}")
                detail_window.geometry("600x400")
                
                ttk.Label(detail_window, text="Prompt:", font=get_font("m", "bold")).pack(anchor=tk.W, padx=get_spacing("m"), pady=(get_spacing("m"), 0))
                prompt_text = tk.Text(detail_window, height=5, wrap=tk.WORD, state=tk.DISABLED)
                prompt_text.pack(fill=tk.X, padx=get_spacing("m"), pady=get_spacing("s"))
                prompt_text.config(state=tk.NORMAL)
                prompt_text.insert("1.0", entry.get('prompt', ''))
                
                ttk.Label(detail_window, text="Respuesta:", font=get_font("m", "bold")).pack(anchor=tk.W, padx=get_spacing("m"), pady=(get_spacing("m"), 0))
                response_text = tk.Text(detail_window, height=10, wrap=tk.WORD, state=tk.DISABLED)
                response_text.pack(fill=tk.BOTH, expand=True, padx=get_spacing("m"), pady=get_spacing("s"))
                response_text.config(state=tk.NORMAL)
                response_text.insert("1.0", entry.get('response', ''))
    
    tree.bind("<Double-1>", show_detail)


def _update_stats(self):
    """Actualiza las estadisticas de ejecuciones."""
    if not self.agent_manager:
        self.stats_label.config(text="AgentManager no disponible")
        return
    
    stats = self.agent_manager.get_history_stats()
    
    if stats:
        total = stats.get('total_executions', 0)
        success = stats.get('successful', 0)
        failed = stats.get('failed', 0)
        avg_time = stats.get('avg_execution_time_ms', 0)
        
        text = f"Total: {total} | Exitos: {success} | Fallos: {failed}\nTiempo promedio: {avg_time}ms"
        self.stats_label.config(text=text)
    else:
        self.stats_label.config(text="Sin ejecuciones")


def _clear_history(self):
    """Limpia el historial de ejecuciones."""
    if not self.agent_manager:
        return
    
    if messagebox.askyesno("Confirmar", "Eliminar todo el historial de agentes?"):
        deleted = self.agent_manager.clear_history()
        messagebox.showinfo("Completado", f"Se eliminaron {deleted} registros")
        self._update_stats()
