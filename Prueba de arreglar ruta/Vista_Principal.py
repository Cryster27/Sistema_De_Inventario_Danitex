import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import sys

# Configuración de colores y estilo
COLOR_PRIMARIO = "#2C3E50"      # Azul oscuro elegante
COLOR_SECUNDARIO = "#3498DB"    # Azul brillante
COLOR_TERCIARIO = "#E74C3C"     # Rojo coral
COLOR_EXITO = "#27AE60"         # Verde éxito
COLOR_ADVERTENCIA = "#F39C12"   # Naranja
COLOR_FONDO = "#ECF0F1"         # Gris claro
COLOR_CARD = "#FFFFFF"          # Blanco
COLOR_TEXTO = "#2C3E50"         # Texto oscuro
COLOR_TEXTO_CLARO = "#7F8C8D"   # Texto gris

def resource_path(relative_path):
    """Obtiene la ruta correcta para archivos en el .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class VentanaPrincipal:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Telas DANITEX S.A.C.")
        self.root.geometry("1000x700")
        self.root.configure(bg=COLOR_FONDO)
        self.root.resizable(True, True)
        
        # Maximizar la ventana al iniciar
        self.root.state('zoomed') 
        
        # Centrar la ventana
        #self.centrar_ventana()
        
        # icono
        self.root.iconbitmap(resource_path("icono.ico"))
        
        self.setup_ui()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        ancho = self.root.winfo_width()
        alto = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.root.winfo_screenheight() // 2) - (alto // 2)
        self.root.geometry(f"{ancho}x{alto}+{x}+{y}")
        
    def setup_ui(self):
        # Frame principal con gradiente
        main_frame = tk.Frame(self.root, bg=COLOR_FONDO)
        main_frame.pack(fill="both", expand=True)
        
        # Header con gradiente
        self.crear_header(main_frame)
        
        # Contenido principal
        self.crear_contenido_principal(main_frame)
        
        # Footer
        self.crear_footer(main_frame)
        
    def crear_header(self, parent):
        header_frame = tk.Frame(parent, bg=COLOR_PRIMARIO, height=120)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Logo y título
        logo_frame = tk.Frame(header_frame, bg=COLOR_PRIMARIO)
        logo_frame.pack(expand=True, fill="both")
        
        tk.Label(logo_frame, text="🏪", font=("Arial", 40), 
                bg=COLOR_PRIMARIO, fg="white").pack(pady=(10, 0))
        
        tk.Label(logo_frame, text="DANITEX S.A.C.", 
                font=("Arial", 24, "bold"), bg=COLOR_PRIMARIO, fg="white").pack(pady=(0, 5))
        
        tk.Label(logo_frame, text="Sistema Integral de Gestion Comercial", 
                font=("Arial", 12), bg=COLOR_PRIMARIO, fg="#BDC3C7").pack(pady=(0, 15))
        
    def crear_contenido_principal(self, parent):
        contenido_frame = tk.Frame(parent, bg=COLOR_FONDO)
        contenido_frame.pack(fill="both", expand=True, padx=40, pady=40)
        
        # Título de bienvenida
        welcome_frame = tk.Frame(contenido_frame, bg=COLOR_FONDO)
        welcome_frame.pack(fill="x", pady=(0, 30))
        
        tk.Label(welcome_frame, text="🎯 ¿Que te gustaria hacer hoy?", 
                font=("Arial", 20, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack()
        
        tk.Label(welcome_frame, text="Selecciona una opcion para comenzar", 
                font=("Arial", 12), bg=COLOR_FONDO, fg=COLOR_TEXTO_CLARO).pack(pady=5)
        
        # Contenedor de botones
        botones_frame = tk.Frame(contenido_frame, bg=COLOR_FONDO)
        botones_frame.pack(fill="both", expand=True)
        
        # Crear botones principales
        self.crear_botones_principales(botones_frame)
        
        # Panel de estadísticas rápidas
        self.crear_panel_estadisticas(contenido_frame)
        
    def crear_botones_principales(self, parent):
        # Frame para organizar los botones en grid
        grid_frame = tk.Frame(parent, bg=COLOR_FONDO)
        grid_frame.pack(expand=True)
        
        # Configuración de botones
        botones_config = [
            {
                "texto": "🛒 MODULO DE VENTAS",
                "descripcion": "Procesar ventas, gestionar carrito y generar boletas",
                "comando": self.abrir_modulo_ventas,
                "color": COLOR_EXITO,
                "icono": "🛒"
            },
            {
                "texto": "📊 ANALISIS DE VENTAS",
                "descripcion": "Reportes detallados, graficos y estadísticas avanzadas",
                "comando": self.abrir_analisis_ventas,
                "color": COLOR_SECUNDARIO,
                "icono": "📊"
            },
            {
                "texto": "📦 ACTUALIZAR INVENTARIO",
                "descripcion": "Gestionar productos, stock y precios del inventario",
                "comando": self.abrir_gestion_inventario,
                "color": COLOR_ADVERTENCIA,
                "icono": "📦"
            }
        ]
        
        # crear botones en grid 1x3
        for i, config in enumerate(botones_config):
            btn_frame = tk.Frame(grid_frame, bg=COLOR_FONDO)
            btn_frame.grid(row=0, column=i, padx=15, pady=10)
            
            self.crear_boton_modulo(btn_frame, config)
    
    def crear_boton_modulo(self, parent, config):
        # Frame del botón con efecto de card
        card_frame = tk.Frame(parent, bg=COLOR_CARD, relief="raised", bd=2, 
                             highlightbackground="#E0E0E0", highlightthickness=1)
        card_frame.pack(padx=10, pady=10)
        
        # Efecto hover
        def on_enter(e):
            card_frame.configure(relief="sunken", bg="#F8F9F9")
            card_frame.configure(highlightbackground=config["color"])
            
        def on_leave(e):
            card_frame.configure(relief="raised", bg=COLOR_CARD)
            card_frame.configure(highlightbackground="#E0E0E0")
        
        card_frame.bind("<Enter>", on_enter)
        card_frame.bind("<Leave>", on_leave)
        
        # Icono grande
        icono_frame = tk.Frame(card_frame, bg=config["color"], height=80, width=200)
        icono_frame.pack(fill="x", padx=0, pady=0)
        icono_frame.pack_propagate(False)
        
        tk.Label(icono_frame, text=config["icono"], font=("Arial", 30), 
                bg=config["color"], fg="white").pack(expand=True)
        
        # Contenido del botón
        content_frame = tk.Frame(card_frame, bg=COLOR_CARD, padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)
        
        # Título
        tk.Label(content_frame, text=config["texto"], 
                font=("Arial", 14, "bold"), bg=COLOR_CARD, fg=COLOR_TEXTO,
                wraplength=200, justify="center").pack(pady=(0, 10))
        
        # Descripción
        tk.Label(content_frame, text=config["descripcion"], 
                font=("Arial", 9), bg=COLOR_CARD, fg=COLOR_TEXTO_CLARO,
                wraplength=200, justify="center").pack(pady=(0, 15))
        
        # Botón de acción
        btn_accion = tk.Button(content_frame, text="🚀 Acceder", 
                              command=config["comando"],
                              bg=config["color"], fg="white", 
                              font=("Arial", 11, "bold"),
                              relief="flat", bd=0,
                              width=15, height=1)
        btn_accion.pack(pady=5)
        
        # Efectos hover para el botón
        def btn_on_enter(e):
            btn_accion.configure(bg=self.aumentar_brillo(config["color"]))
            
        def btn_on_leave(e):
            btn_accion.configure(bg=config["color"])
            
        btn_accion.bind("<Enter>", btn_on_enter)
        btn_accion.bind("<Leave>", btn_on_leave)
        
    def crear_panel_estadisticas(self, parent):
        stats_frame = tk.Frame(parent, bg=COLOR_CARD, relief="groove", bd=2)
        stats_frame.pack(fill="x", pady=(20, 0))
        
        # Título del panel
        tk.Label(stats_frame, text="📈 ESTADO DEL SISTEMA", 
                font=("Arial", 12, "bold"), bg=COLOR_CARD, fg=COLOR_TEXTO).pack(pady=15)
        
        # Estadísticas
        stats_grid = tk.Frame(stats_frame, bg=COLOR_CARD)
        stats_grid.pack(fill="x", padx=20, pady=10)
        
        estadisticas = [
            ("🟢 Sistema", "Conectado y listo"),
            ("📁 Base de datos", "Operativa"),
            ("🛒 Ventas hoy", "0 transacciones"),
            ("📦 Inventario", "Productos cargados"),
            ("📊 Reportes", "Disponibles"),
            ("🔒 Seguridad", "Activa")
        ]
        
        for i, (icono, texto) in enumerate(estadisticas):
            row = i // 3
            col = i % 3
            
            stat_frame = tk.Frame(stats_grid, bg=COLOR_CARD)
            stat_frame.grid(row=row, column=col, padx=15, pady=8, sticky="w")
            
            tk.Label(stat_frame, text=icono, font=("Arial", 12), 
                    bg=COLOR_CARD, fg=COLOR_TEXTO).pack(side="left")
            tk.Label(stat_frame, text=texto, font=("Arial", 10), 
                    bg=COLOR_CARD, fg=COLOR_TEXTO_CLARO).pack(side="left", padx=(5, 0))
    
    def crear_footer(self, parent):
        footer_frame = tk.Frame(parent, bg=COLOR_PRIMARIO, height=60)
        footer_frame.pack(fill="x", side="bottom")
        footer_frame.pack_propagate(False)
        
        # Información del footer
        info_frame = tk.Frame(footer_frame, bg=COLOR_PRIMARIO)
        info_frame.pack(expand=True, fill="both")
        
        tk.Label(info_frame, text="Desarrollado por Cristopher Cabrera", 
                font=("Arial", 10), bg=COLOR_PRIMARIO, fg="#BDC3C7").pack(side="left", padx=20)
        
        # Botón de salida
        btn_salir = tk.Button(info_frame, text="🚪 Salir", command=self.salir,
                             bg=COLOR_TERCIARIO, fg="white", font=("Arial", 9, "bold"),
                             relief="flat", bd=0, width=10)
        btn_salir.pack(side="right", padx=20)
        
        # Efecto hover para botón salir
        def on_enter(e):
            btn_salir.configure(bg="#C0392B")
            
        def on_leave(e):
            btn_salir.configure(bg=COLOR_TERCIARIO)
            
        btn_salir.bind("<Enter>", on_enter)
        btn_salir.bind("<Leave>", on_leave)
    
    def aumentar_brillo(self, color_hex):
        """Aumenta el brillo de un color hexadecimal"""
        try:
            r = int(color_hex[1:3], 16)
            g = int(color_hex[3:5], 16)
            b = int(color_hex[5:7], 16)
            
            r = min(255, int(r * 1.2))
            g = min(255, int(g * 1.2))
            b = min(255, int(b * 1.2))
            
            return f"#{r:02x}{g:02x}{b:02x}"
        except:
            return color_hex
    
    def abrir_modulo_ventas(self):
        """Abre el modulo de ventas"""
        try:
            # Intentar ejecutar el archivo de ventas
            ventas_script = "sistema_ventas.py"  # Ajusta el nombre según tu archivo
            if os.path.exists(ventas_script):
                subprocess.Popen([sys.executable, ventas_script])
                self.mostrar_mensaje("✅ Modulo de ventas iniciado")
            else:
                self.mostrar_error("El archivo de ventas no se encuentra disponible")
        except Exception as e:
            self.mostrar_error(f"No se pudo abrir el módulo de ventas: {str(e)}")
    
    def abrir_analisis_ventas(self):
        """Abre el modulo de analisis de ventas"""
        try:
            analisis_script = "analisis_ventas.py"
            if os.path.exists(analisis_script):
                subprocess.Popen([sys.executable, analisis_script])
                self.mostrar_mensaje("✅ Modulo de analisis iniciado")
            else:
                self.mostrar_error("El archivo de análisis no se encuentra disponible")
        except Exception as e:
            self.mostrar_error(f"No se pudo abrir el módulo de análisis: {str(e)}")
    
    def abrir_gestion_inventario(self):
        """Abre el modulo de gestion de inventario"""
        try:
            # Por ahora, mostrar mensaje de que está en desarrollo
            #self.mostrar_mensaje("🔧 Módulo en desarrollo\nPróximamente disponible")
            
            # Cuando tengas el archivo, descomenta esto:
            inventario_script = "gestion_inventario.py"
            if os.path.exists(inventario_script):
                subprocess.Popen([sys.executable, inventario_script])
            else:
                self.mostrar_error("El archivo de inventario no se encuentra disponible")
            
        except Exception as e:
            self.mostrar_error(f"No se pudo abrir el módulo de inventario: {str(e)}")
    
    def salir(self):
        """Cierra la aplicacion"""
        if messagebox.askyesno("Salir", "¿Estas seguro de que quieres salir del sistema?"):
            self.root.quit()
            self.root.destroy()
    
    def mostrar_mensaje(self, mensaje):
        """Muestra un mensaje de informacion"""
        messagebox.showinfo("Sistema", mensaje)
    
    def mostrar_error(self, mensaje):
        """Muestra un mensaje de error"""
        messagebox.showerror("Error", mensaje)

def main():
    root = tk.Tk()
    
    try:
        root.iconbitmap(resource_path("icono.ico"))  
    except:
        pass
    
    app = VentanaPrincipal(root)
    root.mainloop()

if __name__ == "__main__":
    main()