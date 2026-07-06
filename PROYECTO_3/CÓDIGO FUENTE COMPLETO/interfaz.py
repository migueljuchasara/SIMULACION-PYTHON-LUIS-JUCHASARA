"""
interfaz.py
-----------
Interfaz gráfica del juego "Quinua Dynamics: La Planta Viva".

Convierte la simulación Lotka-Volterra (simulacion.py):
- Un silo animado muestra el stock de quinua disponible.
- Un medidor tipo velocímetro y un engranaje giratorio muestran el nivel
  de procesamiento de la planta.
- Eventos aleatorios (sequías, fallas, mejoras) aparecen durante la partida.
- El jugador puede intervenir con dos acciones estratégicas.
- Una pestaña de resultados muestra la tabla numérica y el resumen final,
  tal como lo exigen las instrucciones del proyecto.
"""

import math
import csv
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np

from simulacion import SimulacionQuinua

# ---------------------------------------------------------------------
# Paleta de colores (temática andina / quinua)
# ---------------------------------------------------------------------
BG = "#FAF3E0"
PANEL_BG = "#F1E4C8"
GOLD = "#D4A017"
GOLD_DARK = "#8A6A16"
GREEN = "#5C8A4A"
GREEN_DARK = "#33501F"
RED = "#B94A3B"
RED_DARK = "#7A2E24"
BLUE = "#2E6F95"
TEXT_DARK = "#3B2E1A"
GRIS_VACIO = "#E4D8BC"
BORDE = "#8B6B3D"

FUENTE_TITULO = ("Segoe UI", 17, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 11, "bold")
FUENTE_NORMAL = ("Segoe UI", 10)
FUENTE_VALOR = ("Segoe UI", 13, "bold")
FUENTE_PEQUENA = ("Segoe UI", 9)

FPS = 20  # cuadros de animación por segundo


class QuinuaGameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌾 Quinua Dynamics — Simulador Lotka-Volterra")
        self.root.geometry("1250x800")
        self.root.minsize(1100, 720)
        self.root.configure(bg=BG)

        self._configurar_estilo()

        self.sim = None
        self.corriendo = False
        self.ultimo_dia_entero = -1
        self.t_diario, self.x_diario, self.y_diario = [], [], []
        self.filas_tabla = 0
        self.ultimo_uso_comprar = -9999
        self.ultimo_uso_mantenimiento = -9999
        self.cooldown_comprar = 15
        self.cooldown_mantenimiento = 20

        # Almacén de simulaciones guardadas: lista de dicts con datos
        self.simulaciones_guardadas = []

        self._construir_layout()
        self._dibujar_juego_vacio()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def _configurar_estilo(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL_BG)
        style.configure("TLabel", background=BG, foreground=TEXT_DARK, font=FUENTE_NORMAL)
        style.configure("Panel.TLabel", background=PANEL_BG, foreground=TEXT_DARK, font=FUENTE_NORMAL)
        style.configure("Titulo.TLabel", background=BG, foreground=TEXT_DARK, font=FUENTE_TITULO)
        style.configure("Subtitulo.TLabel", background=PANEL_BG, foreground=GOLD_DARK, font=FUENTE_SUBTITULO)
        style.configure("TButton", font=FUENTE_NORMAL, padding=6)
        style.configure("Iniciar.TButton", foreground="white", background=GREEN_DARK)
        style.map("Iniciar.TButton", background=[("active", GREEN)])
        style.configure("Peligro.TButton", foreground="white", background=RED_DARK)
        style.map("Peligro.TButton", background=[("active", RED)])
        style.configure("TNotebook", background=BG)
        style.configure("TNotebook.Tab", font=FUENTE_SUBTITULO, padding=(14, 8))
        style.configure("Treeview", font=FUENTE_PEQUENA, rowheight=22)
        style.configure("Treeview.Heading", font=FUENTE_SUBTITULO)

    def _construir_layout(self):
        titulo = ttk.Label(self.root, text="🌾 Planta Procesadora de Quinua - El Grano Que Falta",
                            style="Titulo.TLabel")
        titulo.pack(pady=(10, 2))
        subt = ttk.Label(self.root,
                          text="Simulación Lotka-Volterra: stock de quinua (presa) vs. nivel de procesamiento (depredador)",
                          style="TLabel")
        subt.pack(pady=(0, 8))

        contenedor = ttk.Frame(self.root)
        contenedor.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        contenedor.columnconfigure(0, weight=0)
        contenedor.columnconfigure(1, weight=1)
        contenedor.rowconfigure(0, weight=1)

        self._construir_panel_parametros(contenedor)

        self.notebook = ttk.Notebook(contenedor)
        self.notebook.grid(row=0, column=1, sticky="nsew")
        self.tab_juego = ttk.Frame(self.notebook, style="TFrame")
        self.tab_resultados = ttk.Frame(self.notebook, style="TFrame")
        self.tab_fase = ttk.Frame(self.notebook, style="TFrame")
        self.tab_comparar = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.tab_juego, text="🎮  Simulación")
        self.notebook.add(self.tab_resultados, text="📊  Resultados")
        self.notebook.add(self.tab_fase, text="🔄  Diagrama de Fase")
        self.notebook.add(self.tab_comparar, text="📁  Comparar Simulaciones")

        self._construir_pestana_juego(self.tab_juego)
        self._construir_pestana_resultados(self.tab_resultados)
        self._construir_pestana_fase(self.tab_fase)
        self._construir_pestana_comparar(self.tab_comparar)

    # -- Panel de parámetros (izquierda) --------------------------------
    def _construir_panel_parametros(self, padre):
        # Panel externo con scrollbar
        panel_outer = ttk.Frame(padre, style="Panel.TFrame", width=290)
        panel_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        panel_outer.grid_propagate(False)
        panel_outer.rowconfigure(0, weight=1)
        panel_outer.columnconfigure(0, weight=1)

        canvas_panel = tk.Canvas(panel_outer, bg=PANEL_BG, highlightthickness=0, width=270)
        scrollbar_panel = ttk.Scrollbar(panel_outer, orient="vertical", command=canvas_panel.yview)
        canvas_panel.configure(yscrollcommand=scrollbar_panel.set)
        canvas_panel.grid(row=0, column=0, sticky="nsew")
        scrollbar_panel.grid(row=0, column=1, sticky="ns")

        panel = tk.Frame(canvas_panel, bg=PANEL_BG, padx=10, pady=10)
        ventana_panel = canvas_panel.create_window((0, 0), window=panel, anchor="nw")

        def _ajustar_scroll(event):
            canvas_panel.configure(scrollregion=canvas_panel.bbox("all"))
            canvas_panel.itemconfigure(ventana_panel, width=canvas_panel.winfo_width())

        panel.bind("<Configure>", _ajustar_scroll)
        canvas_panel.bind("<Configure>", lambda e: canvas_panel.itemconfigure(
            ventana_panel, width=e.width))

        # Scroll con rueda del mouse
        def _scroll_rueda(event):
            canvas_panel.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas_panel.bind_all("<MouseWheel>", _scroll_rueda)

        # ── Título ──────────────────────────────────────────────────────
        tk.Label(panel, text="⚙️ Parámetros del modelo", bg=PANEL_BG,
                 fg=GOLD_DARK, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 8))

        # ── Configuración de cada parámetro con Spinbox ─────────────────
        # (clave, etiqueta, valor_defecto, min, max, incremento, formato)
        self.vars_param = {}
        campos_spin = [
            ("x0",      "Stock inicial de quinua (kg)",     "10000",    "500",     "50000",  "500",      0),
            ("y0",      "Procesamiento inicial (kg/día)",   "2000",     "100",     "10000",  "100",      0),
            ("alpha",   "α — Tasa de llegada de quinua",    "0.042",    "0.001",   "0.2",    "0.001",    3),
            ("beta",    "β — Tasa de consumo/procesamiento","0.00003",  "0.000001","0.001",  "0.000001", 6),
            ("delta",   "δ — Conversión stock→producción",  "0.000005", "0.000001","0.0001", "0.000001", 6),
            ("gamma",   "γ — Reducción por fallas",         "0.035",    "0.001",   "0.2",    "0.001",    3),
            ("T_total", "Tiempo total de simulación (días)","180",      "10",      "730",    "10",       0),
            ("dt",      "Paso de tiempo dt (días)",         "0.5",      "0.1",     "2.0",    "0.1",      1),
        ]

        for clave, etiqueta, valor_def, vmin, vmax, incr, decimales in campos_spin:
            tk.Label(panel, text=etiqueta, bg=PANEL_BG, fg=TEXT_DARK,
                     font=FUENTE_PEQUENA, wraplength=240,
                     justify="left").pack(anchor="w", pady=(6, 0))

            var = tk.StringVar(value=valor_def)

            spin = tk.Spinbox(
                panel,
                from_=float(vmin), to=float(vmax),
                increment=float(incr),
                textvariable=var,
                width=18,
                relief="flat",
                bg="#FFF8EC",
                fg=TEXT_DARK,
                activebackground=GOLD,
                highlightthickness=1,
                highlightbackground=BORDE,
                highlightcolor=GOLD,
                font=("Segoe UI", 9, "bold"),
                justify="right",
                format=f"%0.{decimales}f" if decimales > 0 else "%0.0f",
            )
            spin.pack(anchor="w", pady=(1, 0), fill="x")
            self.vars_param[clave] = (var, spin)

        # ── Separador + velocidad animación ─────────────────────────────
        ttk.Separator(panel).pack(fill="x", pady=10)

        tk.Label(panel, text="🎚️ Velocidad de animación", bg=PANEL_BG,
                 fg=TEXT_DARK, font=FUENTE_PEQUENA).pack(anchor="w")
        frame_vel = tk.Frame(panel, bg=PANEL_BG)
        frame_vel.pack(fill="x", pady=(2, 0))
        self.var_velocidad = tk.DoubleVar(value=6.0)
        self.lbl_vel_valor = tk.Label(frame_vel, text="6 días/s", bg=PANEL_BG,
                                       fg=TEXT_DARK, font=FUENTE_PEQUENA, width=9)
        self.lbl_vel_valor.pack(side="right")
        ttk.Scale(frame_vel, from_=1, to=25, variable=self.var_velocidad,
                  orient="horizontal",
                  command=lambda v: self.lbl_vel_valor.configure(
                      text=f"{float(v):.0f} días/s")).pack(side="left", fill="x", expand=True)
        tk.Label(panel, text="Lento ←————→ Rápido", bg=PANEL_BG,
                 fg=TEXT_DARK, font=("Segoe UI", 8)).pack(anchor="center", pady=(0, 8))

        # ── Botones de control ───────────────────────────────────────────
        ttk.Separator(panel).pack(fill="x", pady=6)

        self.btn_iniciar = ttk.Button(panel, text="▶ Iniciar simulación",
                                       style="Iniciar.TButton", command=self.iniciar_simulacion)
        self.btn_iniciar.pack(fill="x", pady=3)
        self.btn_pausar = ttk.Button(panel, text="⏸ Pausar",
                                      command=self.pausar_reanudar, state="disabled")
        self.btn_pausar.pack(fill="x", pady=3)
        self.btn_reiniciar = ttk.Button(panel, text="⟲ Reiniciar",
                                         command=self.reiniciar_simulacion)
        self.btn_reiniciar.pack(fill="x", pady=3)
        self.btn_guardar = ttk.Button(panel, text="💾 Guardar simulación",
                                       command=self._guardar_simulacion, state="disabled")
        self.btn_guardar.pack(fill="x", pady=3)

        ttk.Separator(panel).pack(fill="x", pady=10)
        tk.Label(panel, text="🕹️ Acciones del usuario", bg=PANEL_BG,
                 fg=GOLD_DARK, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 6))

        self.btn_comprar = ttk.Button(panel, text="🌾 Comprar quinua extra",
                                       command=self._accion_comprar, state="disabled")
        self.btn_comprar.pack(fill="x", pady=3)
        self.btn_mantenimiento = ttk.Button(panel, text="🔧 Mantenimiento preventivo",
                                             command=self._accion_mantenimiento, state="disabled")
        self.btn_mantenimiento.pack(fill="x", pady=3)

        tk.Label(panel, text="Compra quinua a otro proveedor o programa\n"
                              "mantenimiento para reducir fallas. Cada acción\n"
                              "tiene un tiempo de espera antes de repetirse.",
                  bg=PANEL_BG, fg=TEXT_DARK, font=FUENTE_PEQUENA, wraplength=240,
                  justify="left").pack(anchor="w", pady=(6, 0))

    # -- Pestaña "simulacion" --------------------------------------------------
    def _construir_pestana_juego(self, padre):
        padre.columnconfigure(0, weight=1)
        padre.columnconfigure(1, weight=1)
        padre.rowconfigure(2, weight=1)

        # Barra superior: día, salud, puntaje
        barra = ttk.Frame(padre, style="TFrame")
        barra.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(6, 4), padx=6)
        barra.columnconfigure(1, weight=1)

        self.lbl_dia = ttk.Label(barra, text="Día: 0 / 0", font=FUENTE_SUBTITULO)
        self.lbl_dia.grid(row=0, column=0, sticky="w")

        self.canvas_salud = tk.Canvas(barra, height=22, bg=BG, highlightthickness=0)
        self.canvas_salud.grid(row=0, column=1, sticky="ew", padx=12)

        self.lbl_puntaje = ttk.Label(barra, text="Puntaje: 0", font=FUENTE_SUBTITULO)
        self.lbl_puntaje.grid(row=0, column=2, sticky="e")

        self.lbl_evento = ttk.Label(padre, text="Sin eventos activos.",
                                     background=PANEL_BG, foreground=TEXT_DARK,
                                     font=FUENTE_PEQUENA, anchor="w", padding=6,
                                     wraplength=1100)
        self.lbl_evento.grid(row=1, column=0, columnspan=2, sticky="ew", padx=6, pady=(0, 4))

        # Canvas del juego (silo + medidor + engranaje)
        self.canvas_juego = tk.Canvas(padre, bg=BG, highlightthickness=1,
                                      highlightbackground=BORDE, height=380)
        self.canvas_juego.grid(row=2, column=0, sticky="nsew", padx=(6, 3), pady=6)

        # Gráfico en tiempo real
        marco_grafico = ttk.Frame(padre, style="TFrame")
        marco_grafico.grid(row=2, column=1, sticky="nsew", padx=(3, 6), pady=6)
        self._construir_grafico(marco_grafico)

        self.canvas_juego.bind("<Configure>", lambda e: self._dibujar_juego())

    def _construir_grafico(self, padre):
        self.fig = Figure(figsize=(5.2, 4.2), dpi=100, facecolor=BG)
        self.ax1 = self.fig.add_subplot(111)
        self.ax1.set_facecolor("#FFFDF7")
        self.ax2 = self.ax1.twinx()

        self.linea_x, = self.ax1.plot([], [], color=GOLD_DARK, linewidth=2.2, label="Stock de quinua (kg)")
        self.linea_y, = self.ax2.plot([], [], color=GREEN_DARK, linewidth=2.2, label="Procesamiento (kg/día)")

        self.ax1.set_xlabel("Días")
        self.ax1.set_ylabel("Stock de quinua (kg)", color=GOLD_DARK)
        self.ax2.set_ylabel("Procesamiento (kg/día)", color=GREEN_DARK)
        self.ax1.tick_params(axis='y', labelcolor=GOLD_DARK)
        self.ax2.tick_params(axis='y', labelcolor=GREEN_DARK)
        self.ax1.set_title("Evolución del sistema en el tiempo", fontsize=11, color=TEXT_DARK)
        lineas = [self.linea_x, self.linea_y]
        self.ax1.legend(lineas, [l.get_label() for l in lineas], loc="upper right", fontsize=8)
        self.fig.tight_layout()

        self.canvas_chart = FigureCanvasTkAgg(self.fig, master=padre)
        self.canvas_chart.get_tk_widget().pack(fill="both", expand=True)
        self.canvas_chart.draw()

    # -- Pestaña "Resultados" --------------------------------------------
    def _construir_pestana_resultados(self, padre):
        padre.columnconfigure(0, weight=1)
        padre.rowconfigure(1, weight=1)

        encabezado = ttk.Frame(padre, style="TFrame")
        encabezado.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        ttk.Label(encabezado, text="📊 Resultados numéricos de la simulación",
                  style="Titulo.TLabel", font=FUENTE_SUBTITULO).pack(side="left")
        ttk.Button(encabezado, text="⬇ Exportar CSV", command=self._exportar_csv).pack(side="right")

        columnas = ("dia", "stock", "procesamiento", "evento")
        self.tabla = ttk.Treeview(padre, columns=columnas, show="headings", height=14)
        self.tabla.heading("dia", text="Día")
        self.tabla.heading("stock", text="Stock de quinua (kg)")
        self.tabla.heading("procesamiento", text="Procesamiento (kg/día)")
        self.tabla.heading("evento", text="Evento")
        self.tabla.column("dia", width=70, anchor="center")
        self.tabla.column("stock", width=170, anchor="center")
        self.tabla.column("procesamiento", width=190, anchor="center")
        self.tabla.column("evento", width=380, anchor="w")
        self.tabla.grid(row=1, column=0, sticky="nsew", padx=8)
        scroll = ttk.Scrollbar(padre, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.grid(row=1, column=1, sticky="ns")

        # ── Panel de resumen mejorado ──────────────────────────────────────
        marco_resumen = tk.Frame(padre, bg=PANEL_BG, bd=2, relief="groove")
        marco_resumen.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=(6, 8))
        marco_resumen.columnconfigure(0, weight=1)
        marco_resumen.columnconfigure(1, weight=1)
        marco_resumen.columnconfigure(2, weight=1)

        self.lbl_resumen_estado = tk.Label(marco_resumen, text="Ejecuta una simulación para ver el resumen.",
                                            bg=PANEL_BG, fg=TEXT_DARK, font=FUENTE_SUBTITULO,
                                            anchor="w", padx=10, pady=6)
        self.lbl_resumen_estado.grid(row=0, column=0, columnspan=3, sticky="ew")

        ttk.Separator(marco_resumen, orient="horizontal").grid(row=1, column=0, columnspan=3, sticky="ew", padx=8)

        # Columna 1: días y puntaje
        col1 = tk.Frame(marco_resumen, bg=PANEL_BG)
        col1.grid(row=2, column=0, sticky="nsew", padx=10, pady=6)
        self._mk_stat_lbl(col1, "📅 Días simulados", "lbl_r_dias")
        self._mk_stat_lbl(col1, "🏆 Puntaje final", "lbl_r_puntaje")
        self._mk_stat_lbl(col1, "⚡ Eventos ocurridos", "lbl_r_eventos")

        # Separador vertical
        ttk.Separator(marco_resumen, orient="vertical").grid(row=2, column=1, sticky="ns", padx=2, pady=4)

        # Columna 2: stock
        col2 = tk.Frame(marco_resumen, bg=PANEL_BG)
        col2.grid(row=2, column=1, sticky="nsew", padx=10, pady=6)
        tk.Label(col2, text="🌾 Stock de quinua", bg=PANEL_BG, fg=GOLD_DARK,
                 font=FUENTE_SUBTITULO).pack(anchor="w")
        self._mk_stat_lbl(col2, "  Final", "lbl_r_stock_final")
        self._mk_stat_lbl(col2, "  Máximo", "lbl_r_stock_max")
        self._mk_stat_lbl(col2, "  Mínimo", "lbl_r_stock_min")

        # Columna 3: procesamiento
        col3 = tk.Frame(marco_resumen, bg=PANEL_BG)
        col3.grid(row=2, column=2, sticky="nsew", padx=10, pady=6)
        tk.Label(col3, text="⚙️ Procesamiento", bg=PANEL_BG, fg=GREEN_DARK,
                 font=FUENTE_SUBTITULO).pack(anchor="w")
        self._mk_stat_lbl(col3, "  Final", "lbl_r_proc_final")
        self._mk_stat_lbl(col3, "  Máximo", "lbl_r_proc_max")
        self._mk_stat_lbl(col3, "  Mínimo", "lbl_r_proc_min")

    def _mk_stat_lbl(self, parent, titulo, attr_valor):
        """Crea un par etiqueta-título / etiqueta-valor y los guarda como atributos."""
        f = tk.Frame(parent, bg=PANEL_BG)
        f.pack(anchor="w", fill="x", pady=2)
        tk.Label(f, text=titulo + ": ", bg=PANEL_BG, fg=TEXT_DARK,
                 font=FUENTE_PEQUENA).pack(side="left")
        lbl = tk.Label(f, text="—", bg=PANEL_BG, fg=TEXT_DARK, font=("Segoe UI", 10, "bold"))
        lbl.pack(side="left")
        setattr(self, attr_valor, lbl)

    # ------------------------------------------------------------------
    # Lectura y validación de parámetros
    # ------------------------------------------------------------------
    def _leer_parametros(self):
        try:
            valores = {clave: float(var.get()) for clave, (var, _) in self.vars_param.items()}
        except (ValueError, tk.TclError):
            messagebox.showerror("Parámetro inválido", "Todos los campos deben ser números válidos.")
            return None

        if valores["x0"] <= 0 or valores["y0"] <= 0:
            messagebox.showerror("Parámetro inválido", "El stock inicial y el procesamiento inicial deben ser mayores a 0.")
            return None
        if valores["T_total"] <= 0:
            messagebox.showerror("Parámetro inválido", "El tiempo total de simulación debe ser mayor a 0.")
            return None
        if valores["dt"] <= 0 or valores["dt"] > valores["T_total"]:
            messagebox.showerror("Parámetro inválido", "El paso de tiempo dt debe ser mayor a 0 y menor al tiempo total.")
            return None
        for clave in ("alpha", "beta", "delta", "gamma"):
            if valores[clave] < 0:
                messagebox.showerror("Parámetro inválido", f"La tasa '{clave}' no puede ser negativa.")
                return None
        return valores

    # ------------------------------------------------------------------
    # Control de la simulación
    # ------------------------------------------------------------------
    def iniciar_simulacion(self):
        valores = self._leer_parametros()
        if valores is None:
            return

        self.sim = SimulacionQuinua(
            x0=valores["x0"], y0=valores["y0"],
            alpha=valores["alpha"], beta=valores["beta"],
            delta=valores["delta"], gamma=valores["gamma"],
            dt=valores["dt"],
        )
        self.T_total = valores["T_total"]
        self.ultimo_dia_entero = -1
        self.t_diario, self.x_diario, self.y_diario = [0.0], [valores["x0"]], [valores["y0"]]
        self.ultimo_uso_comprar = -9999
        self.ultimo_uso_mantenimiento = -9999

        for item in self.tabla.get_children():
            self.tabla.delete(item)
        self.filas_tabla = 0
        self._insertar_fila_tabla(0, valores["x0"], valores["y0"], "Inicio de la simulación")

        self._set_estado_parametros("disabled")
        self.btn_iniciar.configure(state="disabled")
        self.btn_pausar.configure(state="normal", text="⏸ Pausar")
        self.btn_guardar.configure(state="disabled")
        self.btn_comprar.configure(state="normal")
        self.btn_mantenimiento.configure(state="normal")

        self.corriendo = True
        self.lbl_evento.configure(text="Sin eventos activos.", background=PANEL_BG)
        self._actualizar_barra_salud(1.0)
        self._actualizar_grafico()
        self._dibujar_juego()
        self.root.after(int(1000 / FPS), self._tick)

    def pausar_reanudar(self):
        if not self.sim or self.sim.colapsado:
            return
        self.corriendo = not self.corriendo
        self.btn_pausar.configure(text="⏸ Pausar" if self.corriendo else "▶ Reanudar")
        if self.corriendo:
            self.root.after(int(1000 / FPS), self._tick)

    def reiniciar_simulacion(self):
        self.corriendo = False
        self.sim = None
        self._set_estado_parametros("normal")
        self.btn_iniciar.configure(state="normal")
        self.btn_pausar.configure(state="disabled", text="⏸ Pausar")
        self.btn_guardar.configure(state="disabled")
        self.btn_comprar.configure(state="disabled", text="🌾 Comprar quinua extra")
        self.btn_mantenimiento.configure(state="disabled", text="🔧 Mantenimiento preventivo")
        self.lbl_dia.configure(text="Día: 0 / 0")
        self.lbl_puntaje.configure(text="Puntaje: 0")
        self.lbl_evento.configure(text="Sin eventos activos.", background=PANEL_BG)
        self._actualizar_barra_salud(1.0)
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        # Resetear etiquetas del resumen
        self.lbl_resumen_estado.configure(
            text="Ejecuta una simulación para ver el resumen.", bg=PANEL_BG, fg=TEXT_DARK)
        for attr in ("lbl_r_dias", "lbl_r_puntaje", "lbl_r_eventos",
                     "lbl_r_stock_final", "lbl_r_stock_max", "lbl_r_stock_min",
                     "lbl_r_proc_final", "lbl_r_proc_max", "lbl_r_proc_min"):
            getattr(self, attr).configure(text="—", fg=TEXT_DARK)
        self.linea_x.set_data([], [])
        self.linea_y.set_data([], [])
        self.canvas_chart.draw_idle()
        self._actualizar_diagrama_fase()
        self._dibujar_juego_vacio()

    def _set_estado_parametros(self, estado):
        for _, (_, widget) in self.vars_param.items():
            widget.configure(state=estado)

    # ------------------------------------------------------------------
    # Bucle principal de animación
    # ------------------------------------------------------------------
    def _tick(self):
        if not self.corriendo or self.sim is None:
            return

        dias_por_seg = self.var_velocidad.get()
        dias_objetivo = dias_por_seg / FPS
        n_pasos = max(1, round(dias_objetivo / self.sim.dt))

        evento_nuevo = None
        colapso = False
        for _ in range(n_pasos):
            if self.sim.t >= self.T_total:
                break
            colapso, ev = self.sim.paso()
            if ev is not None:
                evento_nuevo = ev
            dia_actual = int(self.sim.t)
            if dia_actual > self.ultimo_dia_entero:
                self.ultimo_dia_entero = dia_actual
                self.t_diario.append(self.sim.t)
                self.x_diario.append(self.sim.x)
                self.y_diario.append(self.sim.y)
                # Mostrar todos los eventos activos en cada fila
                if self.sim.eventos_activos:
                    nombre_evento = " | ".join(e.nombre for e in self.sim.eventos_activos)
                elif ev is not None:
                    nombre_evento = ev.nombre
                else:
                    nombre_evento = ""
                self._insertar_fila_tabla(dia_actual, self.sim.x, self.sim.y, nombre_evento)
            if colapso:
                break

        self._dibujar_juego()
        self._actualizar_grafico()
        self._actualizar_diagrama_fase()
        self._actualizar_barra_estado(evento_nuevo)
        self._actualizar_cooldowns()

        if colapso:
            self._fin_simulacion(exito=False)
            return
        if self.sim.t >= self.T_total:
            self._fin_simulacion(exito=True)
            return

        self.root.after(int(1000 / FPS), self._tick)

    def _fin_simulacion(self, exito):
        self.corriendo = False
        self.btn_pausar.configure(state="disabled")
        self.btn_comprar.configure(state="disabled")
        self.btn_mantenimiento.configure(state="disabled")
        self.btn_guardar.configure(state="normal")
        resumen = self.sim.resumen()

        if exito:
            self.lbl_evento.configure(
                text=f"🏆 ¡Simulación completada con éxito! La planta se mantuvo operando durante "
                     f"{resumen['dias_transcurridos']} días.",
                background="#DCEFD2")
        else:
            self.lbl_evento.configure(
                text=f"💥 Colapso del sistema en el día {resumen['dias_transcurridos']}: {resumen['causa_colapso']}",
                background="#F6D3CC")

        self._mostrar_resumen(resumen, exito)
        self.notebook.select(self.tab_resultados)

    def _mostrar_resumen(self, r, exito):
        estado = ("✅ ÉXITO — la planta operó de forma estable todo el periodo simulado."
                  if exito else f"⚠️ COLAPSO — {r['causa_colapso']}")
        color_fondo = "#DCEFD2" if exito else "#F6D3CC"
        color_texto = "#2D6A2D" if exito else "#8B1A1A"

        self.lbl_resumen_estado.configure(text=estado, bg=color_fondo, fg=color_texto)

        self.lbl_r_dias.configure(text=f"{r['dias_transcurridos']} días")
        self.lbl_r_puntaje.configure(text=f"{r['puntaje']} pts",
                                      fg=GOLD_DARK if r['puntaje'] > 500 else TEXT_DARK)
        self.lbl_r_eventos.configure(text=str(r['num_eventos']))

        self.lbl_r_stock_final.configure(text=f"{r['stock_final']:,.1f} kg")
        self.lbl_r_stock_max.configure(text=f"{r['stock_maximo']:,.1f} kg", fg=GREEN_DARK)
        self.lbl_r_stock_min.configure(text=f"{r['stock_minimo']:,.1f} kg", fg=RED_DARK)

        self.lbl_r_proc_final.configure(text=f"{r['procesamiento_final']:,.1f} kg/día")
        self.lbl_r_proc_max.configure(text=f"{r['procesamiento_maximo']:,.1f} kg/día", fg=GREEN_DARK)
        self.lbl_r_proc_min.configure(text=f"{r['procesamiento_minimo']:,.1f} kg/día", fg=RED_DARK)

    # ------------------------------------------------------------------
    # Acciones del jugador
    # ------------------------------------------------------------------
    def _accion_comprar(self):
        if not self.sim or self.sim.t - self.ultimo_uso_comprar < self.cooldown_comprar:
            return
        self.sim.accion_comprar_quinua(cantidad=self.sim.x0 * 0.25)
        self.ultimo_uso_comprar = self.sim.t
        self.sim.log_eventos.append(f"Día {self.sim.t:.1f}: el jugador compró quinua extra a otro proveedor.")

    def _accion_mantenimiento(self):
        if not self.sim or self.sim.t - self.ultimo_uso_mantenimiento < self.cooldown_mantenimiento:
            return
        self.sim.accion_mantenimiento_preventivo()
        self.ultimo_uso_mantenimiento = self.sim.t

    def _actualizar_cooldowns(self):
        if not self.sim:
            return
        restante_c = self.cooldown_comprar - (self.sim.t - self.ultimo_uso_comprar)
        if restante_c > 0:
            self.btn_comprar.configure(state="disabled", text=f"🌾 Disponible en {restante_c:.0f} días")
        else:
            self.btn_comprar.configure(state="normal", text="🌾 Comprar quinua extra")

        restante_m = self.cooldown_mantenimiento - (self.sim.t - self.ultimo_uso_mantenimiento)
        if restante_m > 0:
            self.btn_mantenimiento.configure(state="disabled", text=f"🔧 Disponible en {restante_m:.0f} días")
        else:
            self.btn_mantenimiento.configure(state="normal", text="🔧 Mantenimiento preventivo")

    # ------------------------------------------------------------------
    # Tabla y gráfico
    # ------------------------------------------------------------------
    def _insertar_fila_tabla(self, dia, x, y, evento):
        self.tabla.insert("", "end", values=(dia, f"{x:,.1f}", f"{y:,.1f}", evento))
        self.filas_tabla += 1
        hijos = self.tabla.get_children()
        if hijos:
            self.tabla.see(hijos[-1])

    def _actualizar_grafico(self):
        self.linea_x.set_data(self.t_diario, self.x_diario)
        self.linea_y.set_data(self.t_diario, self.y_diario)
        self.ax1.relim(); self.ax1.autoscale_view()
        self.ax2.relim(); self.ax2.autoscale_view()
        self.canvas_chart.draw_idle()

    def _actualizar_barra_estado(self, evento_nuevo):
        dia_txt = f"Día: {int(self.sim.t)} / {int(self.T_total)}"
        self.lbl_dia.configure(text=dia_txt)
        self.lbl_puntaje.configure(text=f"Puntaje: {int(self.sim.puntaje)}")
        self._actualizar_barra_salud(self.sim.salud_sistema())

        if self.sim.eventos_activos:
            partes = [f"{ev.nombre} ({ev.dias_restantes:.0f}d restantes)" for ev in self.sim.eventos_activos]
            colores = {"bueno": "#DCEFD2", "malo": "#F6D3CC", "neutro": "#D6E6F0"}
            color = colores.get(self.sim.eventos_activos[0].tipo, PANEL_BG)
            self.lbl_evento.configure(text="⚡ Eventos activos: " + " | ".join(partes), background=color)
        else:
            self.lbl_evento.configure(text="Sin eventos activos.", background=PANEL_BG)

    def _actualizar_barra_salud(self, salud):
        c = self.canvas_salud
        c.delete("all")
        w = c.winfo_width()
        if w <= 1:
            w = 300
        h = c.winfo_height()
        if h <= 1:
            h = 22
        c.create_rectangle(0, 0, w, h, fill=GRIS_VACIO, outline=BORDE)
        color = RED if salud < 0.35 else (GOLD if salud < 0.7 else GREEN)
        c.create_rectangle(0, 0, w * salud, h, fill=color, outline="")
        c.create_text(w / 2, h / 2, text=f"Salud de la planta: {int(salud * 100)}%",
                       font=FUENTE_PEQUENA, fill=TEXT_DARK)

    # ------------------------------------------------------------------
    # Guardar simulación para comparar
    # ------------------------------------------------------------------
    def _guardar_simulacion(self):
        if not self.sim or len(self.t_diario) < 2:
            messagebox.showinfo("Guardar", "No hay datos suficientes para guardar.")
            return
        nombre = f"Sim {len(self.simulaciones_guardadas) + 1} — {datetime.now().strftime('%H:%M:%S')}"
        resumen = self.sim.resumen()
        entrada = {
            "nombre": nombre,
            "t": list(self.t_diario),
            "x": list(self.x_diario),
            "y": list(self.y_diario),
            "resumen": resumen,
            "params": {clave: var.get() for clave, (var, _) in self.vars_param.items()},
        }
        self.simulaciones_guardadas.append(entrada)
        self._refrescar_lista_guardadas()
        self._refrescar_grafico_comparacion()
        messagebox.showinfo("Guardado", f"Simulación guardada como:\n{nombre}")

    def _refrescar_lista_guardadas(self):
        self.lista_guardadas.delete(0, "end")
        for s in self.simulaciones_guardadas:
            r = s["resumen"]
            etiq = (f"{s['nombre']}  |  {r['dias_transcurridos']} días  |  "
                    f"Puntaje: {r['puntaje']}  |  "
                    f"{'✅ Éxito' if not r['colapsado'] else '⚠️ Colapso'}")
            self.lista_guardadas.insert("end", etiq)

    def _refrescar_grafico_comparacion(self):
        self.ax_comp.clear()
        colores = plt.get_cmap("tab10")
        for i, s in enumerate(self.simulaciones_guardadas):
            color = colores(i % 10)
            self.ax_comp.plot(s["t"], s["x"], color=color, linewidth=1.8,
                              label=f"{s['nombre']} — Stock", linestyle="-")
            self.ax_comp_y.clear() if i == 0 else None
        self.ax_comp_y.clear()
        for i, s in enumerate(self.simulaciones_guardadas):
            color = colores(i % 10)
            self.ax_comp_y.plot(s["t"], s["y"], color=color, linewidth=1.8,
                                linestyle="--", alpha=0.75)
        self.ax_comp.set_xlabel("Días")
        self.ax_comp.set_ylabel("Stock de quinua (kg)", color=GOLD_DARK)
        self.ax_comp_y.set_ylabel("Procesamiento (kg/día)", color=GREEN_DARK)
        self.ax_comp.set_title("Comparación de simulaciones guardadas\n"
                                "(— Stock quinua  /  -- Procesamiento)")
        if self.simulaciones_guardadas:
            self.ax_comp.legend(loc="upper right", fontsize=7)
        self.fig_comp.tight_layout()
        self.canvas_comp.draw_idle()

    def _eliminar_guardada(self):
        sel = self.lista_guardadas.curselection()
        if not sel:
            return
        idx = sel[0]
        self.simulaciones_guardadas.pop(idx)
        self._refrescar_lista_guardadas()
        self._refrescar_grafico_comparacion()

    def _exportar_guardadas_csv(self):
        if not self.simulaciones_guardadas:
            messagebox.showinfo("Exportar", "No hay simulaciones guardadas.")
            return
        ruta = filedialog.asksaveasfilename(defaultextension=".csv",
                                             filetypes=[("Archivo CSV", "*.csv")],
                                             initialfile="comparacion_simulaciones.csv")
        if not ruta:
            return
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["simulacion", "dia", "stock_kg", "procesamiento_kg_dia"])
            for s in self.simulaciones_guardadas:
                for t, x, y in zip(s["t"], s["x"], s["y"]):
                    w.writerow([s["nombre"], f"{t:.1f}", f"{x:.2f}", f"{y:.2f}"])
        messagebox.showinfo("Exportado", f"Comparación exportada a:\n{ruta}")

    # ------------------------------------------------------------------
    # Exportar CSV (simulación actual)
    # ------------------------------------------------------------------
    def _exportar_csv(self):
        if not self.t_diario or len(self.t_diario) < 2:
            messagebox.showinfo("Exportar CSV", "Primero corre una simulación para poder exportar resultados.")
            return
        ruta = filedialog.asksaveasfilename(defaultextension=".csv",
                                             filetypes=[("Archivo CSV", "*.csv")],
                                             initialfile="resultados_simulacion_quinua.csv")
        if not ruta:
            return
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            escritor.writerow(["dia", "stock_quinua_kg", "procesamiento_kg_dia"])
            for t, x, y in zip(self.t_diario, self.x_diario, self.y_diario):
                escritor.writerow([f"{t:.1f}", f"{x:.2f}", f"{y:.2f}"])
        messagebox.showinfo("Exportar CSV", f"Resultados exportados a:\n{ruta}")

    # ------------------------------------------------------------------
    # Pestaña "Diagrama de Fase" (y en función de x)
    # ------------------------------------------------------------------
    def _construir_pestana_fase(self, padre):
        padre.columnconfigure(0, weight=1)
        padre.rowconfigure(1, weight=1)

        enc = ttk.Frame(padre, style="TFrame")
        enc.grid(row=0, column=0, sticky="ew", padx=8, pady=8)
        ttk.Label(enc, text="🔄 Diagrama de Fase — Depredador (Procesamiento) vs. Presa (Stock)",
                  style="Titulo.TLabel", font=FUENTE_SUBTITULO).pack(side="left")

        explicacion = (
            "El diagrama de fase muestra la trayectoria del sistema en el espacio (x, y): "
            "cada punto es un instante de tiempo. Las órbitas cerradas son típicas del modelo "
            "Lotka-Volterra. El punto inicial está marcado en verde y el final en rojo."
        )
        ttk.Label(padre, text=explicacion, style="TLabel", font=FUENTE_PEQUENA,
                  wraplength=900).grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 4))

        marco_fig = ttk.Frame(padre, style="TFrame")
        marco_fig.grid(row=2, column=0, sticky="nsew", padx=8, pady=4)
        padre.rowconfigure(2, weight=1)

        self.fig_fase = Figure(figsize=(7, 4.5), dpi=100, facecolor=BG)
        self.ax_fase = self.fig_fase.add_subplot(111)
        self.ax_fase.set_facecolor("#FFFDF7")
        self.ax_fase.set_xlabel("Stock de quinua — presa x(t)  (kg)", color=GOLD_DARK)
        self.ax_fase.set_ylabel("Procesamiento — depredador y(t)  (kg/día)", color=GREEN_DARK)
        self.ax_fase.set_title("Diagrama de Fase: Depredador en función de la Presa",
                               fontsize=11, color=TEXT_DARK)
        self.linea_fase, = self.ax_fase.plot([], [], color=BLUE, linewidth=1.8,
                                              label="Trayectoria del sistema")
        self.punto_inicio_fase, = self.ax_fase.plot([], [], "o", color=GREEN, markersize=9,
                                                     label="Punto inicial", zorder=5)
        self.punto_fin_fase, = self.ax_fase.plot([], [], "o", color=RED, markersize=9,
                                                  label="Punto final", zorder=5)
        self.ax_fase.legend(loc="upper right", fontsize=8)
        self.fig_fase.tight_layout()

        self.canvas_fase = FigureCanvasTkAgg(self.fig_fase, master=marco_fig)
        self.canvas_fase.get_tk_widget().pack(fill="both", expand=True)
        self.canvas_fase.draw()

    def _actualizar_diagrama_fase(self):
        if not self.x_diario or len(self.x_diario) < 2:
            self.linea_fase.set_data([], [])
            self.punto_inicio_fase.set_data([], [])
            self.punto_fin_fase.set_data([], [])
            self.canvas_fase.draw_idle()
            return
        self.linea_fase.set_data(self.x_diario, self.y_diario)
        self.punto_inicio_fase.set_data([self.x_diario[0]], [self.y_diario[0]])
        self.punto_fin_fase.set_data([self.x_diario[-1]], [self.y_diario[-1]])
        self.ax_fase.relim()
        self.ax_fase.autoscale_view()
        self.canvas_fase.draw_idle()

    # ------------------------------------------------------------------
    # Pestaña "Comparar Simulaciones"
    # ------------------------------------------------------------------
    def _construir_pestana_comparar(self, padre):
        padre.columnconfigure(0, weight=1)
        padre.columnconfigure(1, weight=3)
        padre.rowconfigure(1, weight=1)

        enc = ttk.Frame(padre, style="TFrame")
        enc.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        ttk.Label(enc, text="📁 Comparar Simulaciones Guardadas",
                  style="Titulo.TLabel", font=FUENTE_SUBTITULO).pack(side="left")
        ttk.Button(enc, text="📥 Exportar todas CSV",
                   command=self._exportar_guardadas_csv).pack(side="right", padx=4)
        ttk.Button(enc, text="🗑 Eliminar seleccionada",
                   command=self._eliminar_guardada).pack(side="right", padx=4)

        # Lista de simulaciones guardadas
        frame_lista = ttk.Frame(padre, style="Panel.TFrame")
        frame_lista.grid(row=1, column=0, sticky="nsew", padx=(8, 4), pady=4)
        frame_lista.rowconfigure(0, weight=1)
        frame_lista.columnconfigure(0, weight=1)
        ttk.Label(frame_lista, text="Simulaciones guardadas:", style="Subtitulo.TLabel").pack(anchor="w", padx=4, pady=4)
        scroll_lista = ttk.Scrollbar(frame_lista, orient="vertical")
        self.lista_guardadas = tk.Listbox(frame_lista, font=FUENTE_PEQUENA, bg=PANEL_BG,
                                           fg=TEXT_DARK, selectbackground=GOLD,
                                           yscrollcommand=scroll_lista.set, width=34)
        scroll_lista.configure(command=self.lista_guardadas.yview)
        self.lista_guardadas.pack(side="left", fill="both", expand=True, padx=(4, 0))
        scroll_lista.pack(side="right", fill="y")

        ttk.Label(frame_lista, text="(Guarda simulaciones con el botón\n'💾 Guardar simulación')",
                  style="Panel.TLabel", font=FUENTE_PEQUENA, justify="center").pack(pady=6)

        # Gráfico de comparación
        marco_fig = ttk.Frame(padre, style="TFrame")
        marco_fig.grid(row=1, column=1, sticky="nsew", padx=(4, 8), pady=4)
        self.fig_comp = Figure(figsize=(6, 4.5), dpi=100, facecolor=BG)
        self.ax_comp = self.fig_comp.add_subplot(111)
        self.ax_comp.set_facecolor("#FFFDF7")
        self.ax_comp_y = self.ax_comp.twinx()
        self.ax_comp.set_xlabel("Días")
        self.ax_comp.set_ylabel("Stock de quinua (kg)", color=GOLD_DARK)
        self.ax_comp_y.set_ylabel("Procesamiento (kg/día)", color=GREEN_DARK)
        self.ax_comp.set_title("Comparación de simulaciones guardadas\n(— Stock  /  -- Procesamiento)")
        self.fig_comp.tight_layout()
        self.canvas_comp = FigureCanvasTkAgg(self.fig_comp, master=marco_fig)
        self.canvas_comp.get_tk_widget().pack(fill="both", expand=True)
        self.canvas_comp.draw()

    # ------------------------------------------------------------------
    # Dibujo del "juego": silo, medidor y engranaje
    # ------------------------------------------------------------------
    def _dibujar_juego_vacio(self):
        self.canvas_juego.delete("all")
        self._dibujar_silo(0, 1)
        self._dibujar_medidor(0, 1)
        self._dibujar_engranaje(0)
        self._etiquetas_juego(0, 0)

    def _dibujar_juego(self):
        c = self.canvas_juego
        c.delete("all")
        if self.sim is None:
            self._dibujar_silo(0, 1)
            self._dibujar_medidor(0, 1)
            self._dibujar_engranaje(0)
            self._etiquetas_juego(0, 0)
            return
        ratio_x = self.sim.x / self.sim.capacidad_silo if self.sim.capacidad_silo else 0
        ratio_y = self.sim.y / self.sim.capacidad_planta if self.sim.capacidad_planta else 0
        self._dibujar_silo(self.sim.x, self.sim.capacidad_silo)
        self._dibujar_medidor(self.sim.y, self.sim.capacidad_planta)
        # El engranaje gira más rápido cuanto mayor es el procesamiento
        angulo = (self.sim.t * (50 + ratio_y * 250)) % 360
        self._dibujar_engranaje(angulo)
        self._etiquetas_juego(self.sim.x, self.sim.y)

    def _dims_canvas(self):
        w = self.canvas_juego.winfo_width()
        h = self.canvas_juego.winfo_height()
        if w < 50:
            w = 560
        if h < 50:
            h = 380
        return w, h

    def _dibujar_silo(self, x_val, capacidad):
        c = self.canvas_juego
        w, h = self._dims_canvas()
        left = w * 0.10
        right = w * 0.32
        top = h * 0.14
        bottom = h * 0.86
        ratio = max(0.0, min(1.0, x_val / capacidad)) if capacidad else 0

        c.create_rectangle(left, top, right, bottom, fill=GRIS_VACIO, outline=BORDE, width=2)
        fill_top = bottom - (bottom - top) * ratio
        if ratio > 0:
            c.create_rectangle(left, fill_top, right, bottom, fill=GOLD, outline="")
        c.create_rectangle(left, top, right, bottom, outline=BORDE, width=2)

        c.create_text((left + right) / 2, top - 16, text="Stock de quinua",
                       font=FUENTE_SUBTITULO, fill=TEXT_DARK)
        c.create_text((left + right) / 2, bottom + 20, text=f"{x_val:,.0f} kg",
                       font=FUENTE_VALOR, fill=GOLD_DARK)
        c.create_text((left + right) / 2, bottom + 40, text=f"Capacidad del silo: {capacidad:,.0f} kg",
                       font=FUENTE_PEQUENA, fill=TEXT_DARK)

    def _dibujar_medidor(self, y_val, capacidad):
        c = self.canvas_juego
        w, h = self._dims_canvas()
        cx = w * 0.66
        cy = h * 0.52
        r = min(w, h) * 0.22
        ratio = max(0.0, min(1.0, y_val / capacidad)) if capacidad else 0

        # Zonas de color del velocímetro (rojo-amarillo-verde)
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=0, extent=60,
                     fill="#E7C1B8", outline="")
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=60, extent=60,
                     fill="#EFDDB0", outline="")
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=120, extent=60,
                     fill="#CBE0BE", outline="")
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=0, extent=180,
                     style="arc", outline=BORDE, width=2)

        angulo_grados = 180 - ratio * 180
        rad = math.radians(angulo_grados)
        nx = cx + (r * 0.88) * math.cos(rad)
        ny = cy - (r * 0.88) * math.sin(rad)
        c.create_line(cx, cy, nx, ny, fill=RED_DARK, width=4, capstyle="round")
        c.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill=TEXT_DARK, outline="")

        c.create_text(cx, cy - r - 22, text="Nivel de procesamiento",
                       font=FUENTE_SUBTITULO, fill=TEXT_DARK)
        c.create_text(cx, cy + 30, text=f"{y_val:,.0f} kg/día",
                       font=FUENTE_VALOR, fill=GREEN_DARK)
        c.create_text(cx, cy + 50, text=f"Capacidad de planta: {capacidad:,.0f} kg/día",
                       font=FUENTE_PEQUENA, fill=TEXT_DARK)

    def _dibujar_engranaje(self, angulo_grados):
        c = self.canvas_juego
        w, h = self._dims_canvas()
        cx = w * 0.66
        cy = h * 0.86
        r_out = min(w, h) * 0.075
        r_in = r_out * 0.62
        dientes = 8
        puntos = []
        for i in range(dientes * 2):
            ang = math.radians(angulo_grados + i * (360 / (dientes * 2)))
            r = r_out if i % 2 == 0 else r_in
            puntos.append(cx + r * math.cos(ang))
            puntos.append(cy + r * math.sin(ang))
        c.create_polygon(puntos, fill=GREEN, outline=GREEN_DARK, width=2, smooth=False)
        c.create_oval(cx - r_in * 0.45, cy - r_in * 0.45, cx + r_in * 0.45, cy + r_in * 0.45,
                      fill=BG, outline=GREEN_DARK, width=2)

    def _etiquetas_juego(self, x_val, y_val):
        c = self.canvas_juego
        w, h = self._dims_canvas()
        c.create_text(w * 0.5, h * 0.97,
                      text="El stock alimenta el procesamiento; procesar demasiado agota el stock.",
                      font=FUENTE_PEQUENA, fill=TEXT_DARK)
