import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import pdfplumber
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.font_manager as fm
import customtkinter as ctk
from PIL import Image, ImageTk
import threading

import sys

# Configurar apariencia de customtkinter
ctk.set_appearance_mode("light")  # Modo claro como el archivo gestión
ctk.set_default_color_theme("blue")

# Ruta base de las boletas
BASE_PATH = r"C:\Users\Admin\Desktop\Boletas_Negocio_Telas"

def resource_path(relative_path):
    """Obtiene la ruta correcta para archivos en el .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class SistemaVentasApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("🏪 Sistema de Análisis de Ventas - Negocio de Telas")
        self.geometry("1200x700")
        self.minsize(1100, 650)
        
        # Configurar grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Crear sidebar
        self.crear_sidebar()
        
        # Crear frame principal
        self.main_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="#ecf0f1")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Frame de bienvenida
        self.mostrar_pantalla_bienvenida()
        
        # Verificar carpetas al inicio
        self.verificar_carpetas_inicio()

    def crear_sidebar(self):
        """Crea la barra lateral con navegación"""
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=10, fg_color="#2c3e50")
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.sidebar.grid_rowconfigure(6, weight=1)
        
        # Logo o título
        title_label = ctk.CTkLabel(
            self.sidebar, 
            text="📊 Análisis Ventas", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white"
        )
        title_label.grid(row=0, column=0, padx=20, pady=20)
        
        # Botones de navegación
        botones_nav = [
            ("🏠 Inicio", self.mostrar_pantalla_bienvenida),
            ("📅 Extracto Diario", self.mostrar_extracto_diario),
            ("🔍 Análisis por Día", self.mostrar_analisis_dia),
            ("📈 Análisis por Mes", self.mostrar_analisis_mes),
            ("📊 Gráficos Productos", self.mostrar_graficos_productos)
        ]
        
        for i, (texto, comando) in enumerate(botones_nav, 1):
            btn = ctk.CTkButton(
                self.sidebar,
                text=texto,
                command=comando,
                font=ctk.CTkFont(size=14),
                height=40,
                corner_radius=8,
                fg_color="#3498db",
                hover_color="#2980b9"
            )
            btn.grid(row=i, column=0, padx=20, pady=10, sticky="ew")
        
        # Botón salir
        salir_btn = ctk.CTkButton(
            self.sidebar,
            text="🚪 Salir",
            command=self.salir_aplicacion,
            fg_color="#e74c3c",
            hover_color="#c0392b",
            height=40,
            corner_radius=8
        )
        salir_btn.grid(row=7, column=0, padx=20, pady=20, sticky="ew")

    def limpiar_main_frame(self):
        """Limpia el frame principal"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def mostrar_pantalla_bienvenida(self):
        """Muestra la pantalla de bienvenida"""
        self.limpiar_main_frame()
        
        # Título
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="🏪 Bienvenido al Sistema de Análisis de Ventas",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#2c3e50"
        )
        titulo.grid(row=0, column=0, pady=(40, 20))
        
        # Subtítulo
        subtitulo = ctk.CTkLabel(
            self.main_frame,
            text="Sistema integral para el análisis de ventas de tu negocio de telas",
            font=ctk.CTkFont(size=16),
            text_color="#7f8c8d"
        )
        subtitulo.grid(row=1, column=0, pady=(0, 40))
        
        # Frame de estadísticas rápidas
        stats_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="white")
        stats_frame.grid(row=2, column=0, padx=50, pady=20, sticky="ew")
        stats_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Obtener estadísticas
        hoy = datetime.now().strftime("%Y%m%d")
        ventas_hoy = self.obtener_ventas_por_fecha(hoy)
        total_hoy = sum(self.convertir_total_a_float(v["total"]) for v in ventas_hoy if v["total"])
        
        stats_data = [
            ("📊 Boletas Hoy", len(ventas_hoy), "#3498db"),
            ("💰 Ventas Hoy", f"S/. {total_hoy:.2f}", "#27ae60"),
            ("📅 Día Actual", datetime.now().strftime("%d/%m/%Y"), "#e67e22")
        ]
        
        for i, (titulo, valor, color) in enumerate(stats_data):
            stat_card = ctk.CTkFrame(stats_frame, fg_color=color, corner_radius=10)
            stat_card.grid(row=0, column=i, padx=15, pady=15, sticky="nsew")
            
            ctk.CTkLabel(
                stat_card,
                text=titulo,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="white"
            ).pack(pady=(15, 5))
            
            ctk.CTkLabel(
                stat_card,
                text=str(valor),
                font=ctk.CTkFont(size=24, weight="bold"),
                text_color="white"
            ).pack(pady=(5, 15))
        
        # Acciones rápidas
        acciones_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="white")
        acciones_frame.grid(row=3, column=0, padx=50, pady=30, sticky="ew")
        
        ctk.CTkLabel(
            acciones_frame,
            text="🚀 Acciones Rápidas",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#2c3e50"
        ).pack(pady=20)
        
        # Botones de acción rápida
        acciones_btn_frame = ctk.CTkFrame(acciones_frame, fg_color="transparent")
        acciones_btn_frame.pack(pady=10)
        
        btn1 = ctk.CTkButton(
            acciones_btn_frame,
            text="🔍 Analizar Día Actual",
            command=self.analizar_dia_actual,
            height=45,
            font=ctk.CTkFont(size=14),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn1.pack(side="left", padx=10, pady=10)
        
        btn2 = ctk.CTkButton(
            acciones_btn_frame,
            text="📊 Ver Gráficos",
            command=self.mostrar_graficos_productos,
            height=45,
            font=ctk.CTkFont(size=14),
            fg_color="#9b59b6",
            hover_color="#8e44ad"
        )
        btn2.pack(side="left", padx=10, pady=10)

    def mostrar_extracto_diario(self):
        """Muestra la interfaz para generar extracto diario"""
        self.limpiar_main_frame()
        
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="📅 Generar Extracto Diario",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#2c3e50"
        )
        titulo.grid(row=0, column=0, pady=(20, 10))
        
        # Frame de entrada de fecha
        input_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="white")
        input_frame.grid(row=1, column=0, padx=50, pady=20, sticky="ew")
        
        ctk.CTkLabel(
            input_frame,
            text="Seleccione la fecha para generar el extracto:",
            font=ctk.CTkFont(size=14),
            text_color="#2c3e50"
        ).pack(pady=15)
        
        # Selector de fecha
        fecha_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        fecha_frame.pack(pady=10)
        
        self.fecha_extracto = ctk.CTkEntry(
            fecha_frame,
            placeholder_text="YYYYMMDD (ej: 20241215)",
            width=200,
            height=40
        )
        self.fecha_extracto.pack(side="left", padx=10)
        
        btn_generar = ctk.CTkButton(
            fecha_frame,
            text="🔄 Generar Extracto",
            command=self.generar_extracto_fecha,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_generar.pack(side="left", padx=10)
        
        # Área de resultados
        self.resultado_extracto = ctk.CTkTextbox(
            self.main_frame,
            height=300,
            font=ctk.CTkFont(size=12),
            fg_color="white"
        )
        self.resultado_extracto.grid(row=2, column=0, padx=50, pady=20, sticky="nsew")

    def mostrar_analisis_dia(self):
        """Muestra la interfaz para análisis por día"""
        self.limpiar_main_frame()
        
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="🔍 Análisis Detallado por Día",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#2c3e50"
        )
        titulo.grid(row=0, column=0, pady=(20, 10))
        
        # Frame de entrada
        input_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="white")
        input_frame.grid(row=1, column=0, padx=50, pady=20, sticky="ew")
        
        ctk.CTkLabel(
            input_frame,
            text="Ingrese la fecha a analizar:",
            font=ctk.CTkFont(size=14),
            text_color="#2c3e50"
        ).pack(pady=15)
        
        fecha_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        fecha_frame.pack(pady=10)
        
        self.fecha_analisis_dia = ctk.CTkEntry(
            fecha_frame,
            placeholder_text="YYYYMMDD",
            width=200,
            height=40
        )
        self.fecha_analisis_dia.pack(side="left", padx=10)
        
        btn_analizar = ctk.CTkButton(
            fecha_frame,
            text="📊 Analizar Día",
            command=self.analizar_dia_interfaz,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_analizar.pack(side="left", padx=10)
        
        # Frame de resultados
        self.resultado_analisis_dia = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="white")
        self.resultado_analisis_dia.grid(row=2, column=0, padx=50, pady=20, sticky="nsew")
        self.resultado_analisis_dia.grid_columnconfigure(0, weight=1)

    def mostrar_analisis_mes(self):
        """Muestra la interfaz para análisis por mes"""
        self.limpiar_main_frame()
        
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="📈 Análisis Mensual de Ventas",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#2c3e50"
        )
        titulo.grid(row=0, column=0, pady=(20, 10))
        
        # Frame de entrada
        input_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="white")
        input_frame.grid(row=1, column=0, padx=50, pady=20, sticky="ew")
        
        ctk.CTkLabel(
            input_frame,
            text="Seleccione el año y mes a analizar:",
            font=ctk.CTkFont(size=14),
            text_color="#2c3e50"
        ).pack(pady=15)
        
        # Selectores de año y mes
        selector_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        selector_frame.pack(pady=10)
        
        ctk.CTkLabel(selector_frame, text="Año:", text_color="#2c3e50").pack(side="left", padx=5)
        self.anio_analisis = ctk.CTkEntry(
            selector_frame,
            placeholder_text="YYYY",
            width=100,
            height=40
        )
        self.anio_analisis.pack(side="left", padx=10)
        
        ctk.CTkLabel(selector_frame, text="Mes:", text_color="#2c3e50").pack(side="left", padx=5)
        self.mes_analisis = ctk.CTkEntry(
            selector_frame,
            placeholder_text="MM",
            width=80,
            height=40
        )
        self.mes_analisis.pack(side="left", padx=10)
        
        btn_analizar = ctk.CTkButton(
            selector_frame,
            text="📈 Analizar Mes",
            command=self.analizar_mes_interfaz,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_analizar.pack(side="left", padx=10)
        
        # Frame de resultados
        self.resultado_analisis_mes = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="white")
        self.resultado_analisis_mes.grid(row=2, column=0, padx=50, pady=20, sticky="nsew")
        self.resultado_analisis_mes.grid_columnconfigure(0, weight=1)

    def mostrar_graficos_productos(self):
        """Muestra la interfaz de gráficos de productos más vendidos"""
        self.limpiar_main_frame()
        
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="📊 Gráficos - Productos Más Vendidos",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#2c3e50"
        )
        titulo.grid(row=0, column=0, pady=(20, 10))
        
        # Frame de selección
        seleccion_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="white")
        seleccion_frame.grid(row=1, column=0, padx=50, pady=20, sticky="ew")
        
        ctk.CTkLabel(
            seleccion_frame,
            text="Seleccione el tipo de análisis:",
            font=ctk.CTkFont(size=14),
            text_color="#2c3e50"
        ).pack(pady=15)
        
        # Botones de selección
        btn_frame = ctk.CTkFrame(seleccion_frame, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        btn_dia = ctk.CTkButton(
            btn_frame,
            text="📅 Gráfico por Día",
            command=self.generar_grafico_dia,
            height=45,
            font=ctk.CTkFont(size=14),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_dia.pack(side="left", padx=10)
        
        btn_mes = ctk.CTkButton(
            btn_frame,
            text="📈 Gráfico por Mes",
            command=self.generar_grafico_mes,
            height=45,
            font=ctk.CTkFont(size=14),
            fg_color="#27ae60",
            hover_color="#219a52"
        )
        btn_mes.pack(side="left", padx=10)
        
        # Frame para gráfico
        self.grafico_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="white")
        self.grafico_frame.grid(row=2, column=0, padx=50, pady=20, sticky="nsew")
        self.grafico_frame.grid_columnconfigure(0, weight=1)
        self.grafico_frame.grid_rowconfigure(0, weight=1)

    def generar_grafico_dia(self):
        """Genera gráfico de productos más vendidos por día"""
        # Frame para entrada de fecha
        input_frame = ctk.CTkFrame(self.grafico_frame, fg_color="white")
        input_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(
            input_frame,
            text="Ingrese la fecha (YYYYMMDD):",
            font=ctk.CTkFont(size=12),
            text_color="#2c3e50"
        ).pack(side="left", padx=10)
        
        fecha_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="20241215",
            width=120,
            height=35
        )
        fecha_entry.pack(side="left", padx=10)
        
        def generar():
            fecha = fecha_entry.get().strip()
            if not fecha:
                messagebox.showerror("Error", "Por favor ingrese una fecha")
                return
            
            ventas = self.obtener_ventas_por_fecha(fecha)
            if not ventas:
                messagebox.showinfo("Información", "No hay ventas para esta fecha")
                return
            
            productos_top = self.analizar_productos_mas_vendidos(ventas)
            if not productos_top:
                messagebox.showinfo("Información", "No hay datos de productos para mostrar")
                return
            
            self.mostrar_grafico(productos_top, f"Productos Más Vendidos - {fecha}")
        
        btn_generar = ctk.CTkButton(
            input_frame,
            text="📊 Generar Gráfico",
            command=generar,
            height=35,
            font=ctk.CTkFont(size=12),
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        btn_generar.pack(side="left", padx=10)

    def generar_grafico_mes(self):
        """Genera gráfico de productos más vendidos por mes"""
        # Frame para entrada de año y mes
        input_frame = ctk.CTkFrame(self.grafico_frame, fg_color="white")
        input_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(
            input_frame,
            text="Año:",
            font=ctk.CTkFont(size=12),
            text_color="#2c3e50"
        ).pack(side="left", padx=5)
        
        anio_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="2024",
            width=80,
            height=35
        )
        anio_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(
            input_frame,
            text="Mes:",
            font=ctk.CTkFont(size=12),
            text_color="#2c3e50"
        ).pack(side="left", padx=5)
        
        mes_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="12",
            width=60,
            height=35
        )
        mes_entry.pack(side="left", padx=5)
        
        def generar():
            anio = anio_entry.get().strip()
            mes = mes_entry.get().strip()
            
            if not anio or not mes:
                messagebox.showerror("Error", "Por favor ingrese año y mes")
                return
            
            ventas_mes = self.obtener_ventas_por_mes(anio, mes)
            if not ventas_mes:
                messagebox.showinfo("Información", "No hay ventas para este mes")
                return
            
            productos_top = self.analizar_productos_mas_vendidos(ventas_mes)
            if not productos_top:
                messagebox.showinfo("Información", "No hay datos de productos para mostrar")
                return
            
            self.mostrar_grafico(productos_top, f"Productos Más Vendidos - {mes}/{anio}")
        
        btn_generar = ctk.CTkButton(
            input_frame,
            text="📈 Generar Gráfico",
            command=generar,
            height=35,
            font=ctk.CTkFont(size=12),
            fg_color="#27ae60",
            hover_color="#219a52"
        )
        btn_generar.pack(side="left", padx=10)

    def mostrar_grafico(self, productos_top, titulo):
        """Muestra el gráfico en la interfaz"""
        # Limpiar frame del gráfico
        for widget in self.grafico_frame.winfo_children():
            if isinstance(widget, ctk.CTkFrame):
                widget.grid_forget()
        
        # Crear figura
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Preparar datos
        productos = [p[0][:25] + '...' if len(p[0]) > 25 else p[0] for p in productos_top[:10]]
        cantidades = [p[1] for p in productos_top[:10]]
        colores = plt.cm.Set3(range(len(productos)))
        
        # Crear gráfico de barras horizontales
        bars = ax.barh(productos, cantidades, color=colores, edgecolor='black', linewidth=0.5)
        
        # Personalizar
        ax.set_xlabel('Cantidad Vendida', fontsize=12, fontweight='bold')
        ax.set_ylabel('Productos', fontsize=12, fontweight='bold')
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        
        # Añadir valores en las barras
        for bar, cantidad in zip(bars, cantidades):
            width = bar.get_width()
            ax.text(width + 0.1, bar.get_y() + bar.get_height()/2, 
                   f'{cantidad:.1f}', ha='left', va='center', fontweight='bold')
        
        # Mejorar apariencia
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='x', alpha=0.3)
        ax.set_axisbelow(True)
        
        plt.tight_layout()
        
        # Mostrar en tkinter
        canvas = FigureCanvasTkAgg(fig, self.grafico_frame)
        canvas.draw()
        canvas.get_tk_widget().grid(row=1, column=0, padx=20, pady=20, sticky="nsew")

    # ==================== MÉTODOS FUNCIONALES ====================

    def verificar_carpetas_inicio(self):
        """Verifica las carpetas al inicio en un hilo separado"""
        def verificar():
            try:
                hoy = datetime.now().date()
                dias = {
                    "ayer": hoy - timedelta(days=1),
                    "hoy": hoy,
                    "mañana": hoy + timedelta(days=1)
                }
                
                for nombre, fecha in dias.items():
                    carpeta = os.path.join(BASE_PATH, fecha.strftime("%Y%m%d"))
                    if not os.path.exists(carpeta):
                        os.makedirs(carpeta)
            except Exception as e:
                print(f"Error verificando carpetas: {e}")
        
        threading.Thread(target=verificar, daemon=True).start()

    def analizar_dia_actual(self):
        """Analiza el día actual"""
        hoy = datetime.now().strftime("%Y%m%d")
        self.mostrar_analisis_dia()
        self.fecha_analisis_dia.delete(0, tk.END)
        self.fecha_analisis_dia.insert(0, hoy)
        self.analizar_dia_interfaz()

    def generar_extracto_fecha(self):
        """Genera extracto para la fecha especificada"""
        fecha = self.fecha_extracto.get().strip()
        if not fecha:
            messagebox.showerror("Error", "Por favor ingrese una fecha")
            return
        
        def tarea():
            try:
                ventas = self.obtener_ventas_por_fecha(fecha)
                if not ventas:
                    self.mostrar_resultado_extracto("❌ No se encontraron ventas para esta fecha")
                    return
                
                total_dia = sum(self.convertir_total_a_float(v["total"]) for v in ventas if v["total"])
                
                resultado = f"📋 EXTRACTO DE VENTAS - {fecha}\n\n"
                resultado += f"📊 Total de boletas: {len(ventas)}\n"
                resultado += f"💰 Total vendido: S/. {total_dia:.2f}\n\n"
                resultado += "📄 Detalle de boletas:\n"
                resultado += "-" * 50 + "\n"
                
                for v in ventas:
                    resultado += f"• {v['boleta']} - {v['fecha']} - {v['total']}\n"
                
                self.mostrar_resultado_extracto(resultado)
                
            except Exception as e:
                self.mostrar_resultado_extracto(f"❌ Error: {str(e)}")
        
        threading.Thread(target=tarea, daemon=True).start()

    def analizar_dia_interfaz(self):
        """Analiza un día específico desde la interfaz"""
        fecha = self.fecha_analisis_dia.get().strip()
        if not fecha:
            messagebox.showerror("Error", "Por favor ingrese una fecha")
            return
        
        def tarea():
            try:
                ventas = self.obtener_ventas_por_fecha(fecha)
                if not ventas:
                    self.mostrar_resultado_analisis_dia("❌ No se encontraron ventas para esta fecha")
                    return
                
                total_dia = sum(self.convertir_total_a_float(v["total"]) for v in ventas if v["total"])
                productos_top = self.analizar_productos_mas_vendidos(ventas)
                
                # Limpiar frame de resultados
                for widget in self.resultado_analisis_dia.winfo_children():
                    widget.destroy()
                
                # Mostrar estadísticas
                stats_frame = ctk.CTkFrame(self.resultado_analisis_dia, corner_radius=10, fg_color="white")
                stats_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
                stats_frame.grid_columnconfigure((0, 1, 2), weight=1)
                
                stats_data = [
                    ("📈 Boletas", len(ventas), "#3498db"),
                    ("💰 Total", f"S/. {total_dia:.2f}", "#27ae60"),
                    ("📅 Fecha", datetime.strptime(fecha, "%Y%m%d").strftime("%d/%m/%Y"), "#e67e22")
                ]
                
                for i, (titulo, valor, color) in enumerate(stats_data):
                    stat_card = ctk.CTkFrame(stats_frame, fg_color=color, corner_radius=8)
                    stat_card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
                    
                    ctk.CTkLabel(
                        stat_card,
                        text=titulo,
                        font=ctk.CTkFont(size=12, weight="bold"),
                        text_color="white"
                    ).pack(pady=(10, 5))
                    
                    ctk.CTkLabel(
                        stat_card,
                        text=str(valor),
                        font=ctk.CTkFont(size=16, weight="bold"),
                        text_color="white"
                    ).pack(pady=(5, 10))
                
                # Mostrar productos más vendidos
                if productos_top:
                    productos_frame = ctk.CTkFrame(self.resultado_analisis_dia, corner_radius=10, fg_color="white")
                    productos_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
                    
                    ctk.CTkLabel(
                        productos_frame,
                        text="🏆 Productos Más Vendidos",
                        font=ctk.CTkFont(size=16, weight="bold"),
                        text_color="#2c3e50"
                    ).pack(pady=10)
                    
                    for i, (producto, cantidad) in enumerate(productos_top[:5], 1):
                        producto_text = f"{i}. {producto}: {cantidad:.1f} unidades"
                        ctk.CTkLabel(
                            productos_frame,
                            text=producto_text,
                            font=ctk.CTkFont(size=12),
                            text_color="#2c3e50"
                        ).pack(pady=2)
                
            except Exception as e:
                self.mostrar_resultado_analisis_dia(f"❌ Error: {str(e)}")
        
        threading.Thread(target=tarea, daemon=True).start()

    def analizar_mes_interfaz(self):
        """Analiza un mes específico desde la interfaz"""
        anio = self.anio_analisis.get().strip()
        mes = self.mes_analisis.get().strip()
        
        if not anio or not mes:
            messagebox.showerror("Error", "Por favor ingrese año y mes")
            return
        
        def tarea():
            try:
                ventas_mes = self.obtener_ventas_por_mes(anio, mes)
                if not ventas_mes:
                    self.mostrar_resultado_analisis_mes("❌ No se encontraron ventas para este mes")
                    return
                
                total_mes = sum(self.convertir_total_a_float(v["total"]) for v in ventas_mes if v["total"])
                fechas_unicas = set(v["fecha"] for v in ventas_mes if v["fecha"])
                dias_con_ventas = len(fechas_unicas)
                promedio_diario = total_mes / dias_con_ventas if dias_con_ventas > 0 else 0
                productos_top = self.analizar_productos_mas_vendidos(ventas_mes)
                
                # Limpiar frame de resultados
                for widget in self.resultado_analisis_mes.winfo_children():
                    widget.destroy()
                
                # Mostrar estadísticas mensuales
                stats_frame = ctk.CTkFrame(self.resultado_analisis_mes, corner_radius=10, fg_color="white")
                stats_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
                stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
                
                stats_data = [
                    ("📈 Boletas", len(ventas_mes), "#3498db"),
                    ("💰 Total Mes", f"S/. {total_mes:.2f}", "#27ae60"),
                    ("📅 Días Ventas", dias_con_ventas, "#e67e22"),
                    ("📊 Promedio Dia", f"S/. {promedio_diario:.2f}", "#9b59b6")
                ]
                
                for i, (titulo, valor, color) in enumerate(stats_data):
                    stat_card = ctk.CTkFrame(stats_frame, fg_color=color, corner_radius=8)
                    stat_card.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")
                    
                    ctk.CTkLabel(
                        stat_card,
                        text=titulo,
                        font=ctk.CTkFont(size=10, weight="bold"),
                        text_color="white"
                    ).pack(pady=(8, 3))
                    
                    ctk.CTkLabel(
                        stat_card,
                        text=str(valor),
                        font=ctk.CTkFont(size=12, weight="bold"),
                        text_color="white"
                    ).pack(pady=(3, 8))
                
                # Mostrar productos más vendidos del mes
                if productos_top:
                    productos_frame = ctk.CTkFrame(self.resultado_analisis_mes, corner_radius=10, fg_color="white")
                    productos_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
                    
                    ctk.CTkLabel(
                        productos_frame,
                        text="🏆 Productos Más Vendidos del Mes",
                        font=ctk.CTkFont(size=16, weight="bold"),
                        text_color="#2c3e50"
                    ).pack(pady=10)
                    
                    for i, (producto, cantidad) in enumerate(productos_top[:8], 1):
                        producto_text = f"{i}. {producto}: {cantidad:.1f} unidades"
                        ctk.CTkLabel(
                            productos_frame,
                            text=producto_text,
                            font=ctk.CTkFont(size=12),
                            text_color="#2c3e50"
                        ).pack(pady=2)
                
            except Exception as e:
                self.mostrar_resultado_analisis_mes(f"❌ Error: {str(e)}")
        
        threading.Thread(target=tarea, daemon=True).start()

    def mostrar_resultado_extracto(self, texto):
        """Muestra resultado en el área de texto del extracto"""
        self.after(0, lambda: self.resultado_extracto.delete("1.0", tk.END))
        self.after(0, lambda: self.resultado_extracto.insert("1.0", texto))

    def mostrar_resultado_analisis_dia(self, texto):
        """Muestra resultado en el análisis de día"""
        def actualizar():
            for widget in self.resultado_analisis_dia.winfo_children():
                widget.destroy()
            ctk.CTkLabel(
                self.resultado_analisis_dia,
                text=texto,
                font=ctk.CTkFont(size=12),
                text_color="#2c3e50"
            ).pack(pady=20)
        
        self.after(0, actualizar)

    def mostrar_resultado_analisis_mes(self, texto):
        """Muestra resultado en el análisis de mes"""
        def actualizar():
            for widget in self.resultado_analisis_mes.winfo_children():
                widget.destroy()
            ctk.CTkLabel(
                self.resultado_analisis_mes,
                text=texto,
                font=ctk.CTkFont(size=12),
                text_color="#2c3e50"
            ).pack(pady=20)
        
        self.after(0, actualizar)

    def salir_aplicacion(self):
        """Cierra la aplicación"""
        if messagebox.askokcancel("Salir", "¿Está seguro que desea salir?"):
            self.destroy()

    # ==================== MÉTODOS DE EXTRACCIÓN ====================

    def obtener_ventas_por_fecha(self, fecha):
        """Obtiene ventas por fecha"""
        carpeta = os.path.join(BASE_PATH, fecha)
        ventas = []
        
        if os.path.exists(carpeta):
            for archivo in os.listdir(carpeta):
                if archivo.lower().endswith(".pdf") and not archivo.startswith("extracto_"):
                    ruta = os.path.join(carpeta, archivo)
                    datos = self.extraer_datos_boleta(ruta)
                    if datos:
                        ventas.append(datos)
        return ventas

    def obtener_ventas_por_mes(self, anio, mes):
        """Obtiene ventas por mes"""
        ventas_mes = []
        for carpeta in os.listdir(BASE_PATH):
            if carpeta.startswith(f"{anio}{int(mes):02d}"):
                ruta_carpeta = os.path.join(BASE_PATH, carpeta)
                if os.path.isdir(ruta_carpeta):
                    ventas_dia = self.obtener_ventas_por_fecha(carpeta)
                    ventas_mes.extend(ventas_dia)
        return ventas_mes

    def extraer_datos_boleta(self, ruta_pdf):
        """Extrae datos de boleta PDF"""
        try:
            with pdfplumber.open(ruta_pdf) as pdf:
                texto = ""
                for pagina in pdf.pages:
                    texto += pagina.extract_text() + "\n"
            
            datos = {
                "archivo": os.path.basename(ruta_pdf), 
                "fecha": "", 
                "boleta": "", 
                "total": "",
                "productos": []
            }
            
            lineas = texto.splitlines()
            for linea in lineas:
                if linea.startswith("Fecha:"):
                    datos["fecha"] = linea.replace("Fecha:", "").strip()
                elif linea.startswith("Boleta:"):
                    datos["boleta"] = linea.replace("Boleta:", "").strip()
                elif linea.startswith("TOTAL:"):
                    datos["total"] = linea.replace("TOTAL:", "").strip()
                elif any(palabra in linea.lower() for palabra in ['mts', 'metro', 'tel', 'tela', 'unid', 'unidad']):
                    datos["productos"].append(linea.strip())
            
            return datos
        except Exception as e:
            print(f"Error leyendo {ruta_pdf}: {e}")
            return None

    def convertir_total_a_float(self, total_str):
        """Convierte total a float de forma segura"""
        if not total_str:
            return 0.0
        try:
            total_limpio = total_str.replace("S/.", "").replace(" ", "").strip()
            total_limpio = ''.join(c for c in total_limpio if c.isdigit() or c in ['.', ','])
            total_limpio = total_limpio.replace(',', '.')
            return float(total_limpio) if total_limpio else 0.0
        except (ValueError, TypeError):
            return 0.0

    def analizar_productos_mas_vendidos(self, ventas):
        """Analiza productos más vendidos"""
        todos_productos = []
        for venta in ventas:
            for producto_texto in venta.get('productos', []):
                producto = self.extraer_productos_desde_texto(producto_texto)
                if producto:
                    todos_productos.append(producto)
        
        if not todos_productos:
            return []
        
        ventas_por_producto = {}
        for producto in todos_productos:
            nombre = producto['producto']
            cantidad = producto['cantidad']
            ventas_por_producto[nombre] = ventas_por_producto.get(nombre, 0) + cantidad
        
        return sorted(ventas_por_producto.items(), key=lambda x: x[1], reverse=True)[:10]

    def extraer_productos_desde_texto(self, texto_producto):
        """Extrae información de productos desde texto"""
        try:
            partes = texto_producto.split()
            if len(partes) >= 3:
                cantidad = partes[0]
                producto = ' '.join(partes[1:-2])
                precio = partes[-1]
                return {
                    'cantidad': float(cantidad),
                    'producto': producto,
                    'precio': precio
                }
            return None
        except:
            return None

if __name__ == "__main__":
    app = SistemaVentasApp()
    app.mainloop()