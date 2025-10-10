import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime
import os
from decimal import Decimal

import sys

COLOR_PRIMARIO = "#2C3E50"      # Azul oscuro elegante
COLOR_SECUNDARIO = "#3498DB"    # Azul brillante
COLOR_TERCIARIO = "#E74C3C"     # Rojo coral
COLOR_EXITO = "#27AE60"         # Verde éxito
COLOR_ADVERTENCIA = "#F39C12"   # Naranja
COLOR_FONDO = "#ECF0F1"         # Gris claro
COLOR_CARD = "#FFFFFF"          # Blanco
COLOR_TEXTO = "#2C3E50"         # Texto oscuro
COLOR_TEXTO_CLARO = "#7F8C8D"   # Texto gris


try:
    conexion = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="",
        database="negocio_telas"
    )
    cursor = conexion.cursor(dictionary=True)
    
    # tabla si un caso no existe
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(100) NOT NULL,
            stock DECIMAL(10,2) NOT NULL,
            precio DECIMAL(10,2) NOT NULL
        )
    """)
    
    # insertar datos de ejemplo si la tabla esta vacia
    cursor.execute("SELECT COUNT(*) as count FROM productos")
    if cursor.fetchone()["count"] == 0:
        productos_ejemplo = [
            ("Ejemplo_1", 50.5, 45.90),
            ("Ejemplo_2", 100.0, 28.50),
            ("Ejemplo_3", 30.25, 52.75),
            ("Ejemplo_4", 25.75, 68.90),
            ("Ejemplo_5", 40.0, 32.80),
            ("Ejemplo_6", 15.5, 85.40),
            ("Ejemplo_7", 60.0, 22.30),
            ("Ejemplo_8", 80.25, 18.90)
        ]
        cursor.executemany("INSERT INTO productos (nombre, stock, precio) VALUES (%s, %s, %s)", productos_ejemplo)
        conexion.commit()
    
except mysql.connector.Error as err:
    messagebox.showerror("Error de Base de Datos", f"No se pudo conectar a la base de datos:\n{err}")
    exit()

def resource_path(relative_path):
    """Obtiene la ruta correcta para archivos en el .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

carrito = []
precio_especial_activo = False
precio_original = None

# --- Funciones mejoradas ---
def convertir_decimal(valor):
    """Convierte valores Decimal de MySQL a float de Python"""
    if isinstance(valor, Decimal):
        return float(valor)
    return valor

def cargar_productos():
    """Carga los productos en la tabla con estilo"""
    for fila in tree.get_children():
        tree.delete(fila)
    cursor.execute("SELECT * FROM productos")
    for producto in cursor.fetchall():
        # Convertir Decimal a float para mostrar
        stock_convertido = convertir_decimal(producto["stock"])
        precio_convertido = convertir_decimal(producto["precio"])
        
        tree.insert("", "end", values=(
            producto["id"], 
            producto["nombre"], 
            f"{stock_convertido:.2f}",  # Mostrar stock con 2 decimales
            f"S/. {precio_convertido:.2f}"
        ))

def buscar_producto():
    """Busca el producto por ID y autocompleta"""
    global precio_original
    
    pid = entry_id.get().strip()
    if not pid.isdigit():
        messagebox.showwarning("Error", "🎯 Ingrese un ID valido")
        return
    
    cursor.execute("SELECT * FROM productos WHERE id = %s", (pid,))
    producto = cursor.fetchone()
    
    if producto:
        # Convertir Decimal a float
        stock_convertido = convertir_decimal(producto["stock"])
        precio_convertido = convertir_decimal(producto["precio"])
        
        # Habilitar y limpiar campos
        for entry in [entry_nombre, entry_precio, entry_stock]:
            entry.config(state="normal")
            entry.delete(0, tk.END)
        
        entry_nombre.insert(0, producto["nombre"])
        entry_precio.insert(0, f"{precio_convertido:.2f}")
        entry_stock.insert(0, f"{stock_convertido:.2f}")  # mostrar stock con decimales
        
        precio_original = precio_convertido
        
        # Configurar estado readonly
        entry_nombre.config(state="readonly")
        entry_stock.config(state="readonly")
        
        # Configurar precio según modo
        if precio_especial_activo:
            entry_precio.config(state="normal", bg="#FEF9E7", fg=COLOR_ADVERTENCIA, 
                              font=("Arial", 10, "bold"))
            btn_venta_especial.config(text="🔁 Precio Normal", bg=COLOR_TERCIARIO, 
                                    fg="white")
        else:
            entry_precio.config(state="readonly", bg="#EAFAF1", fg=COLOR_EXITO,
                              font=("Arial", 10, "bold"))
            btn_venta_especial.config(text="⭐ Venta Especial", bg=COLOR_ADVERTENCIA, 
                                    fg="white")
            
        # Mostrar notificación de éxito
        label_estado.config(text=f"✅ Producto encontrado: {producto['nombre']}", 
                          fg=COLOR_EXITO)
    else:
        messagebox.showerror("Error", "❌ Producto no encontrado")
        label_estado.config(text="❌ Producto no encontrado", fg=COLOR_TERCIARIO)

def activar_venta_especial():
    """Activa/Desactiva el modo venta especial"""
    global precio_especial_activo
    
    if not entry_id.get():
        messagebox.showwarning("Error", "🔍 Primero busque un producto")
        return
    
    precio_especial_activo = not precio_especial_activo
    
    if precio_especial_activo:
        entry_precio.config(state="normal", bg="#FEF9E7", fg=COLOR_ADVERTENCIA)
        btn_venta_especial.config(text="🔁 Precio Normal", bg=COLOR_TERCIARIO)
        label_estado.config(text="⭐ MODO VENTA ESPECIAL ACTIVADO - Puede modificar el precio", 
                          fg=COLOR_ADVERTENCIA)
    else:
        entry_precio.config(state="readonly", bg="#EAFAF1", fg=COLOR_EXITO)
        btn_venta_especial.config(text="⭐ Venta Especial", bg=COLOR_ADVERTENCIA)
        if precio_original:
            entry_precio.config(state="normal")
            entry_precio.delete(0, tk.END)
            entry_precio.insert(0, f"{precio_original:.2f}")
            entry_precio.config(state="readonly")
        label_estado.config(text="✅ Modo normal activado", fg=COLOR_EXITO)

def validar_decimal(valor):
    """Valida si el valor es un decimal válido"""
    try:
        float(valor)
        return True
    except ValueError:
        return False

def agregar_carrito():
    """Agrega producto al carrito"""
    global precio_especial_activo
    
    pid = entry_id.get()
    cantidad_texto = entry_cantidad.get().strip()

    if not pid.isdigit():
        messagebox.showwarning("Error", "❌ ID debe ser un número válido")
        return

    if not cantidad_texto or not validar_decimal(cantidad_texto):
        messagebox.showwarning("Error", "❌ Cantidad debe ser un número válido (ej: 2.5)")
        return

    cantidad = float(cantidad_texto)
    if cantidad <= 0:
        messagebox.showwarning("Error", "❌ La cantidad debe ser mayor a 0")
        return

    cursor.execute("SELECT * FROM productos WHERE id = %s", (pid,))
    producto = cursor.fetchone()

    if not producto:
        messagebox.showerror("Error", "❌ Producto no encontrado")
        return

    # convertir decimal a float para comparacioon
    stock_actual = convertir_decimal(producto["stock"])
    precio_base = convertir_decimal(producto["precio"])

    if stock_actual < cantidad:
        messagebox.showwarning("Stock insuficiente", 
                             f"⚠️ Stock insuficiente\nDisponible: {stock_actual:.2f} kilos")
        return

    # Obtener precio
    if precio_especial_activo:
        try:
            precio_venta = float(entry_precio.get())
            if precio_venta < 0:
                messagebox.showwarning("Error", "❌ El precio no puede ser negativo")
                return
        except ValueError:
            messagebox.showwarning("Error", "❌ Ingrese un precio válido")
            return
    else:
        precio_venta = precio_base

    total = cantidad * precio_venta
    
    # Agregar al carrito
    item_carrito = {
        "id": producto["id"], 
        "nombre": producto["nombre"], 
        "cantidad": cantidad, 
        "precio": precio_venta, 
        "total": total,
        "precio_original": precio_base,
        "es_especial": precio_especial_activo
    }
    
    carrito.append(item_carrito)
    actualizar_carrito()
    entry_cantidad.delete(0, tk.END)
    
    # Feedback visual
    label_estado.config(text=f"✅ {cantidad:.2f} x {producto['nombre']} agregado al carrito", 
                      fg=COLOR_EXITO)
    
    if precio_especial_activo:
        activar_venta_especial()

def actualizar_carrito():
    """rrefresca la tabla del carrito con estilo"""
    for fila in tree_carrito.get_children():
        tree_carrito.delete(fila)
    
    total_general = 0
    for item in carrito:
        nombre = f"⭐ {item['nombre']}" if item["es_especial"] else item["nombre"]
        
        tree_carrito.insert("", "end", values=(
            item["id"], 
            nombre, 
            f"{item['cantidad']:.2f}",  # Mostrar cantidad con decimales
            f"S/. {item['precio']:.2f}", 
            f"S/. {item['total']:.2f}"
        ))
        total_general += item["total"]
    
    label_total.config(text=f"💰 Total: S/. {total_general:.2f}")
    
    # Actualizar contador del carrito
    btn_finalizar.config(text=f"Finalizar Venta ({len(carrito)})")

def generar_boleta(carrito, total):
    """Genera un PDF con diseño mejorado"""
    ruta_boletas = os.path.join(os.path.expanduser("~"), "Desktop", "Boletas_Negocio_Telas")
    if not os.path.exists(ruta_boletas):
        os.makedirs(ruta_boletas)

    fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    archivo_pdf = os.path.join(ruta_boletas, f"boleta_{fecha_str}.pdf")

    c = canvas.Canvas(archivo_pdf, pagesize=letter)
    width, height = letter
    
    # Fondo decorativo
    c.setFillColorRGB(0.9, 0.95, 1.0)
    c.rect(0, height-100, width, 100, fill=1)
    
    # Encabezado
    c.setFont("Helvetica-Bold", 20)
    c.setFillColorRGB(0.2, 0.4, 0.6)  # Azul oscuro
    c.drawString(100, height-50, "💎 DANITEX 💎")
    
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    c.drawString(100, height-70, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    c.drawString(100, height-85, f"Boleta: B{fecha_str}")
    
    # Línea separadora
    c.setStrokeColorRGB(0.8, 0.8, 0.8)
    c.line(50, height-100, width-50, height-100)
    
    # Tabla
    y = height - 130
    c.setFont("Helvetica-Bold", 11)
    c.setFillColorRGB(0.2, 0.2, 0.2)
    c.drawString(50, y, "ID")
    c.drawString(80, y, "PRODUCTO")
    c.drawString(300, y, "CANT.")
    c.drawString(350, y, "PRECIO")
    c.drawString(450, y, "SUBTOTAL")
    
    c.setStrokeColorRGB(0.7, 0.7, 0.7)
    c.line(50, y-5, width-50, y-5)
    
    # Productos
    y -= 25
    c.setFont("Helvetica", 10)
    for item in carrito:
        if item.get('es_especial', False):
            c.setFillColorRGB(0.8, 0.2, 0.2)  # rojo para los especiales XD
        else:
            c.setFillColorRGB(0.2, 0.2, 0.2)  # Negro chinchano normal
            
        c.drawString(50, y, str(item["id"]))
        
        nombre = item["nombre"]
        if item.get('es_especial', False):
            nombre = f"⭐ {nombre}"
        nombre = nombre[:25] + "..." if len(nombre) > 25 else nombre
        c.drawString(80, y, nombre)
        
        c.drawString(300, y, f"{item['cantidad']:.2f}")  # Mmstrar cantidad con decimales
        c.drawString(350, y, f"S/. {item['precio']:.2f}")
        c.drawString(450, y, f"S/. {item['total']:.2f}")
        y -= 20
        
        if y < 100:
            c.showPage()
            y = height - 50

    # Total
    c.setFont("Helvetica-Bold", 14)
    c.setFillColorRGB(0.2, 0.6, 0.3)  # Verde
    c.drawString(350, y-30, "TOTAL:")
    c.drawString(450, y-30, f"S/. {total:.2f}")
    
    # Pie de página
    c.setFont("Helvetica-Oblique", 9)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawString(50, 50, "✨ Gracias por su preferencia - Vuelva pronto ✨")
    
    c.save()
    return archivo_pdf

def finalizar_venta():
    """Procesa la venta con confirmación"""
    if not carrito:
        messagebox.showwarning("Carrito vacío", "🛒 Agregue productos antes de finalizar")
        return
    
    # Confirmación
    total_general = sum(item["total"] for item in carrito)
    confirmar = messagebox.askyesno(
        "Confirmar Venta", 
        f"¿Está seguro de finalizar la venta?\n\n"
        f"📦 Productos: {len(carrito)}\n"
        f"💰 Total: S/. {total_general:.2f}\n\n"
        f"Esta acción no se puede deshacer."
    )
    
    if not confirmar:
        return
    
    # Verificar stock
    for item in carrito:
        cursor.execute("SELECT stock FROM productos WHERE id = %s", (item["id"],))
        stock_actual = convertir_decimal(cursor.fetchone()["stock"])
        if stock_actual < item["cantidad"]:
            messagebox.showwarning("Error", 
                                f"Stock insuficiente para {item['nombre']}\n"
                                f"Disponible: {stock_actual:.2f} kilos\n"
                                f"Solicitado: {item['cantidad']:.2f} kilos")
            return

    # Procesar venta
    for item in carrito:
        cursor.execute("SELECT stock FROM productos WHERE id = %s", (item["id"],))
        stock_actual = convertir_decimal(cursor.fetchone()["stock"])
        nuevo_stock = stock_actual - item["cantidad"]
        cursor.execute("UPDATE productos SET stock = %s WHERE id = %s", (nuevo_stock, item["id"]))
    
    conexion.commit()
    
    # Generar boleta
    archivo_pdf = generar_boleta(carrito, total_general)
    
    # Mensaje de éxito
    ventas_especiales = sum(1 for item in carrito if item.get('es_especial', False))
    mensaje_especial = f"\n⭐ Ventas especiales: {ventas_especiales}" if ventas_especiales > 0 else ""
    
    messagebox.showinfo(
        "✅ Venta Exitosa", 
        f"🎉 Venta procesada correctamente!\n\n"
        f"📊 Resumen:\n"
        f"• Productos vendidos: {len(carrito)}{mensaje_especial}\n"
        f"• Total recaudado: S/. {total_general:.2f}\n"
        f"• Boleta generada: ✓\n\n"
        f"📁 Guardado en:\n{archivo_pdf}"
    )
    
    # Limpiar
    carrito.clear()
    actualizar_carrito()
    cargar_productos()
    resetear_formulario()

def resetear_formulario():
    """Limpia el formulario"""
    global precio_especial_activo, precio_original
    precio_especial_activo = False
    precio_original = None
    
    for entry in [entry_id, entry_cantidad]:
        entry.delete(0, tk.END)
    
    for entry in [entry_nombre, entry_precio, entry_stock]:
        entry.config(state="normal")
        entry.delete(0, tk.END)
        entry.config(state="readonly")
    
    entry_precio.config(bg=COLOR_CARD, fg=COLOR_TEXTO)
    btn_venta_especial.config(text="⭐ Venta Especial", bg=COLOR_ADVERTENCIA)
    label_estado.config(text="👆 Busque un producto para comenzar", fg=COLOR_TEXTO_CLARO)

def eliminar_del_carrito():
    """Elimina producto del carrito"""
    seleccionado = tree_carrito.selection()
    if not seleccionado:
        messagebox.showwarning("Seleccionar", "🎯 Seleccione un producto del carrito")
        return
    
    for item in seleccionado:
        valores = tree_carrito.item(item)["values"]
        producto_id = int(valores[0])
        for i, producto in enumerate(carrito):
            if producto["id"] == producto_id:
                carrito.pop(i)
                break
        tree_carrito.delete(item)
    
    actualizar_carrito()
    label_estado.config(text="❌ Producto eliminado del carrito", fg=COLOR_TERCIARIO)

# --- Interfaz Moderna ---
ventana = tk.Tk()
ventana.title("Sistema de Telas DANITEX S.A.C.")
ventana.geometry("1200x700")
ventana.configure(bg=COLOR_FONDO)

# Icono
ventana.iconbitmap(resource_path("icono.ico"))

# Maximizar la ventana al iniciar
ventana.state('zoomed') 

# Configurar estilo ttk
style = ttk.Style()
style.theme_use('clam')

# Configurar colores para ttk
style.configure('TFrame', background=COLOR_FONDO)
style.configure('TLabel', background=COLOR_FONDO, foreground=COLOR_TEXTO)
style.configure('Treeview', background=COLOR_CARD, fieldbackground=COLOR_CARD, foreground=COLOR_TEXTO)
style.configure('Treeview.Heading', background=COLOR_PRIMARIO, foreground='white', font=('Arial', 10, 'bold'))
style.map('Treeview.Heading', background=[('active', COLOR_SECUNDARIO)])

# --- Header ---
header_frame = tk.Frame(ventana, bg=COLOR_PRIMARIO, height=80)
header_frame.pack(fill="x", padx=0, pady=0)
header_frame.pack_propagate(False)

tk.Label(header_frame, text="💎 DANITEX💎", 
         font=("Arial", 20, "bold"), bg=COLOR_PRIMARIO, fg="white").pack(pady=20)

#No se mira esta parte bien, arreglar
tk.Label(header_frame, text="Sistema de Inventario y Ventas Premium - Stock en kilos", 
         font=("Arial", 12), bg=COLOR_PRIMARIO, fg="#BDC3C7").pack()

# --- contenido principal ---
main_frame = tk.Frame(ventana, bg=COLOR_FONDO)
main_frame.pack(fill="both", expand=True, padx=20, pady=20)

# --- panel izquierdo: Inventario ---
inventario_frame = tk.LabelFrame(main_frame, text="📦 INVENTARIO DE TELAS", 
                                font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                relief="groove", bd=2)
inventario_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

# treeview de productos
tree_frame = tk.Frame(inventario_frame, bg=COLOR_FONDO)
tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

tree = ttk.Treeview(tree_frame, columns=("ID", "Nombre", "Stock", "Precio"), 
                   show="headings", height=15)
tree.heading("ID", text="ID")
tree.heading("Nombre", text="Nombre de Tela")
tree.heading("Stock", text="Stock (kilos)")  # iindicar que es en kilos
tree.heading("Precio", text="Precio (S/.)")

tree.column("ID", width=60, anchor="center")
tree.column("Nombre", width=200)
tree.column("Stock", width=100, anchor="center")  # Más ancho para decimales
tree.column("Precio", width=100, anchor="center")

# Scrollbar para treeview
scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")
tree.pack(side="left", fill="both", expand=True)

# --- Panel Central: Formulario ---
formulario_frame = tk.LabelFrame(main_frame, text="🛒 PROCESAR VENTA", 
                                font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                relief="groove", bd=2)
formulario_frame.pack(side="left", fill="y", padx=10, pady=0)

# Contenedor del formulario
form_container = tk.Frame(formulario_frame, bg=COLOR_CARD, relief="raised", bd=1)
form_container.pack(fill="both", expand=True, padx=15, pady=15)

# Campos del formulario
tk.Label(form_container, text="ID Producto:", font=("Arial", 10, "bold"), 
        bg=COLOR_CARD, fg=COLOR_TEXTO).grid(row=0, column=0, sticky="w", pady=8, padx=5)
tk.Label(form_container, text="Nombre:", font=("Arial", 10, "bold"), 
        bg=COLOR_CARD, fg=COLOR_TEXTO).grid(row=1, column=0, sticky="w", pady=8, padx=5)
tk.Label(form_container, text="Precio (S/.):", font=("Arial", 10, "bold"), 
        bg=COLOR_CARD, fg=COLOR_TEXTO).grid(row=2, column=0, sticky="w", pady=8, padx=5)
tk.Label(form_container, text="Stock (kilos):", font=("Arial", 10, "bold"),  # Indicar kilos
        bg=COLOR_CARD, fg=COLOR_TEXTO).grid(row=3, column=0, sticky="w", pady=8, padx=5)
tk.Label(form_container, text="Cantidad (kilos):", font=("Arial", 10, "bold"),  # Indicar kilos
        bg=COLOR_CARD, fg=COLOR_TEXTO).grid(row=4, column=0, sticky="w", pady=8, padx=5)

# Crear entries
entry_id = tk.Entry(form_container, font=("Arial", 11), bg="white", relief="solid", bd=1, width=15)
entry_nombre = tk.Entry(form_container, font=("Arial", 11), bg="#F8F9F9", relief="solid", bd=1, 
                       state="readonly", width=20)
entry_precio = tk.Entry(form_container, font=("Arial", 11), bg="#EAFAF1", relief="solid", bd=1, 
                       state="readonly", width=15)
entry_stock = tk.Entry(form_container, font=("Arial", 11), bg="#F8F9F9", relief="solid", bd=1, 
                      state="readonly", width=10)
entry_cantidad = tk.Entry(form_container, font=("Arial", 11), bg="white", relief="solid", bd=1, width=10)

# Posicionar entries
entry_id.grid(row=0, column=1, pady=8, padx=5, sticky="w")
entry_nombre.grid(row=1, column=1, pady=8, padx=5, sticky="w")
entry_precio.grid(row=2, column=1, pady=8, padx=5, sticky="w")
entry_stock.grid(row=3, column=1, pady=8, padx=5, sticky="w")
entry_cantidad.grid(row=4, column=1, pady=8, padx=5, sticky="w")

# Botones de acción
botones_frame = tk.Frame(form_container, bg=COLOR_CARD)
botones_frame.grid(row=5, column=0, columnspan=2, pady=15)

btn_buscar = tk.Button(botones_frame, text="🔍 Buscar Producto", command=buscar_producto,
                      bg=COLOR_SECUNDARIO, fg="white", font=("Arial", 10, "bold"),
                      relief="raised", bd=2, width=15, height=1)
btn_buscar.pack(side="left", padx=5)

btn_venta_especial = tk.Button(botones_frame, text="⭐ Venta Especial", command=activar_venta_especial,
                              bg=COLOR_ADVERTENCIA, fg="white", font=("Arial", 10, "bold"),
                              relief="raised", bd=2, width=15, height=1)
btn_venta_especial.pack(side="left", padx=5)

btn_agregar = tk.Button(form_container, text="➕ Agregar al Carrito", command=agregar_carrito,
                       bg=COLOR_EXITO, fg="white", font=("Arial", 11, "bold"),
                       relief="raised", bd=2, width=20, height=1)
btn_agregar.grid(row=6, column=0, columnspan=2, pady=10)

# estado del sistema
label_estado = tk.Label(form_container, text="👆 Busque un producto para comenzar", 
                       font=("Arial", 10, "italic"), bg=COLOR_CARD, fg=COLOR_TEXTO_CLARO)
label_estado.grid(row=7, column=0, columnspan=2, pady=10)

# --- panel derecho: ccarrito ---
carrito_frame = tk.LabelFrame(main_frame, text="🛒 CARRITO DE COMPRAS", 
                             font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                             relief="groove", bd=2)
carrito_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))

# treeview del carrito
tree_carrito_frame = tk.Frame(carrito_frame, bg=COLOR_FONDO)
tree_carrito_frame.pack(fill="both", expand=True, padx=10, pady=10)

tree_carrito = ttk.Treeview(tree_carrito_frame, columns=("ID", "Nombre", "Cantidad", "Precio", "Total"), 
                           show="headings", height=12)
tree_carrito.heading("ID", text="ID")
tree_carrito.heading("Nombre", text="Producto")
tree_carrito.heading("Cantidad", text="Cant. (k)")  # indicar kilos
tree_carrito.heading("Precio", text="P.Unit")
tree_carrito.heading("Total", text="Total")

tree_carrito.column("ID", width=50, anchor="center")
tree_carrito.column("Nombre", width=150)
tree_carrito.column("Cantidad", width=70, anchor="center")  # maas ancho para decimales
tree_carrito.column("Precio", width=80, anchor="center")
tree_carrito.column("Total", width=90, anchor="center")

scrollbar_carrito = ttk.Scrollbar(tree_carrito_frame, orient="vertical", command=tree_carrito.yview)
tree_carrito.configure(yscrollcommand=scrollbar_carrito.set)
scrollbar_carrito.pack(side="right", fill="y")
tree_carrito.pack(side="left", fill="both", expand=True)

# Total y botones del carrito
carrito_bottom_frame = tk.Frame(carrito_frame, bg=COLOR_FONDO)
carrito_bottom_frame.pack(fill="x", padx=10, pady=10)

label_total = tk.Label(carrito_bottom_frame, text="💰 Total: S/. 0.00", 
                      font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_PRIMARIO)
label_total.pack(pady=5)

botones_carrito_frame = tk.Frame(carrito_bottom_frame, bg=COLOR_FONDO)
botones_carrito_frame.pack(pady=10)

btn_eliminar = tk.Button(botones_carrito_frame, text="Eliminar", command=eliminar_del_carrito,
                        bg=COLOR_TERCIARIO, fg="white", font=("Arial", 10, "bold"),
                        relief="raised", bd=2, width=12)
btn_eliminar.pack(side="left", padx=5)

btn_finalizar = tk.Button(botones_carrito_frame, text="Finalizar Venta (0)", command=finalizar_venta,
                         bg=COLOR_EXITO, fg="white", font=("Arial", 11, "bold"),
                         relief="raised", bd=2, width=15)
btn_finalizar.pack(side="left", padx=5)

# --- Footer ---
footer_frame = tk.Frame(ventana, bg=COLOR_PRIMARIO, height=40)
footer_frame.pack(fill="x", side="bottom")
footer_frame.pack_propagate(False)

tk.Label(footer_frame, text="Sistema desarrollado por Cristopher Cabrera", 
         font=("Arial", 9), bg=COLOR_PRIMARIO, fg="#BDC3C7").pack(pady=10)

# --- Inicializar ---
cargar_productos()
resetear_formulario()

# --- Ejecutar aplicaciOn ---
ventana.mainloop()

# --- Cerrar conexiOn ---
cursor.close()
conexion.close()