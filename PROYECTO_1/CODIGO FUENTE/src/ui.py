# -*- coding: utf-8 -*-
"""
ui.py
-----
Interfaz gráfica de la Calculadora de Simulación, construida con
Tkinter + ttk, con gráficos embebidos con Matplotlib.

Pantalla principal -> botones -> cada botón abre el ejercicio
correspondiente dentro de la misma ventana (se cambia de "frame").
"""

import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import calculos as calc

# ------------------------------------------------------------------
# PALETA DE COLORES / ESTILO GENERAL — TEMA "VERDE CLARO"
# ------------------------------------------------------------------
COLOR_FONDO = "#eafbf1"        # verde menta muy claro (fondo general)
COLOR_FONDO2 = "#d3f3e0"       # verde menta un poco más marcado (bandas/degradado)
COLOR_PANEL = "#ffffff"        # blanco (tarjetas y paneles)
COLOR_PANEL_SUAVE = "#f0fdf6"  # verde-blanco muy suave (campos, tablas)
COLOR_ACENTO = "#16a34a"       # verde principal (botones, títulos)
COLOR_ACENTO2 = "#059669"      # verde esmeralda (acento secundario)
COLOR_ACENTO_OSCURO = "#0f5132"  # verde bosque (para textos sobre fondos claros)
COLOR_TEXTO = "#0f3d2e"        # verde muy oscuro, casi negro (texto principal)
COLOR_TEXTO_SUAVE = "#4b7d68"  # verde grisáceo (texto secundario)
COLOR_BORDE = "#bdeed2"        # borde suave verde
COLOR_OK = "#16a34a"
COLOR_ERROR = "#dc2626"
COLOR_BLANCO = "#ffffff"
FUENTE_TITULO = ("Segoe UI", 24, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 11)
FUENTE_NORMAL = ("Segoe UI", 10)
FUENTE_BOTON = ("Segoe UI", 11, "bold")

# 40 números pseudoaleatorios de ejemplo (tomados de la guía de la materia)
EJEMPLO_40 = [
    0.0449, 0.1733, 0.5746, 0.049, 0.8406, 0.8349, 0.92, 0.2564,
    0.6015, 0.6694, 0.3972, 0.7025, 0.1055, 0.1247, 0.1977, 0.0125,
    0.63, 0.2531, 0.8297, 0.6483, 0.6972, 0.9582, 0.9085, 0.8524,
    0.5514, 0.0316, 0.3587, 0.7041, 0.5915, 0.2523, 0.2545, 0.3044,
    0.0207, 0.1067, 0.3857, 0.1746, 0.3362, 0.1589, 0.3727, 0.4145,
]


def interpolar_color(color1, color2, t):
    """Interpola linealmente entre dos colores hexadecimales ('#rrggbb'),
    con t entre 0 y 1. Se usa para pintar degradados en Canvas."""
    c1 = tuple(int(color1[i:i + 2], 16) for i in (1, 3, 5))
    c2 = tuple(int(color2[i:i + 2], 16) for i in (1, 3, 5))
    mezcla = tuple(round(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
    return "#%02x%02x%02x" % mezcla


def estilizar_ttk(root):
    """Configura un tema claro (verde) coherente para todos los widgets ttk."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure("TFrame", background=COLOR_FONDO)
    style.configure("Panel.TFrame", background=COLOR_PANEL)

    style.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO,
                     font=FUENTE_NORMAL)
    style.configure("Panel.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXTO,
                     font=FUENTE_NORMAL)
    style.configure("Titulo.TLabel", background=COLOR_FONDO, foreground=COLOR_ACENTO_OSCURO,
                     font=FUENTE_TITULO)
    style.configure("Subtitulo.TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO_SUAVE,
                     font=FUENTE_SUBTITULO)
    style.configure("Resultado.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXTO,
                     font=("Consolas", 10))
    style.configure("Ok.TLabel", background=COLOR_PANEL, foreground=COLOR_OK,
                     font=("Segoe UI", 12, "bold"))
    style.configure("Error.TLabel", background=COLOR_PANEL, foreground=COLOR_ERROR,
                     font=("Segoe UI", 12, "bold"))

    style.configure("TButton", font=FUENTE_BOTON, padding=8)
    style.map("TButton",
              background=[("!disabled", COLOR_ACENTO), ("active", COLOR_ACENTO2)],
              foreground=[("!disabled", COLOR_BLANCO)])
    style.configure("TButton", background=COLOR_ACENTO, foreground=COLOR_BLANCO)

    style.configure("Volver.TButton", font=("Segoe UI", 9, "bold"))

    style.configure("TEntry", fieldbackground=COLOR_PANEL_SUAVE, foreground=COLOR_TEXTO,
                     insertcolor=COLOR_TEXTO, bordercolor=COLOR_BORDE)
    style.configure("TCombobox", fieldbackground=COLOR_PANEL_SUAVE, foreground=COLOR_TEXTO)
    style.map("TCombobox", fieldbackground=[("readonly", COLOR_PANEL_SUAVE)],
              foreground=[("readonly", COLOR_TEXTO)])

    style.configure("Treeview", background=COLOR_PANEL_SUAVE, fieldbackground=COLOR_PANEL_SUAVE,
                     foreground=COLOR_TEXTO, rowheight=24, font=("Consolas", 9))
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                     background=COLOR_ACENTO, foreground=COLOR_BLANCO)
    style.map("Treeview", background=[("selected", COLOR_ACENTO)],
              foreground=[("selected", COLOR_BLANCO)])

    style.configure("TNotebook", background=COLOR_FONDO, bordercolor=COLOR_BORDE)
    style.configure("TNotebook.Tab", background=COLOR_FONDO2, foreground=COLOR_TEXTO,
                     font=("Segoe UI", 10, "bold"), padding=(14, 8))
    style.map("TNotebook.Tab",
              background=[("selected", COLOR_ACENTO)],
              foreground=[("selected", COLOR_BLANCO)])

    style.configure("TScrollbar", background=COLOR_FONDO2, troughcolor=COLOR_FONDO,
                     bordercolor=COLOR_BORDE, arrowcolor=COLOR_ACENTO_OSCURO)

    return style


def parsear_datos(texto):
    """Convierte un texto libre (separado por comas, espacios o saltos de línea)
    en una lista de floats."""
    texto = texto.replace(",", " ").replace(";", " ")
    partes = texto.split()
    valores = []
    for p in partes:
        try:
            valores.append(float(p))
        except ValueError:
            continue
    return valores


# ============================================================
# VENTANA PRINCIPAL (CONTENEDOR DE PANTALLAS)
# ============================================================

class CalculadoraSimulacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculadora de Simulación - Proyecto 1")
        self.geometry("1150x720")
        self.minsize(980, 640)
        self.configure(bg=COLOR_FONDO)

        estilizar_ttk(self)

        # Guarda el último conjunto de números generados, para poder
        # reutilizarlo directamente en las pruebas estadísticas.
        self.ultimos_ri = None

        self.contenedor = ttk.Frame(self)
        self.contenedor.pack(fill="both", expand=True)

        self.frames = {}
        for F in (PantallaInicio, PantallaGenerador, PantallaCuadradosMedios,
                  PantallaPromedio, PantallaVarianza, PantallaChiCuadrada,
                  PantallaUniformidad, PantallaVariableTramos, PantallaRuleta,
                  PantallaKErlangExponencial, PantallaJuegoVida, PantallaLotkaVolterra):
            frame = F(self.contenedor, self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)

        self.mostrar(PantallaInicio)

    def mostrar(self, clase_pantalla):
        anterior = getattr(self, "_pantalla_actual", None)
        if anterior is not None and hasattr(anterior, "al_ocultar"):
            anterior.al_ocultar()
        frame = self.frames[clase_pantalla]
        frame.tkraise()
        self._pantalla_actual = frame
        if hasattr(frame, "al_mostrar"):
            frame.al_mostrar()


# ============================================================
# BASE COMÚN PARA LAS PANTALLAS DE EJERCICIO (con botón "Volver")
# ============================================================

class PantallaBase(ttk.Frame):
    titulo_pantalla = "Ejercicio"

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app

        barra = ttk.Frame(self, style="TFrame")
        barra.pack(fill="x", padx=20, pady=(16, 4))

        btn_volver = ttk.Button(barra, text="←  Menú principal", style="Volver.TButton",
                                 command=lambda: app.mostrar(PantallaInicio))
        btn_volver.pack(side="left")

        ttk.Label(barra, text=self.titulo_pantalla, style="Titulo.TLabel").pack(side="left", padx=20)

    def guardar_ultimos_ri(self, lista_ri):
        self.app.ultimos_ri = list(lista_ri)


# ============================================================
# PANTALLA DE INICIO (MENÚ CON BOTONES)
# ============================================================

class PantallaInicio(ttk.Frame):
    # (emoji, título, descripción corta, clase de pantalla)
    TARJETAS = [
        ("🔢", "Generación de Números\nPseudoaleatorios",
         "Congruencial mixto, multiplicativo y aditivo", None),
        ("🧮", "Método de\nCuadrados Medios",
         "Algoritmo de von Neumann, paso a paso", None),
        ("📊", "Prueba de\nPromedio",
         "Contrasta la media de los ri contra 0.5", None),
        ("📈", "Prueba de\nVarianza",
         "Contrasta la varianza contra 1/12", None),
        ("✅", "Prueba\nChi-Cuadrada",
         "Bondad de ajuste a la distribución uniforme", None),
        ("📐", "Prueba de\nUniformidad (K-S)",
         "Prueba de Kolmogorov-Smirnov", None),
        ("🎯", "Variable Aleatoria\npor Tramos",
         "Transformada inversa definida por tramos", None),
        ("🎰", "Monte Carlo:\nRuleta",
         "Simulación de juegos de azar (ruleta americana)", None),
        ("📉", "K-Erlang y\nExponencial",
         "Generación de variables vía GAMMAINV", None),
        ("🧬", "Juego de la Vida",
         "Autómata celular 100% jugable", None),
        ("💵", "Lotka-Volterra",
         "Modelo económico: dólares vs presión cambiaria (Bolivia)", None),
    ]

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app

        # Se asocian las clases de pantalla aquí (ya están definidas en el módulo).
        clases = [PantallaGenerador, PantallaCuadradosMedios, PantallaPromedio,
                  PantallaVarianza, PantallaChiCuadrada, PantallaUniformidad,
                  PantallaVariableTramos, PantallaRuleta, PantallaKErlangExponencial,
                  PantallaJuegoVida, PantallaLotkaVolterra]
        self.tarjetas_info = [(e, t, d, c) for (e, t, d, _), c in zip(self.TARJETAS, clases)]

        # ---------------- Encabezado con degradado decorativo ----------------
        self.header = tk.Canvas(self, height=178, highlightthickness=0, bd=0, bg=COLOR_ACENTO)
        self.header.pack(fill="x", side="top")
        self.header.bind("<Configure>", self._dibujar_encabezado)

        # ---------------- Contenedor con scroll (por si la ventana es pequeña) ----------------
        marco_scroll = ttk.Frame(self, style="TFrame")
        marco_scroll.pack(fill="both", expand=True)

        self.lienzo_scroll = tk.Canvas(marco_scroll, bg=COLOR_FONDO, highlightthickness=0)
        barra_scroll = ttk.Scrollbar(marco_scroll, orient="vertical", command=self.lienzo_scroll.yview)
        self.lienzo_scroll.configure(yscrollcommand=barra_scroll.set)
        self.lienzo_scroll.pack(side="left", fill="both", expand=True)
        barra_scroll.pack(side="right", fill="y")

        self.contenedor = ttk.Frame(self.lienzo_scroll, style="TFrame")
        self._id_ventana = self.lienzo_scroll.create_window((0, 0), window=self.contenedor, anchor="n")

        self.contenedor.bind("<Configure>", lambda e: self.lienzo_scroll.configure(
            scrollregion=self.lienzo_scroll.bbox("all")))
        self.lienzo_scroll.bind("<Configure>", self._centrar_contenido)
        self.lienzo_scroll.bind_all("<MouseWheel>", self._rueda_mouse)
        self.lienzo_scroll.bind_all("<Button-4>", lambda e: self.lienzo_scroll.yview_scroll(-2, "units"))
        self.lienzo_scroll.bind_all("<Button-5>", lambda e: self.lienzo_scroll.yview_scroll(2, "units"))

        ttk.Label(self.contenedor, text="🗂️  Elige un módulo para comenzar",
                  font=("Segoe UI", 14, "bold"), background=COLOR_FONDO,
                  foreground=COLOR_ACENTO_OSCURO).grid(row=0, column=0, columnspan=4,
                                                        pady=(22, 4), sticky="w", padx=6)
        ttk.Label(self.contenedor,
                  text="Cada tarjeta abre un ejercicio distinto: generación de números, pruebas "
                       "estadísticas, autómatas y modelos de simulación.",
                  style="Subtitulo.TLabel").grid(row=1, column=0, columnspan=4,
                                                  pady=(0, 18), sticky="w", padx=6)

        columnas = 4
        for col in range(columnas):
            self.contenedor.columnconfigure(col, weight=1, uniform="tarjetas")

        for idx, (emoji, titulo, descripcion, clase) in enumerate(self.tarjetas_info):
            fila, col = divmod(idx, columnas)
            tarjeta = self._crear_tarjeta(self.contenedor, emoji, titulo, descripcion, clase)
            tarjeta.grid(row=2 + fila, column=col, padx=12, pady=12, sticky="nsew")

        ultima_fila = 2 + (len(self.tarjetas_info) - 1) // columnas
        ttk.Label(self.contenedor,
                  text=f"🌱  {len(self.tarjetas_info)} módulos interactivos   ·   "
                       "Universidad · Materia de Simulación · 2026",
                  style="Subtitulo.TLabel").grid(row=ultima_fila + 1, column=0, columnspan=4,
                                                  pady=(18, 24))

    # -------------------- Encabezado --------------------

    def _dibujar_encabezado(self, event=None):
        c = self.header
        c.delete("all")
        ancho = c.winfo_width() or 1150
        alto = int(c["height"])

        # Degradado vertical de verde esmeralda a verde más claro
        pasos = 50
        for i in range(pasos):
            t = i / (pasos - 1)
            color = interpolar_color(COLOR_ACENTO2, COLOR_ACENTO, t)
            y0 = int(alto * i / pasos)
            y1 = int(alto * (i + 1) / pasos) + 1
            c.create_rectangle(0, y0, ancho, y1, fill=color, outline=color)

        # Círculos decorativos (burbujas) — puramente estéticos
        burbujas = [(0.05, 0.25, 46), (0.10, 0.75, 26), (0.90, 0.20, 60),
                    (0.95, 0.80, 30), (0.55, 0.85, 18), (0.30, 0.15, 20),
                    (0.75, 0.55, 16)]
        for fx, fy, r in burbujas:
            cx, cy = ancho * fx, alto * fy
            c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=COLOR_BLANCO, width=2)

        c.create_text(36, alto * 0.38, anchor="w", text="🌿  Calculadora de Simulación",
                       font=("Segoe UI", 26, "bold"), fill=COLOR_BLANCO)
        c.create_text(38, alto * 0.62, anchor="w",
                       text="Números pseudoaleatorios · pruebas estadísticas · autómatas · modelos de simulación",
                       font=("Segoe UI", 12), fill="#eafdf3")

    def _centrar_contenido(self, event):
        ancho_disponible = event.width
        self.lienzo_scroll.itemconfigure(self._id_ventana, width=ancho_disponible)

    def _rueda_mouse(self, event):
        self.lienzo_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # -------------------- Tarjetas --------------------

    def _crear_tarjeta(self, parent, emoji, titulo, descripcion, clase):
        tarjeta = tk.Frame(parent, bg=COLOR_PANEL, highlightbackground=COLOR_BORDE,
                            highlightcolor=COLOR_BORDE, highlightthickness=2, bd=0,
                            cursor="hand2", width=230, height=192)
        tarjeta.grid_propagate(False)
        tarjeta.pack_propagate(False)

        icono = tk.Label(tarjeta, text=emoji, font=("Segoe UI", 30), bg=COLOR_PANEL,
                          fg=COLOR_ACENTO)
        icono.pack(pady=(16, 2))

        lbl_titulo = tk.Label(tarjeta, text=titulo, font=("Segoe UI", 11, "bold"),
                               bg=COLOR_PANEL, fg=COLOR_TEXTO, wraplength=200, justify="center")
        lbl_titulo.pack(padx=12)

        lbl_desc = tk.Label(tarjeta, text=descripcion, font=("Segoe UI", 9),
                             bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE, wraplength=195, justify="center")
        lbl_desc.pack(padx=12, pady=(4, 8), fill="x", expand=True)

        lbl_cta = tk.Label(tarjeta, text="Abrir ejercicio   ➜", font=("Segoe UI", 9, "bold"),
                            bg=COLOR_PANEL, fg=COLOR_ACENTO2)
        lbl_cta.pack(pady=(0, 14))

        widgets = [tarjeta, icono, lbl_titulo, lbl_desc, lbl_cta]

        def _entrar(_event=None):
            tarjeta.configure(bg=COLOR_FONDO2, highlightbackground=COLOR_ACENTO)
            for w in widgets:
                if w is not tarjeta:
                    w.configure(bg=COLOR_FONDO2)
            lbl_cta.configure(fg=COLOR_ACENTO)
            icono.configure(fg=COLOR_ACENTO2)

        def _salir(_event=None):
            tarjeta.configure(bg=COLOR_PANEL, highlightbackground=COLOR_BORDE)
            for w in widgets:
                if w is not tarjeta:
                    w.configure(bg=COLOR_PANEL)
            lbl_cta.configure(fg=COLOR_ACENTO2)
            icono.configure(fg=COLOR_ACENTO)

        def _clic(_event=None):
            self.app.mostrar(clase)

        for w in widgets:
            w.bind("<Enter>", _entrar)
            w.bind("<Leave>", _salir)
            w.bind("<Button-1>", _clic)

        return tarjeta


# ============================================================
# 1) GENERACIÓN DE NÚMEROS PSEUDOALEATORIOS
# ============================================================

class PantallaGenerador(PantallaBase):
    titulo_pantalla = "🔢 Generación de Números Pseudoaleatorios"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        panel = ttk.Frame(self, style="Panel.TFrame")
        panel.pack(fill="x", padx=20, pady=10)

        ttk.Label(panel, text="Método:", style="Panel.TLabel").grid(row=0, column=0, padx=8, pady=10, sticky="w")
        self.metodo = tk.StringVar(value="mixto")
        combo = ttk.Combobox(panel, textvariable=self.metodo, state="readonly", width=28,
                              values=["mixto", "multiplicativo", "aditivo"])
        combo.grid(row=0, column=1, padx=8, pady=10)
        combo.bind("<<ComboboxSelected>>", lambda e: self._actualizar_campos())

        self.entradas = {}
        campos = [("x0", "Semilla X0"), ("a", "Multiplicador a"), ("c", "Incremento c"),
                  ("m", "Módulo m"), ("n", "Cantidad de números n")]
        self.frame_campos = ttk.Frame(panel, style="Panel.TFrame")
        self.frame_campos.grid(row=0, column=2, columnspan=6, padx=8)
        self._crear_campos(campos)

        ttk.Button(panel, text="Generar", command=self._generar).grid(row=0, column=8, padx=14)

        # Tabla de resultados
        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        self.tabla = ttk.Treeview(cuerpo, columns=("i", "xant", "xact", "ri"), show="headings")
        for col, txt, w in [("i", "i", 50), ("xant", "X(i-1)", 100),
                             ("xact", "X(i)", 100), ("ri", "ri", 100)]:
            self.tabla.heading(col, text=txt)
            self.tabla.column(col, width=w, anchor="center")
        self.tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.fig = Figure(figsize=(4.5, 4), dpi=100, facecolor=COLOR_PANEL)
        self.canvas = FigureCanvasTkAgg(self.fig, master=cuerpo)
        self.canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew")

    def _crear_campos(self, campos):
        for w in self.frame_campos.winfo_children():
            w.destroy()
        self.entradas = {}
        for i, (key, label) in enumerate(campos):
            ttk.Label(self.frame_campos, text=label, style="Panel.TLabel").grid(row=0, column=2 * i, padx=(6, 2))
            var = tk.StringVar()
            e = ttk.Entry(self.frame_campos, textvariable=var, width=8)
            e.grid(row=0, column=2 * i + 1, padx=(0, 8))
            self.entradas[key] = var

        valores_defecto = {"x0": "7", "a": "17", "c": "43", "m": "100", "n": "20"}
        for k, v in valores_defecto.items():
            if k in self.entradas:
                self.entradas[k].set(v)

    def _actualizar_campos(self):
        metodo = self.metodo.get()
        if metodo == "mixto":
            campos = [("x0", "Semilla X0"), ("a", "Multiplicador a"), ("c", "Incremento c"),
                      ("m", "Módulo m"), ("n", "Cantidad n")]
        elif metodo == "multiplicativo":
            campos = [("x0", "Semilla X0"), ("a", "Multiplicador a"),
                      ("m", "Módulo m"), ("n", "Cantidad n")]
        else:  # aditivo
            campos = [("x0", "Semilla X0"), ("x1", "Semilla X1"),
                      ("m", "Módulo m"), ("n", "Cantidad n")]
        self._crear_campos(campos)

    def _generar(self):
        try:
            metodo = self.metodo.get()
            n = int(self.entradas["n"].get())
            m = int(self.entradas["m"].get())

            if metodo == "mixto":
                x0 = int(self.entradas["x0"].get())
                a = int(self.entradas["a"].get())
                c = int(self.entradas["c"].get())
                filas = calc.congruencial_mixto(x0, a, c, m, n)
            elif metodo == "multiplicativo":
                x0 = int(self.entradas["x0"].get())
                a = int(self.entradas["a"].get())
                filas = calc.congruencial_multiplicativo(x0, a, m, n)
            else:
                x0 = int(self.entradas["x0"].get())
                x1 = int(self.entradas["x1"].get())
                filas = calc.congruencial_aditivo([x0, x1], m, n)
        except (ValueError, KeyError):
            messagebox.showerror("Datos inválidos", "Revisa que todos los campos sean números enteros válidos.")
            return
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        self.tabla.delete(*self.tabla.get_children())
        ri_lista = []
        for f in filas:
            xant = f.get("x_anterior", "-")
            self.tabla.insert("", "end", values=(f["i"], xant, f["x_actual"], f"{f['ri']:.4f}"))
            ri_lista.append(f["ri"])

        self.guardar_ultimos_ri(ri_lista)
        self._graficar(ri_lista)

    def _graficar(self, ri_lista):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        ax.scatter(range(1, len(ri_lista) + 1), ri_lista, color=COLOR_ACENTO, s=22)
        ax.set_title("ri generados", color=COLOR_TEXTO, fontsize=10)
        ax.set_xlabel("i", color=COLOR_TEXTO_SUAVE)
        ax.set_ylabel("ri", color=COLOR_TEXTO_SUAVE)
        ax.set_ylim(0, 1)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig.tight_layout()
        self.canvas.draw()


# ============================================================
# 2) MÉTODO DE CUADRADOS MEDIOS
# ============================================================

class PantallaCuadradosMedios(PantallaBase):
    titulo_pantalla = "🧮 Método de Cuadrados Medios"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        panel = ttk.Frame(self, style="Panel.TFrame")
        panel.pack(fill="x", padx=20, pady=10)

        ttk.Label(panel, text="Semilla X0 (4 cifras):", style="Panel.TLabel").grid(row=0, column=0, padx=8, pady=10)
        self.var_semilla = tk.StringVar(value="5735")
        ttk.Entry(panel, textvariable=self.var_semilla, width=10).grid(row=0, column=1, padx=8)

        ttk.Label(panel, text="Cantidad de términos:", style="Panel.TLabel").grid(row=0, column=2, padx=8)
        self.var_cantidad = tk.StringVar(value="10")
        ttk.Entry(panel, textvariable=self.var_cantidad, width=8).grid(row=0, column=3, padx=8)

        ttk.Label(panel, text="Dígitos:", style="Panel.TLabel").grid(row=0, column=4, padx=8)
        self.var_digitos = tk.StringVar(value="4")
        ttk.Combobox(panel, textvariable=self.var_digitos, values=["2", "3", "4", "5"],
                     width=4, state="readonly").grid(row=0, column=5, padx=8)

        ttk.Button(panel, text="Generar", command=self._generar).grid(row=0, column=6, padx=14)

        self.lbl_aviso = ttk.Label(self, text="", style="Panel.TLabel")
        self.lbl_aviso.pack(fill="x", padx=20)

        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)

        columnas = ("i", "xant", "cuadrado", "centrales", "xact", "ri")
        self.tabla = ttk.Treeview(cuerpo, columns=columnas, show="headings")
        titulos = {"i": "i", "xant": "X(i-1)", "cuadrado": "X(i-1)²",
                   "centrales": "Cifras centrales", "xact": "X(i)", "ri": "ri"}
        for col in columnas:
            self.tabla.heading(col, text=titulos[col])
            self.tabla.column(col, width=120, anchor="center")
        self.tabla.pack(fill="both", expand=True)

    def _generar(self):
        try:
            semilla = int(self.var_semilla.get())
            cantidad = int(self.var_cantidad.get())
            digitos = int(self.var_digitos.get())
            filas, degenerado = calc.cuadrados_medios(semilla, cantidad, digitos)
        except ValueError as e:
            messagebox.showerror("Datos inválidos", str(e))
            return

        self.tabla.delete(*self.tabla.get_children())
        ri_lista = []
        for f in filas:
            self.tabla.insert("", "end", values=(f["i"], f["x_anterior"], f["cuadrado"],
                                                  f["centrales"], f["x_actual"], f"{f['ri']:.4f}"))
            ri_lista.append(f["ri"])

        self.guardar_ultimos_ri(ri_lista)

        if degenerado:
            self.lbl_aviso.configure(
                text="⚠ El generador degeneró a 0 antes de completar la cantidad pedida "
                     "(problema clásico del método de cuadrados medios). Prueba con otra semilla.",
                foreground=COLOR_ERROR)
        else:
            self.lbl_aviso.configure(text="Secuencia generada correctamente.", foreground=COLOR_OK)


# ============================================================
# WIDGET REUTILIZABLE: ENTRADA DE DATOS PARA LAS PRUEBAS
# ============================================================

class EntradaDatos(ttk.Frame):
    """Caja de texto + botones de ayuda para ingresar la muestra de ri
    en las pantallas de pruebas estadísticas."""

    def __init__(self, parent, app, on_cargar_ultimos=None):
        super().__init__(parent, style="Panel.TFrame")
        self.app = app

        ttk.Label(self, text="Números ri (separados por coma, espacio o salto de línea):",
                  style="Panel.TLabel").grid(row=0, column=0, columnspan=3, sticky="w", padx=8, pady=(8, 2))

        self.texto = tk.Text(self, height=5, width=70, bg=COLOR_PANEL_SUAVE, fg=COLOR_TEXTO,
                              insertbackground=COLOR_TEXTO, relief="flat")
        self.texto.grid(row=1, column=0, columnspan=3, padx=8, pady=4, sticky="we")

        ttk.Button(self, text="Usar últimos generados",
                   command=self._usar_ultimos).grid(row=2, column=0, padx=8, pady=6, sticky="w")
        ttk.Button(self, text="Cargar ejemplo de la guía (40 números)",
                   command=self._cargar_ejemplo).grid(row=2, column=1, padx=8, pady=6, sticky="w")

    def _usar_ultimos(self):
        if not self.app.ultimos_ri:
            messagebox.showinfo("Sin datos", "Todavía no generaste números en las pantallas "
                                              "de Generación o Cuadrados Medios.")
            return
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", ", ".join(f"{v:.4f}" for v in self.app.ultimos_ri))

    def _cargar_ejemplo(self):
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", ", ".join(f"{v:.4f}" for v in EJEMPLO_40))

    def obtener_datos(self):
        return parsear_datos(self.texto.get("1.0", "end"))


def selector_alpha(parent, valor_defecto="0.05"):
    ttk.Label(parent, text="Nivel de significancia α:", style="Panel.TLabel").grid(
        row=0, column=0, padx=8, pady=8, sticky="w")
    var = tk.StringVar(value=valor_defecto)
    combo = ttk.Combobox(parent, textvariable=var, values=["0.10", "0.05", "0.01"],
                          state="readonly", width=8)
    combo.grid(row=0, column=1, padx=8, pady=8, sticky="w")
    return var


# ============================================================
# 3) PRUEBA DE PROMEDIO
# ============================================================

class PantallaPromedio(PantallaBase):
    titulo_pantalla = "📊 Prueba de Promedio"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        self.entrada = EntradaDatos(self, app)
        self.entrada.pack(fill="x", padx=20, pady=10)

        controles = ttk.Frame(self, style="Panel.TFrame")
        controles.pack(fill="x", padx=20)
        self.var_alpha = selector_alpha(controles)
        ttk.Button(controles, text="Calcular", command=self._calcular).grid(row=0, column=2, padx=14)

        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)

        self.panel_resultado = ttk.Frame(cuerpo, style="Panel.TFrame")
        self.panel_resultado.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.lbl_resultado = ttk.Label(self.panel_resultado, text="", style="Resultado.TLabel",
                                        justify="left")
        self.lbl_resultado.pack(anchor="w", padx=14, pady=14)
        self.lbl_conclusion = ttk.Label(self.panel_resultado, text="", style="Ok.TLabel")
        self.lbl_conclusion.pack(anchor="w", padx=14, pady=(0, 14))

        self.fig = Figure(figsize=(4.5, 3.5), dpi=100, facecolor=COLOR_PANEL)
        self.canvas = FigureCanvasTkAgg(self.fig, master=cuerpo)
        self.canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew")

    def _calcular(self):
        datos = self.entrada.obtener_datos()
        if len(datos) < 2:
            messagebox.showwarning("Datos insuficientes", "Ingresa al menos 2 números ri.")
            return
        alpha = float(self.var_alpha.get())
        res = calc.prueba_promedio(datos, alpha)

        texto = (
            f"H0: μr = 0.5      H1: μr ≠ 0.5\n"
            f"n           = {res['n']}\n"
            f"r̄ (media)  = {res['r_barra']:.5f}\n"
            f"Z0          = {res['z0']:.4f}\n"
            f"Z crítico   = ±{res['z_critico']:.4f}   (α = {res['alpha']})\n"
            f"Límites r̄   = [{res['li']:.4f} , {res['ls']:.4f}]"
        )
        self.lbl_resultado.configure(text=texto)

        if res["acepta_h0"]:
            self.lbl_conclusion.configure(
                text="✔ No se rechaza H0: el promedio es aceptable (0.5).", style="Ok.TLabel")
        else:
            self.lbl_conclusion.configure(
                text="✘ Se rechaza H0: el promedio NO es aceptable.", style="Error.TLabel")

        self._graficar(res)

    def _graficar(self, res):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        ax.axvspan(res["li"], res["ls"], color=COLOR_ACENTO, alpha=0.25, label="Región de aceptación")
        ax.axvline(0.5, color=COLOR_TEXTO_SUAVE, linestyle="--", linewidth=1, label="μ esperada = 0.5")
        color_punto = COLOR_OK if res["acepta_h0"] else COLOR_ERROR
        ax.scatter([res["r_barra"]], [0], color=color_punto, s=90, zorder=5, label="r̄ obtenida")
        ax.set_yticks([])
        ax.set_xlim(min(0, res["li"] - 0.05), max(1, res["ls"] + 0.05))
        ax.set_title("Prueba de Promedio", color=COLOR_TEXTO, fontsize=10)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        ax.legend(fontsize=7, facecolor=COLOR_PANEL, labelcolor=COLOR_TEXTO, loc="upper right")
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig.tight_layout()
        self.canvas.draw()


# ============================================================
# 4) PRUEBA DE VARIANZA
# ============================================================

class PantallaVarianza(PantallaBase):
    titulo_pantalla = "📈 Prueba de Varianza"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        self.entrada = EntradaDatos(self, app)
        self.entrada.pack(fill="x", padx=20, pady=10)

        controles = ttk.Frame(self, style="Panel.TFrame")
        controles.pack(fill="x", padx=20)
        self.var_alpha = selector_alpha(controles)
        ttk.Button(controles, text="Calcular", command=self._calcular).grid(row=0, column=2, padx=14)

        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)

        self.panel_resultado = ttk.Frame(cuerpo, style="Panel.TFrame")
        self.panel_resultado.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.lbl_resultado = ttk.Label(self.panel_resultado, text="", style="Resultado.TLabel",
                                        justify="left")
        self.lbl_resultado.pack(anchor="w", padx=14, pady=14)
        self.lbl_conclusion = ttk.Label(self.panel_resultado, text="", style="Ok.TLabel")
        self.lbl_conclusion.pack(anchor="w", padx=14, pady=(0, 14))

        self.fig = Figure(figsize=(4.5, 3.5), dpi=100, facecolor=COLOR_PANEL)
        self.canvas = FigureCanvasTkAgg(self.fig, master=cuerpo)
        self.canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew")

    def _calcular(self):
        datos = self.entrada.obtener_datos()
        if len(datos) < 2:
            messagebox.showwarning("Datos insuficientes", "Ingresa al menos 2 números ri.")
            return
        alpha = float(self.var_alpha.get())
        res = calc.prueba_varianza(datos, alpha)

        texto = (
            f"H0: σ²r = 1/12      H1: σ²r ≠ 1/12\n"
            f"n            = {res['n']}     gl = {res['gl']}\n"
            f"r̄            = {res['r_barra']:.5f}\n"
            f"V(r)         = {res['v_r']:.8f}\n"
            f"χ²(α/2,gl)   = {res['chi2_ls']:.4f}  ->  LS = {res['ls']:.8f}\n"
            f"χ²(1-α/2,gl) = {res['chi2_li']:.4f}  ->  LI = {res['li']:.8f}\n"
            f"1/12 (ref.)  = {1/12:.8f}"
        )
        self.lbl_resultado.configure(text=texto)

        if res["acepta_h0"]:
            self.lbl_conclusion.configure(
                text="✔ No se rechaza H0: la varianza es aceptable (≈1/12).", style="Ok.TLabel")
        else:
            self.lbl_conclusion.configure(
                text="✘ Se rechaza H0: la varianza NO es aceptable.", style="Error.TLabel")

        self._graficar(res)

    def _graficar(self, res):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        ax.axvspan(res["li"], res["ls"], color=COLOR_ACENTO, alpha=0.25, label="Región de aceptación")
        ax.axvline(1 / 12, color=COLOR_TEXTO_SUAVE, linestyle="--", linewidth=1, label="1/12 esperado")
        color_punto = COLOR_OK if res["acepta_h0"] else COLOR_ERROR
        ax.scatter([res["v_r"]], [0], color=color_punto, s=90, zorder=5, label="V(r) obtenida")
        ax.set_yticks([])
        margen = max(res["ls"] - res["li"], 0.02) * 0.6
        ax.set_xlim(res["li"] - margen, res["ls"] + margen)
        ax.set_title("Prueba de Varianza", color=COLOR_TEXTO, fontsize=10)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        ax.legend(fontsize=7, facecolor=COLOR_PANEL, labelcolor=COLOR_TEXTO, loc="upper right")
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig.tight_layout()
        self.canvas.draw()


# ============================================================
# 5) PRUEBA CHI-CUADRADA
# ============================================================

class PantallaChiCuadrada(PantallaBase):
    titulo_pantalla = "✅ Prueba Chi-Cuadrada de Uniformidad"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        self.entrada = EntradaDatos(self, app)
        self.entrada.pack(fill="x", padx=20, pady=10)

        controles = ttk.Frame(self, style="Panel.TFrame")
        controles.pack(fill="x", padx=20)
        self.var_alpha = selector_alpha(controles)

        ttk.Label(controles, text="Intervalos m (vacío = √n):", style="Panel.TLabel").grid(
            row=0, column=2, padx=8, sticky="w")
        self.var_m = tk.StringVar(value="")
        ttk.Entry(controles, textvariable=self.var_m, width=6).grid(row=0, column=3, padx=8)

        ttk.Button(controles, text="Calcular", command=self._calcular).grid(row=0, column=4, padx=14)

        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        self.tabla = ttk.Treeview(cuerpo, columns=("intervalo", "oi", "ei", "aporte"), show="headings")
        for col, txt, w in [("intervalo", "Intervalo", 130), ("oi", "Oi", 60),
                             ("ei", "Ei", 60), ("aporte", "(Oi-Ei)²/Ei", 110)]:
            self.tabla.heading(col, text=txt)
            self.tabla.column(col, width=w, anchor="center")
        self.tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        panel_der = ttk.Frame(cuerpo, style="TFrame")
        panel_der.grid(row=0, column=1, sticky="nsew")
        panel_der.rowconfigure(1, weight=1)

        self.panel_resultado = ttk.Frame(panel_der, style="Panel.TFrame")
        self.panel_resultado.pack(fill="x")
        self.lbl_resultado = ttk.Label(self.panel_resultado, text="", style="Resultado.TLabel", justify="left")
        self.lbl_resultado.pack(anchor="w", padx=14, pady=10)
        self.lbl_conclusion = ttk.Label(self.panel_resultado, text="", style="Ok.TLabel")
        self.lbl_conclusion.pack(anchor="w", padx=14, pady=(0, 10))

        self.fig = Figure(figsize=(4.5, 3.2), dpi=100, facecolor=COLOR_PANEL)
        self.canvas = FigureCanvasTkAgg(self.fig, master=panel_der)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=(10, 0))

    def _calcular(self):
        datos = self.entrada.obtener_datos()
        if len(datos) < 2:
            messagebox.showwarning("Datos insuficientes", "Ingresa al menos 2 números ri.")
            return
        alpha = float(self.var_alpha.get())
        m_texto = self.var_m.get().strip()
        m = int(m_texto) if m_texto else None

        try:
            res = calc.prueba_chi_cuadrada(datos, m=m, alpha=alpha)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        self.tabla.delete(*self.tabla.get_children())
        for f in res["filas"]:
            self.tabla.insert("", "end", values=(f["intervalo"], f["oi"], f"{f['ei']:.2f}", f"{f['aporte']:.4f}"))

        texto = (
            f"H0: ri ~ Uniforme(0,1)     H1: no lo es\n"
            f"n = {res['n']}   m (intervalos) = {res['m']}   gl = {res['gl']}\n"
            f"χ²0          = {res['chi2_0']:.4f}\n"
            f"χ² crítico   = {res['chi2_critico']:.4f}   (α = {res['alpha']})"
        )
        self.lbl_resultado.configure(text=texto)

        if res["acepta_h0"]:
            self.lbl_conclusion.configure(
                text="✔ No se rechaza H0: los datos pueden considerarse uniformes.", style="Ok.TLabel")
        else:
            self.lbl_conclusion.configure(
                text="✘ Se rechaza H0: los datos NO parecen uniformes.", style="Error.TLabel")

        self._graficar(res)

    def _graficar(self, res):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        etiquetas = [f["intervalo"] for f in res["filas"]]
        oi = [f["oi"] for f in res["filas"]]
        ei = res["filas"][0]["ei"] if res["filas"] else 0
        x = range(len(oi))
        ax.bar(x, oi, color=COLOR_ACENTO, label="Oi (observado)")
        ax.axhline(ei, color=COLOR_ERROR, linestyle="--", linewidth=1.2, label="Ei (esperado)")
        ax.set_xticks(list(x))
        ax.set_xticklabels([str(i + 1) for i in x], color=COLOR_TEXTO_SUAVE, fontsize=7)
        ax.set_title("Frecuencias observadas vs esperadas", color=COLOR_TEXTO, fontsize=10)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        ax.legend(fontsize=7, facecolor=COLOR_PANEL, labelcolor=COLOR_TEXTO)
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig.tight_layout()
        self.canvas.draw()


# ============================================================
# 6) PRUEBA DE UNIFORMIDAD (KOLMOGOROV-SMIRNOV)
# ============================================================

class PantallaUniformidad(PantallaBase):
    titulo_pantalla = "📐 Prueba de Uniformidad (Kolmogorov-Smirnov)"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        self.entrada = EntradaDatos(self, app)
        self.entrada.pack(fill="x", padx=20, pady=10)

        controles = ttk.Frame(self, style="Panel.TFrame")
        controles.pack(fill="x", padx=20)
        self.var_alpha = selector_alpha(controles)
        ttk.Button(controles, text="Calcular", command=self._calcular).grid(row=0, column=2, padx=14)

        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        panel_izq = ttk.Frame(cuerpo, style="TFrame")
        panel_izq.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.panel_resultado = ttk.Frame(panel_izq, style="Panel.TFrame")
        self.panel_resultado.pack(fill="x")
        self.lbl_resultado = ttk.Label(self.panel_resultado, text="", style="Resultado.TLabel", justify="left")
        self.lbl_resultado.pack(anchor="w", padx=14, pady=10)
        self.lbl_conclusion = ttk.Label(self.panel_resultado, text="", style="Ok.TLabel")
        self.lbl_conclusion.pack(anchor="w", padx=14, pady=(0, 10))

        self.tabla = ttk.Treeview(panel_izq, columns=("i", "ri", "fo", "dif"), show="headings", height=10)
        for col, txt, w in [("i", "i", 40), ("ri", "ri", 80), ("fo", "Fo(ri)", 80), ("dif", "|Fo-ri|", 90)]:
            self.tabla.heading(col, text=txt)
            self.tabla.column(col, width=w, anchor="center")
        self.tabla.pack(fill="both", expand=True, pady=(10, 0))

        self.fig = Figure(figsize=(4.5, 4), dpi=100, facecolor=COLOR_PANEL)
        self.canvas = FigureCanvasTkAgg(self.fig, master=cuerpo)
        self.canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew")

    def _calcular(self):
        datos = self.entrada.obtener_datos()
        if len(datos) < 2:
            messagebox.showwarning("Datos insuficientes", "Ingresa al menos 2 números ri.")
            return
        alpha = float(self.var_alpha.get())
        res = calc.prueba_uniformidad_ks(datos, alpha)

        self.tabla.delete(*self.tabla.get_children())
        for f in res["filas"]:
            self.tabla.insert("", "end", values=(f["i"], f"{f['ri']:.4f}", f"{f['fo']:.4f}", f"{f['diferencia']:.4f}"))

        texto = (
            f"H0: ri ~ Uniforme(0,1)     H1: no lo es\n"
            f"n           = {res['n']}\n"
            f"D máximo    = {res['d_max']:.4f}\n"
            f"D crítico   = {res['d_critico']:.4f}   (α = {res['alpha']})"
        )
        self.lbl_resultado.configure(text=texto)

        if res["acepta_h0"]:
            self.lbl_conclusion.configure(
                text="✔ No se rechaza H0: los datos pueden considerarse uniformes.", style="Ok.TLabel")
        else:
            self.lbl_conclusion.configure(
                text="✘ Se rechaza H0: los datos NO parecen uniformes.", style="Error.TLabel")

        self._graficar(res)

    def _graficar(self, res):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        ris = [f["ri"] for f in res["filas"]]
        fos = [f["fo"] for f in res["filas"]]
        ax.step(ris, fos, where="post", color=COLOR_ACENTO, label="Fo(ri) observada")
        ax.plot([0, 1], [0, 1], color=COLOR_TEXTO_SUAVE, linestyle="--", label="F(ri) = ri (teórica)")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_title("Kolmogorov-Smirnov", color=COLOR_TEXTO, fontsize=10)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        ax.legend(fontsize=7, facecolor=COLOR_PANEL, labelcolor=COLOR_TEXTO, loc="upper left")
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig.tight_layout()
        self.canvas.draw()


# ============================================================
# 7) GENERACIÓN DE VARIABLE ALEATORIA POR TRAMOS (Hoja 1 del Excel)
# ============================================================

class PantallaVariableTramos(PantallaBase):
    titulo_pantalla = "🎯 Generación de Variable Aleatoria por Tramos"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        info = ttk.Label(
            self,
            text=("Reproduce el ejercicio de la hoja de cálculo: ri = RAND() y "
                  "C = IF(ri<1/3, 8+6ri, IF(ri<2/3, 6+12ri, 12+3ri))  →  variable en [8, 15]."),
            style="Subtitulo.TLabel", wraplength=1000, justify="left")
        info.pack(fill="x", padx=20, pady=(0, 6))

        panel = ttk.Frame(self, style="Panel.TFrame")
        panel.pack(fill="x", padx=20, pady=10)

        ttk.Label(panel, text="Cantidad de números (n):", style="Panel.TLabel").grid(
            row=0, column=0, padx=8, pady=10)
        self.var_n = tk.StringVar(value="100")
        ttk.Entry(panel, textvariable=self.var_n, width=8).grid(row=0, column=1, padx=8)

        ttk.Button(panel, text="Generar", command=self._generar).grid(row=0, column=2, padx=14)

        self.lbl_resumen = ttk.Label(panel, text="", style="Panel.TLabel")
        self.lbl_resumen.grid(row=0, column=3, padx=20, sticky="w")

        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        marco_tabla = ttk.Frame(cuerpo, style="TFrame")
        marco_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        marco_tabla.rowconfigure(0, weight=1)
        marco_tabla.columnconfigure(0, weight=1)

        self.tabla = ttk.Treeview(marco_tabla, columns=("i", "ri", "tramo", "valor"), show="headings")
        for col, txt, w in [("i", "i", 50), ("ri", "ri = RAND()", 110),
                             ("tramo", "Tramo", 100), ("valor", "Valor generado", 120)]:
            self.tabla.heading(col, text=txt)
            self.tabla.column(col, width=w, anchor="center")
        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=scroll.set)
        scroll.grid(row=0, column=1, sticky="ns")

        self.fig = Figure(figsize=(4.5, 4), dpi=100, facecolor=COLOR_PANEL)
        self.canvas = FigureCanvasTkAgg(self.fig, master=cuerpo)
        self.canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew")

    def _generar(self):
        try:
            n = int(self.var_n.get())
            if n < 1 or n > 5000:
                raise ValueError("n debe estar entre 1 y 5000.")
        except ValueError as e:
            messagebox.showerror("Dato inválido", str(e) if "entre" in str(e) else
                                  "La cantidad n debe ser un entero válido.")
            return

        filas, resumen = calc.generar_variable_tramos(n)

        self.tabla.delete(*self.tabla.get_children())
        for f in filas:
            self.tabla.insert("", "end", values=(f["i"], f"{f['r']:.4f}", f["tramo"], f"{f['valor']:.4f}"))

        self.guardar_ultimos_ri([f["r"] for f in filas])
        self.lbl_resumen.configure(
            text=f"Media = {resumen['media']:.3f}   Mín = {resumen['minimo']:.3f}   "
                 f"Máx = {resumen['maximo']:.3f}")

        self._graficar([f["valor"] for f in filas])

    def _graficar(self, valores):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        ax.hist(valores, bins=12, color=COLOR_ACENTO, edgecolor=COLOR_FONDO)
        ax.axvline(10, color=COLOR_TEXTO_SUAVE, linestyle="--", linewidth=1)
        ax.axvline(14, color=COLOR_TEXTO_SUAVE, linestyle="--", linewidth=1)
        ax.set_title("Distribución de los valores generados", color=COLOR_TEXTO, fontsize=10)
        ax.set_xlabel("Valor (8 a 15)", color=COLOR_TEXTO_SUAVE)
        ax.set_ylabel("Frecuencia", color=COLOR_TEXTO_SUAVE)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig.tight_layout()
        self.canvas.draw()


# ============================================================
# 8) SIMULACIÓN MONTE CARLO DE JUEGOS DE AZAR: RULETA (Hoja 3 del Excel)
# ============================================================

class PantallaRuleta(PantallaBase):
    titulo_pantalla = "🎰 Simulación Monte Carlo — Ruleta"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        info = ttk.Label(
            self,
            text=("Ruleta americana (38 casilleros: 00, 0, 1-36; probabilidad 1/38 cada uno). "
                  "Cada tirada genera r = RAND() y se ubica en la tabla de límites acumulados, "
                  "igual que en la hoja de cálculo."),
            style="Subtitulo.TLabel", wraplength=1000, justify="left")
        info.pack(fill="x", padx=20, pady=(0, 6))

        panel = ttk.Frame(self, style="Panel.TFrame")
        panel.pack(fill="x", padx=20, pady=10)

        ttk.Label(panel, text="Cantidad de tiradas:", style="Panel.TLabel").grid(
            row=0, column=0, padx=8, pady=10)
        self.var_n = tk.StringVar(value="200")
        ttk.Entry(panel, textvariable=self.var_n, width=8).grid(row=0, column=1, padx=8)

        ttk.Button(panel, text="Girar 1 vez", command=self._girar_una_vez).grid(row=0, column=2, padx=8)
        ttk.Button(panel, text="Simular N tiradas", command=self._simular).grid(row=0, column=3, padx=8)

        self.lbl_ultimo = ttk.Label(panel, text="Resultado: —", style="Ok.TLabel")
        self.lbl_ultimo.grid(row=0, column=4, padx=20, sticky="w")

        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=10)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        marco_tabla = ttk.Frame(cuerpo, style="TFrame")
        marco_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        marco_tabla.rowconfigure(0, weight=1)
        marco_tabla.columnconfigure(0, weight=1)

        columnas = ("i", "r", "numero", "par_impar", "docena", "mitad")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings")
        titulos = {"i": "Tirada", "r": "r = RAND()", "numero": "Número",
                   "par_impar": "Par/Impar", "docena": "Docena", "mitad": "Mitad"}
        anchos = {"i": 60, "r": 90, "numero": 70, "par_impar": 80, "docena": 130, "mitad": 70}
        for col in columnas:
            self.tabla.heading(col, text=titulos[col])
            self.tabla.column(col, width=anchos[col], anchor="center")
        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=scroll.set)
        scroll.grid(row=0, column=1, sticky="ns")

        panel_der = ttk.Frame(cuerpo, style="TFrame")
        panel_der.grid(row=0, column=1, sticky="nsew")
        panel_der.rowconfigure(0, weight=1)
        panel_der.rowconfigure(1, weight=1)
        panel_der.columnconfigure(0, weight=1)

        self.fig_numeros = Figure(figsize=(4.5, 2.6), dpi=100, facecolor=COLOR_PANEL)
        self.canvas_numeros = FigureCanvasTkAgg(self.fig_numeros, master=panel_der)
        self.canvas_numeros.get_tk_widget().grid(row=0, column=0, sticky="nsew", pady=(0, 8))

        self.fig_categorias = Figure(figsize=(4.5, 2.6), dpi=100, facecolor=COLOR_PANEL)
        self.canvas_categorias = FigureCanvasTkAgg(self.fig_categorias, master=panel_der)
        self.canvas_categorias.get_tk_widget().grid(row=1, column=0, sticky="nsew")

    def _girar_una_vez(self):
        resultado = calc.girar_ruleta()
        self.tabla.delete(*self.tabla.get_children())
        self.tabla.insert("", "end", values=(1, f"{resultado['r']:.4f}", resultado["numero"],
                                              resultado["par_impar"], resultado["docena"], resultado["mitad"]))
        self.lbl_ultimo.configure(text=f"Resultado: {resultado['numero']}  "
                                       f"({resultado['par_impar']} · {resultado['docena']} · {resultado['mitad']})")
        self._graficar_numeros({resultado["numero"]: 1})
        self._graficar_categorias({"PAR": 1 if resultado["par_impar"] == "PAR" else 0,
                                    "IMPAR": 1 if resultado["par_impar"] == "IMPAR" else 0},
                                   {"Primera Docena": 1 if resultado["docena"] == "Primera Docena" else 0,
                                    "Segunda Docena": 1 if resultado["docena"] == "Segunda Docena" else 0,
                                    "Tercera Docena": 1 if resultado["docena"] == "Tercera Docena" else 0})

    def _simular(self):
        try:
            n = int(self.var_n.get())
            if n < 1 or n > 5000:
                raise ValueError
        except ValueError:
            messagebox.showerror("Dato inválido", "La cantidad de tiradas debe ser un entero entre 1 y 5000.")
            return

        tiradas, resumen = calc.simular_ruleta(n)

        self.tabla.delete(*self.tabla.get_children())
        # Para no saturar la tabla visualmente, se muestran como máximo las últimas 500 tiradas.
        for i, t in enumerate(tiradas[-500:], start=max(1, n - 499)):
            self.tabla.insert("", "end", values=(i, f"{t['r']:.4f}", t["numero"],
                                                  t["par_impar"], t["docena"], t["mitad"]))

        ultimo = tiradas[-1]
        self.lbl_ultimo.configure(
            text=f"Última tirada: {ultimo['numero']}  ({ultimo['par_impar']} · {ultimo['docena']})")

        self._graficar_numeros(resumen["frecuencia_numero"])
        self._graficar_categorias(resumen["frecuencia_par_impar"], resumen["frecuencia_docena"])

    def _graficar_numeros(self, frecuencia_numero):
        self.fig_numeros.clear()
        ax = self.fig_numeros.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        numeros = list(frecuencia_numero.keys())
        valores = list(frecuencia_numero.values())
        ax.bar(range(len(numeros)), valores, color=COLOR_ACENTO)
        paso = max(1, len(numeros) // 19)
        ax.set_xticks(range(0, len(numeros), paso))
        ax.set_xticklabels([numeros[i] for i in range(0, len(numeros), paso)],
                            color=COLOR_TEXTO_SUAVE, fontsize=6, rotation=90)
        ax.set_title("Frecuencia por número", color=COLOR_TEXTO, fontsize=9)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig_numeros.tight_layout()
        self.canvas_numeros.draw()

    def _graficar_categorias(self, frecuencia_par_impar, frecuencia_docena):
        self.fig_categorias.clear()

        ax1 = self.fig_categorias.add_subplot(121)
        ax1.set_facecolor(COLOR_PANEL)
        ax1.bar(frecuencia_par_impar.keys(), frecuencia_par_impar.values(),
                color=[COLOR_ACENTO, COLOR_ACENTO2])
        ax1.set_title("Par / Impar", color=COLOR_TEXTO, fontsize=9)
        ax1.tick_params(colors=COLOR_TEXTO_SUAVE, labelsize=7)
        for spine in ax1.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)

        ax2 = self.fig_categorias.add_subplot(122)
        ax2.set_facecolor(COLOR_PANEL)
        etiquetas = ["1ª", "2ª", "3ª"]
        ax2.bar(etiquetas, frecuencia_docena.values(), color=COLOR_ACENTO)
        ax2.set_title("Docenas", color=COLOR_TEXTO, fontsize=9)
        ax2.tick_params(colors=COLOR_TEXTO_SUAVE, labelsize=7)
        for spine in ax2.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)

        self.fig_categorias.tight_layout()
        self.canvas_categorias.draw()


# ============================================================
# 9) K-ERLANG Y EXPONENCIAL (Hoja 1, columnas H y J: GAMMAINV)
# ============================================================

class PantallaKErlangExponencial(PantallaBase):
    titulo_pantalla = "📉 Generación de Variables K-Erlang y Exponencial"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        info = ttk.Label(
            self,
            text=("Reproduce las columnas H y J de la hoja de cálculo:\n"
                  "K-ERLANG:    ri = RAND()   →   X = GAMMAINV(ri, K, MEDIA/K)\n"
                  "EXPONENCIAL: ri = RAND()   →   X = GAMMAINV(ri, 1, MEDIA)   "
                  "(equivalente a X = -MEDIA·ln(1-ri))"),
            style="Subtitulo.TLabel", wraplength=1000, justify="left")
        info.pack(fill="x", padx=20, pady=(0, 6))

        panel = ttk.Frame(self, style="Panel.TFrame")
        panel.pack(fill="x", padx=20, pady=10)

        ttk.Label(panel, text="Media (MEDIA EXP):", style="Panel.TLabel").grid(
            row=0, column=0, padx=8, pady=10)
        self.var_media = tk.StringVar(value="10")
        ttk.Entry(panel, textvariable=self.var_media, width=8).grid(row=0, column=1, padx=8)

        ttk.Label(panel, text="K (fases Erlang):", style="Panel.TLabel").grid(
            row=0, column=2, padx=8)
        self.var_k = tk.StringVar(value="3")
        ttk.Entry(panel, textvariable=self.var_k, width=6).grid(row=0, column=3, padx=8)

        ttk.Label(panel, text="Cantidad de números (n):", style="Panel.TLabel").grid(
            row=0, column=4, padx=8)
        self.var_n = tk.StringVar(value="20")
        ttk.Entry(panel, textvariable=self.var_n, width=8).grid(row=0, column=5, padx=8)

        ttk.Button(panel, text="Generar ambos ejercicios", command=self._generar).grid(
            row=0, column=6, padx=14)

        self.lbl_resumen = ttk.Label(panel, text="", style="Panel.TLabel")
        self.lbl_resumen.grid(row=1, column=0, columnspan=7, padx=8, pady=(0, 8), sticky="w")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)

        self.tab_erlang = ttk.Frame(notebook, style="TFrame")
        self.tab_exp = ttk.Frame(notebook, style="TFrame")
        notebook.add(self.tab_erlang, text="🔷 K-Erlang")
        notebook.add(self.tab_exp, text="🔶 Exponencial")

        (self.tabla_erlang, self.fig_erlang,
         self.canvas_erlang) = self._armar_tab(self.tab_erlang, ("i", "r", "valor"),
                                                {"i": "i", "r": "ri = RAND()", "valor": "X (Erlang)"})
        (self.tabla_exp, self.fig_exp,
         self.canvas_exp) = self._armar_tab(self.tab_exp, ("i", "r", "valor"),
                                             {"i": "i", "r": "ri = RAND()", "valor": "X (Exponencial)"})

    def _armar_tab(self, contenedor, columnas, titulos):
        cuerpo = ttk.Frame(contenedor, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=10, pady=10)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        marco_tabla = ttk.Frame(cuerpo, style="TFrame")
        marco_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        marco_tabla.rowconfigure(0, weight=1)
        marco_tabla.columnconfigure(0, weight=1)

        tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings")
        anchos = {"i": 60, "r": 120, "valor": 140}
        for col in columnas:
            tabla.heading(col, text=titulos[col])
            tabla.column(col, width=anchos.get(col, 100), anchor="center")
        tabla.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=tabla.yview)
        tabla.configure(yscroll=scroll.set)
        scroll.grid(row=0, column=1, sticky="ns")

        fig = Figure(figsize=(4.5, 4), dpi=100, facecolor=COLOR_PANEL)
        canvas = FigureCanvasTkAgg(fig, master=cuerpo)
        canvas.get_tk_widget().grid(row=0, column=1, sticky="nsew")

        return tabla, fig, canvas

    def _generar(self):
        try:
            media = float(self.var_media.get().replace(",", "."))
            k = int(self.var_k.get())
            n = int(self.var_n.get())
            if media <= 0 or k <= 0:
                raise ValueError("La media y K deben ser mayores que 0.")
            if n < 1 or n > 5000:
                raise ValueError("n debe estar entre 1 y 5000.")
        except ValueError as e:
            mensaje = str(e) if ("debe" in str(e) or "entre" in str(e)) else \
                "Revisa que Media, K y n sean números válidos."
            messagebox.showerror("Dato inválido", mensaje)
            return

        filas, resumenes = calc.generar_k_erlang_y_exponencial(n, k, media)
        r_erlang = resumenes["erlang"]
        r_exp = resumenes["exponencial"]

        self.tabla_erlang.delete(*self.tabla_erlang.get_children())
        self.tabla_exp.delete(*self.tabla_exp.get_children())
        valores_erlang, valores_exp = [], []
        for f in filas:
            self.tabla_erlang.insert("", "end", values=(f["i"], f"{f['r_erlang']:.4f}", f"{f['erlang']:.4f}"))
            self.tabla_exp.insert("", "end", values=(f["i"], f"{f['r_exp']:.4f}", f"{f['exponencial']:.4f}"))
            valores_erlang.append(f["erlang"])
            valores_exp.append(f["exponencial"])

        self.lbl_resumen.configure(
            text=(f"K-Erlang(k={k}, media={media:g}) → media simulada = {r_erlang['media_simulada']:.3f}   "
                  f"(mín {r_erlang['minimo']:.3f} / máx {r_erlang['maximo']:.3f})     |     "
                  f"Exponencial(media={media:g}) → media simulada = {r_exp['media_simulada']:.3f}   "
                  f"(mín {r_exp['minimo']:.3f} / máx {r_exp['maximo']:.3f})"))

        self._graficar(self.fig_erlang, self.canvas_erlang, valores_erlang,
                        f"K-Erlang (k={k}, media teórica={media:g})", COLOR_ACENTO)
        self._graficar(self.fig_exp, self.canvas_exp, valores_exp,
                        f"Exponencial (media teórica={media:g})", COLOR_ACENTO2)

    def _graficar(self, fig, canvas, valores, titulo, color):
        fig.clear()
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLOR_PANEL)
        ax.hist(valores, bins=12, color=color, edgecolor=COLOR_FONDO)
        ax.set_title(titulo, color=COLOR_TEXTO, fontsize=10)
        ax.set_xlabel("Valor generado", color=COLOR_TEXTO_SUAVE)
        ax.set_ylabel("Frecuencia", color=COLOR_TEXTO_SUAVE)
        ax.tick_params(colors=COLOR_TEXTO_SUAVE)
        for spine in ax.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)
        fig.tight_layout()
        canvas.draw()


# ============================================================
# 10) JUEGO DE LA VIDA (AUTÓMATA CELULAR) — JUGABLE
# ============================================================

COLOR_CELDA_VIVA = COLOR_ACENTO
COLOR_CELDA_MUERTA = COLOR_PANEL_SUAVE
COLOR_CELDA_BORDE = COLOR_BORDE


class PantallaJuegoVida(PantallaBase):
    titulo_pantalla = "🧬 Juego de la Vida (Autómata Celular)"

    TAM_CANVAS = 560  # tamaño fijo del tablero en píxeles (ancho = alto)

    def __init__(self, parent, app):
        super().__init__(parent, app)

        info = ttk.Label(
            self,
            text=('Haz clic en las celdas para "encenderlas" y luego presiona Jugar. '
                  'Regla del ejercicio: una célula viva sigue viva siempre; una célula muerta '
                  "se activa si tiene 1 o 2 vecinas vivas (entorno de 8 vecinas). "
                  "También puedes probar la regla clásica de Conway."),
            style="Subtitulo.TLabel", wraplength=1000, justify="left")
        info.pack(fill="x", padx=20, pady=(0, 6))

        # ---------- Panel de configuración de tablero ----------
        panel_config = ttk.Frame(self, style="Panel.TFrame")
        panel_config.pack(fill="x", padx=20, pady=(0, 6))

        ttk.Label(panel_config, text="Filas:", style="Panel.TLabel").grid(row=0, column=0, padx=(10, 4), pady=10)
        self.var_filas = tk.StringVar(value="20")
        ttk.Entry(panel_config, textvariable=self.var_filas, width=5).grid(row=0, column=1, padx=4)

        ttk.Label(panel_config, text="Columnas:", style="Panel.TLabel").grid(row=0, column=2, padx=(10, 4))
        self.var_columnas = tk.StringVar(value="20")
        ttk.Entry(panel_config, textvariable=self.var_columnas, width=5).grid(row=0, column=3, padx=4)

        ttk.Button(panel_config, text="Aplicar tamaño",
                   command=self._aplicar_tamano).grid(row=0, column=4, padx=10)

        ttk.Label(panel_config, text="Regla:", style="Panel.TLabel").grid(row=0, column=5, padx=(20, 4))
        self.var_regla = tk.StringVar(value="contagio")
        combo_regla = ttk.Combobox(panel_config, textvariable=self.var_regla, state="readonly", width=26,
                                    values=["contagio", "conway"])
        combo_regla.grid(row=0, column=6, padx=4)
        combo_regla.set("contagio")

        ttk.Label(panel_config, text="Velocidad (ms):", style="Panel.TLabel").grid(row=0, column=7, padx=(20, 4))
        self.var_velocidad = tk.StringVar(value="300")
        ttk.Entry(panel_config, textvariable=self.var_velocidad, width=6).grid(row=0, column=8, padx=4)

        # ---------- Panel de patrones y acciones ----------
        panel_acciones = ttk.Frame(self, style="Panel.TFrame")
        panel_acciones.pack(fill="x", padx=20, pady=(0, 8))

        ttk.Label(panel_acciones, text="Patrón:", style="Panel.TLabel").grid(row=0, column=0, padx=(10, 4), pady=10)
        self.var_patron = tk.StringVar(value=list(calc.PATRONES_JUEGO_VIDA.keys())[0])
        combo_patron = ttk.Combobox(panel_acciones, textvariable=self.var_patron, state="readonly", width=28,
                                     values=list(calc.PATRONES_JUEGO_VIDA.keys()))
        combo_patron.grid(row=0, column=1, padx=4)

        ttk.Button(panel_acciones, text="Insertar patrón",
                   command=self._insertar_patron).grid(row=0, column=2, padx=8)
        ttk.Button(panel_acciones, text="🎲 Aleatorio",
                   command=self._aleatorio).grid(row=0, column=3, padx=8)
        ttk.Button(panel_acciones, text="🧹 Limpiar",
                   command=self._limpiar).grid(row=0, column=4, padx=8)

        self.btn_jugar = ttk.Button(panel_acciones, text="▶ Jugar", command=self._alternar_jugar)
        self.btn_jugar.grid(row=0, column=5, padx=(20, 8))
        ttk.Button(panel_acciones, text="⏭ Un paso",
                   command=self._un_paso).grid(row=0, column=6, padx=8)

        self.lbl_estado = ttk.Label(panel_acciones, text="Generación: 0   |   Vivas: 0", style="Panel.TLabel")
        self.lbl_estado.grid(row=0, column=7, padx=20)

        # ---------- Tablero (Canvas) ----------
        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        marco_canvas = ttk.Frame(cuerpo, style="Panel.TFrame")
        marco_canvas.pack(anchor="center", pady=6)

        self.canvas = tk.Canvas(marco_canvas, width=self.TAM_CANVAS, height=self.TAM_CANVAS,
                                 bg=COLOR_CELDA_MUERTA, highlightthickness=0, cursor="hand2")
        self.canvas.pack(padx=8, pady=8)
        self.canvas.bind("<Button-1>", self._clic_celda)
        self.canvas.bind("<B1-Motion>", self._arrastrar_celda)

        # ---------- Estado interno ----------
        self.filas = 20
        self.columnas = 20
        self.tablero = calc.tablero_vacio(self.filas, self.columnas)
        self.generacion = 0
        self.jugando = False
        self._ultimo_pintado = None
        self._id_after = None

        self._redibujar_completo()

    # -------------------- Utilidades de tamaño --------------------

    def _tamano_celda(self):
        return self.TAM_CANVAS / max(self.filas, self.columnas)

    def _aplicar_tamano(self):
        try:
            filas = int(self.var_filas.get())
            columnas = int(self.var_columnas.get())
            if not (2 <= filas <= 60 and 2 <= columnas <= 60):
                raise ValueError("Filas y columnas deben estar entre 2 y 60.")
        except ValueError as e:
            messagebox.showerror("Dato inválido", str(e) if "entre" in str(e) else
                                  "Filas y columnas deben ser enteros válidos.")
            return

        self._detener()
        self.filas, self.columnas = filas, columnas
        self.tablero = calc.tablero_vacio(filas, columnas)
        self.generacion = 0
        self._redibujar_completo()
        self._actualizar_estado()

    # -------------------- Dibujo --------------------

    def _redibujar_completo(self):
        self.canvas.delete("all")
        celda = self._tamano_celda()
        for i in range(self.filas):
            for j in range(self.columnas):
                x0, y0 = j * celda, i * celda
                x1, y1 = x0 + celda, y0 + celda
                color = COLOR_CELDA_VIVA if self.tablero[i][j] == 1 else COLOR_CELDA_MUERTA
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color,
                                              outline=COLOR_CELDA_BORDE, tags=f"c{i}_{j}")

    def _pintar_celda(self, i, j):
        celda = self._tamano_celda()
        x0, y0 = j * celda, i * celda
        x1, y1 = x0 + celda, y0 + celda
        color = COLOR_CELDA_VIVA if self.tablero[i][j] == 1 else COLOR_CELDA_MUERTA
        self.canvas.delete(f"c{i}_{j}")
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=color,
                                      outline=COLOR_CELDA_BORDE, tags=f"c{i}_{j}")

    def _actualizar_estado(self):
        vivas = calc.contar_vivas(self.tablero)
        self.lbl_estado.configure(text=f"Generación: {self.generacion}   |   Vivas: {vivas}")

    # -------------------- Interacción con el mouse --------------------

    def _celda_desde_evento(self, event):
        celda = self._tamano_celda()
        j = int(event.x // celda)
        i = int(event.y // celda)
        if 0 <= i < self.filas and 0 <= j < self.columnas:
            return i, j
        return None

    def _clic_celda(self, event):
        pos = self._celda_desde_evento(event)
        if pos is None:
            return
        i, j = pos
        self.tablero[i][j] = 0 if self.tablero[i][j] == 1 else 1
        self._ultimo_pintado = pos
        self._pintar_celda(i, j)
        self._actualizar_estado()

    def _arrastrar_celda(self, event):
        pos = self._celda_desde_evento(event)
        if pos is None or pos == self._ultimo_pintado:
            return
        i, j = pos
        if self.tablero[i][j] == 0:
            self.tablero[i][j] = 1
            self._ultimo_pintado = pos
            self._pintar_celda(i, j)
            self._actualizar_estado()

    # -------------------- Acciones --------------------

    def _insertar_patron(self):
        patron = calc.PATRONES_JUEGO_VIDA[self.var_patron.get()]
        fila0 = max(0, self.filas // 2 - 2)
        columna0 = max(0, self.columnas // 2 - 2)
        calc.insertar_patron(self.tablero, patron, fila0, columna0)
        self._redibujar_completo()
        self._actualizar_estado()

    def _aleatorio(self):
        self._detener()
        self.tablero = calc.tablero_aleatorio(self.filas, self.columnas, probabilidad=0.22)
        self.generacion = 0
        self._redibujar_completo()
        self._actualizar_estado()

    def _limpiar(self):
        self._detener()
        self.tablero = calc.tablero_vacio(self.filas, self.columnas)
        self.generacion = 0
        self._redibujar_completo()
        self._actualizar_estado()

    def _un_paso(self):
        regla = self.var_regla.get()
        self.tablero = calc.siguiente_generacion(self.tablero, regla=regla)
        self.generacion += 1
        self._redibujar_completo()
        self._actualizar_estado()

    def _alternar_jugar(self):
        if self.jugando:
            self._detener()
        else:
            self.jugando = True
            self.btn_jugar.configure(text="⏸ Pausar")
            self._paso_automatico()

    def _detener(self):
        self.jugando = False
        self.btn_jugar.configure(text="▶ Jugar")
        if self._id_after is not None:
            try:
                self.after_cancel(self._id_after)
            except Exception:
                pass
            self._id_after = None

    def _paso_automatico(self):
        if not self.jugando:
            return
        self._un_paso()
        try:
            velocidad = max(50, int(self.var_velocidad.get()))
        except ValueError:
            velocidad = 300
        self._id_after = self.after(velocidad, self._paso_automatico)

    def al_mostrar(self):
        pass

    def al_ocultar(self):
        self._detener()


# ============================================================
# 11) MODELO LOTKA-VOLTERRA APLICADO A BOLIVIA
# ============================================================

class PantallaLotkaVolterra(PantallaBase):
    titulo_pantalla = "💵 Modelo Lotka-Volterra — Bolivia (Dólares vs Presión)"

    def __init__(self, parent, app):
        super().__init__(parent, app)

        info = ttk.Label(
            self,
            text=("Analogía depredador-presa aplicada a la economía: x = disponibilidad de dólares, "
                  "y = presión económica/cambiaria.\n"
                  "dx/dt = α·x − β·x·y      dy/dt = δ·x·y − γ·y      "
                  "Equilibrio: x* = γ/δ,  y* = α/β"),
            style="Subtitulo.TLabel", wraplength=1050, justify="left")
        info.pack(fill="x", padx=20, pady=(0, 6))

        # ---------- Panel de parámetros ----------
        panel = ttk.Frame(self, style="Panel.TFrame")
        panel.pack(fill="x", padx=20, pady=10)

        parametros = [
            ("alpha (entrada $)", "var_alpha", "0.25"),
            ("beta (presión s/ $)", "var_beta", "0.08"),
            ("delta (crec. presión)", "var_delta", "0.04"),
            ("gamma (estabiliz.)", "var_gamma", "0.30"),
            ("Dólares iniciales", "var_dolares0", "10"),
            ("Presión inicial", "var_presion0", "4"),
            ("Tiempo final", "var_tiempo", "60"),
        ]
        for idx, (etiqueta, nombre_var, valor) in enumerate(parametros):
            fila, col = divmod(idx, 4)
            ttk.Label(panel, text=f"{etiqueta}:", style="Panel.TLabel").grid(
                row=fila, column=2 * col, padx=(10, 4), pady=8, sticky="e")
            var = tk.StringVar(value=valor)
            setattr(self, nombre_var, var)
            ttk.Entry(panel, textvariable=var, width=8).grid(
                row=fila, column=2 * col + 1, padx=(0, 10), pady=8, sticky="w")

        fila_botones = (len(parametros) + 3) // 4
        ttk.Button(panel, text="▶ Simular", command=self._simular).grid(
            row=fila_botones, column=0, padx=10, pady=(4, 10), sticky="w")
        self.btn_animar = ttk.Button(panel, text="▶ Animar", command=self._alternar_animar,
                                      state="disabled")
        self.btn_animar.grid(row=fila_botones, column=1, padx=10, pady=(4, 10), sticky="w")

        ttk.Label(panel, text="Velocidad (ms):", style="Panel.TLabel").grid(
            row=fila_botones, column=2, padx=(10, 4), sticky="e")
        self.var_velocidad = tk.StringVar(value="40")
        ttk.Entry(panel, textvariable=self.var_velocidad, width=6).grid(
            row=fila_botones, column=3, padx=(0, 10), sticky="w")

        ttk.Button(panel, text="↺ Restablecer valores", command=self._restablecer).grid(
            row=fila_botones, column=4, columnspan=2, padx=10, pady=(4, 10), sticky="w")

        self.lbl_estado = ttk.Label(self, text="Presiona «Simular» para resolver el sistema.",
                                     style="Panel.TLabel", wraplength=1050, justify="left")
        self.lbl_estado.pack(fill="x", padx=20, pady=(0, 6))

        # ---------- Gráficos ----------
        cuerpo = ttk.Frame(self, style="TFrame")
        cuerpo.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        self.fig = Figure(figsize=(11, 4.6), dpi=100, facecolor=COLOR_PANEL)
        self.ax_tiempo = self.fig.add_subplot(121)
        self.ax_fase = self.fig.add_subplot(122)
        self.canvas = FigureCanvasTkAgg(self.fig, master=cuerpo)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # ---------- Estado interno de la animación ----------
        self.resultado = None
        self.indice_animacion = 0
        self.animando = False
        self._id_after = None

        self._preparar_ejes_vacios()

    # -------------------- Utilidades --------------------

    def _preparar_ejes_vacios(self):
        for ax, titulo, xlabel, ylabel in (
            (self.ax_tiempo, "Bolivia: dinámica en el tiempo", "Tiempo", "Índice"),
            (self.ax_fase, "Espacio de fase", "Disponibilidad de dólares", "Presión económica/cambiaria"),
        ):
            ax.clear()
            ax.set_facecolor(COLOR_PANEL)
            ax.set_title(titulo, color=COLOR_TEXTO, fontsize=10)
            ax.set_xlabel(xlabel, color=COLOR_TEXTO_SUAVE)
            ax.set_ylabel(ylabel, color=COLOR_TEXTO_SUAVE)
            ax.tick_params(colors=COLOR_TEXTO_SUAVE)
            for spine in ax.spines.values():
                spine.set_color(COLOR_TEXTO_SUAVE)
        self.fig.tight_layout()
        self.canvas.draw()

    def _leer_parametros(self):
        try:
            alpha = float(self.var_alpha.get().replace(",", "."))
            beta = float(self.var_beta.get().replace(",", "."))
            delta = float(self.var_delta.get().replace(",", "."))
            gamma = float(self.var_gamma.get().replace(",", "."))
            dolares0 = float(self.var_dolares0.get().replace(",", "."))
            presion0 = float(self.var_presion0.get().replace(",", "."))
            tiempo_final = float(self.var_tiempo.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Dato inválido", "Todos los parámetros deben ser números válidos.")
            return None
        return alpha, beta, delta, gamma, dolares0, presion0, tiempo_final

    def _restablecer(self):
        self._detener()
        valores_defecto = {
            "var_alpha": "0.25", "var_beta": "0.08", "var_delta": "0.04", "var_gamma": "0.30",
            "var_dolares0": "10", "var_presion0": "4", "var_tiempo": "60",
        }
        for nombre, valor in valores_defecto.items():
            getattr(self, nombre).set(valor)
        self._simular()

    # -------------------- Simulación --------------------

    def _simular(self):
        self._detener()
        parametros = self._leer_parametros()
        if parametros is None:
            return
        alpha, beta, delta, gamma, dolares0, presion0, tiempo_final = parametros

        try:
            resultado = calc.resolver_lotka_volterra_bolivia(
                alpha, beta, delta, gamma, dolares0, presion0, tiempo_final)
        except ValueError as e:
            messagebox.showerror("Dato inválido", str(e))
            return

        self.resultado = resultado
        self.indice_animacion = 0
        self.btn_animar.configure(state="normal", text="▶ Animar")

        self._graficar_base(resultado)
        self._actualizar_punto(0)

        self.lbl_estado.configure(
            text=(f"Equilibrio aproximado: dólares* = {resultado['equilibrio_x']:.2f}   "
                  f"presión* = {resultado['equilibrio_y']:.2f}      "
                  f"(α={alpha:g}, β={beta:g}, δ={delta:g}, γ={gamma:g})"))

    def _graficar_base(self, r):
        t, dolares, presion = r["t"], r["dolares"], r["presion"]

        self.ax_tiempo.clear()
        self.ax_tiempo.set_facecolor(COLOR_PANEL)
        self.linea_dolares, = self.ax_tiempo.plot(t, dolares, color=COLOR_ACENTO,
                                                   label="Disponibilidad de dólares")
        self.linea_presion, = self.ax_tiempo.plot(t, presion, color=COLOR_ACENTO2,
                                                   label="Presión económica/cambiaria")
        self.punto_dolares, = self.ax_tiempo.plot([t[0]], [dolares[0]], "o", color=COLOR_OK)
        self.punto_presion, = self.ax_tiempo.plot([t[0]], [presion[0]], "o", color=COLOR_ERROR)
        self.ax_tiempo.set_title("Bolivia: dinámica en el tiempo", color=COLOR_TEXTO, fontsize=10)
        self.ax_tiempo.set_xlabel("Tiempo", color=COLOR_TEXTO_SUAVE)
        self.ax_tiempo.set_ylabel("Índice", color=COLOR_TEXTO_SUAVE)
        self.ax_tiempo.tick_params(colors=COLOR_TEXTO_SUAVE)
        leyenda1 = self.ax_tiempo.legend(fontsize=8, facecolor=COLOR_PANEL, labelcolor=COLOR_TEXTO)
        for spine in self.ax_tiempo.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)

        self.ax_fase.clear()
        self.ax_fase.set_facecolor(COLOR_PANEL)
        self.linea_fase, = self.ax_fase.plot(dolares, presion, color=COLOR_ACENTO, label="Trayectoria")
        self.punto_fase, = self.ax_fase.plot([dolares[0]], [presion[0]], "o", color=COLOR_OK,
                                              label="Estado actual")
        self.ax_fase.scatter([r["equilibrio_x"]], [r["equilibrio_y"]], s=90, color=COLOR_ERROR,
                              label="Punto de equilibrio", zorder=5)
        self.ax_fase.set_title("Espacio de fase", color=COLOR_TEXTO, fontsize=10)
        self.ax_fase.set_xlabel("Disponibilidad de dólares", color=COLOR_TEXTO_SUAVE)
        self.ax_fase.set_ylabel("Presión económica/cambiaria", color=COLOR_TEXTO_SUAVE)
        self.ax_fase.tick_params(colors=COLOR_TEXTO_SUAVE)
        leyenda2 = self.ax_fase.legend(fontsize=8, facecolor=COLOR_PANEL, labelcolor=COLOR_TEXTO)
        for spine in self.ax_fase.spines.values():
            spine.set_color(COLOR_TEXTO_SUAVE)

        self.fig.tight_layout()
        self.canvas.draw()

    def _actualizar_punto(self, i):
        r = self.resultado
        t, dolares, presion = r["t"], r["dolares"], r["presion"]
        i = max(0, min(i, len(t) - 1))

        self.punto_dolares.set_data([t[i]], [dolares[i]])
        self.punto_presion.set_data([t[i]], [presion[i]])
        self.punto_fase.set_data([dolares[i]], [presion[i]])
        self.canvas.draw_idle()

        self.lbl_estado.configure(
            text=(f"Tiempo: {t[i]:.2f}   |   Dólares: {dolares[i]:.2f}   |   Presión: {presion[i]:.2f}   "
                  f"|   Equilibrio: dólares*={r['equilibrio_x']:.2f}, presión*={r['equilibrio_y']:.2f}"))

    # -------------------- Animación --------------------

    def _alternar_animar(self):
        if self.resultado is None:
            return
        if self.animando:
            self._detener()
        else:
            self.animando = True
            self.btn_animar.configure(text="⏸ Pausar")
            self._paso_animacion()

    def _detener(self):
        self.animando = False
        if hasattr(self, "btn_animar"):
            self.btn_animar.configure(text="▶ Animar")
        if self._id_after is not None:
            try:
                self.after_cancel(self._id_after)
            except Exception:
                pass
            self._id_after = None

    def _paso_animacion(self):
        if not self.animando or self.resultado is None:
            return
        n = len(self.resultado["t"])
        self.indice_animacion = (self.indice_animacion + 3) % n
        self._actualizar_punto(self.indice_animacion)
        try:
            velocidad = max(10, int(self.var_velocidad.get()))
        except ValueError:
            velocidad = 40
        self._id_after = self.after(velocidad, self._paso_animacion)

    def al_mostrar(self):
        if self.resultado is None:
            self._simular()

    def al_ocultar(self):
        self._detener()
