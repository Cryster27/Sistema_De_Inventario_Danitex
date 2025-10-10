import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import sys
import os

conexion = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="",
    database="negocio_telas"
)
cursor = conexion.cursor(dictionary=True)

def resource_path(relative_path):
    """Obtiene la ruta correcta para archivos en el .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def validar_decimal(valor):
    """Valida si el valor es un decimal válido"""
    try:
        float(valor)
        return True
    except ValueError:
        return False

def cargar_productos():
    """Carga los productos en la tabla"""
    for fila in tree.get_children():
        tree.delete(fila)
    cursor.execute("SELECT * FROM productos")
    for producto in cursor.fetchall():
        tree.insert("", "end", values=(
            producto["id"], 
            producto["nombre"], 
            f"{producto['stock']:.2f}",  # Mostrar con 2 decimales
            f"S/. {producto['precio']:.2f}"
        ))

def agregar_producto():
    """Agrega un nuevo producto"""
    nombre = entry_nombre.get().strip()
    stock = entry_stock.get().strip()
    precio = entry_precio.get().strip()

    if not nombre:
        messagebox.showwarning("Error", "❌ Ingrese el nombre del producto")
        return

    if not validar_decimal(stock):
        messagebox.showwarning("Error", "❌ Stock debe ser un número válido (ej: 50.5)")
        return

    if not validar_decimal(precio):
        messagebox.showwarning("Error", "❌ Precio debe ser un número válido (ej: 25.90)")
        return

    stock_float = float(stock)
    precio_float = float(precio)

    if stock_float < 0:
        messagebox.showwarning("Error", "❌ El stock no puede ser negativo")
        return

    if precio_float <= 0:
        messagebox.showwarning("Error", "❌ El precio debe ser mayor a 0")
        return

    try:
        cursor.execute("INSERT INTO productos (nombre, stock, precio) VALUES (%s, %s, %s)",
                       (nombre, stock_float, precio_float))
        conexion.commit()
        messagebox.showinfo("✅ Éxito", "Producto agregado correctamente")
        cargar_productos()
        limpiar_formulario()
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo agregar el producto: {str(e)}")

def editar_producto():
    """Edita el producto seleccionado"""
    seleccionado = tree.focus()
    if not seleccionado:
        messagebox.showwarning("Error", "🎯 Seleccione un producto de la tabla")
        return

    valores = tree.item(seleccionado, "values")
    pid = valores[0]

    nombre = entry_nombre.get().strip()
    stock = entry_stock.get().strip()
    precio = entry_precio.get().strip()

    if not nombre:
        messagebox.showwarning("Error", "❌ Ingrese el nombre del producto")
        return

    if not validar_decimal(stock):
        messagebox.showwarning("Error", "❌ Stock debe ser un número válido (ej: 50.5)")
        return

    if not validar_decimal(precio):
        messagebox.showwarning("Error", "❌ Precio debe ser un número válido (ej: 25.90)")
        return

    stock_float = float(stock)
    precio_float = float(precio)

    if stock_float < 0:
        messagebox.showwarning("Error", "❌ El stock no puede ser negativo")
        return

    if precio_float <= 0:
        messagebox.showwarning("Error", "❌ El precio debe ser mayor a 0")
        return

    try:
        cursor.execute("UPDATE productos SET nombre=%s, stock=%s, precio=%s WHERE id=%s",
                       (nombre, stock_float, precio_float, pid))
        conexion.commit()
        messagebox.showinfo("✅ Éxito", "Producto actualizado correctamente")
        cargar_productos()
        limpiar_formulario()
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo actualizar el producto: {str(e)}")

def eliminar_producto():
    """Elimina el producto seleccionado"""
    seleccionado = tree.focus()
    if not seleccionado:
        messagebox.showwarning("Error", "🎯 Seleccione un producto de la tabla")
        return

    valores = tree.item(seleccionado, "values")
    pid = valores[0]
    nombre = valores[1]

    confirmar = messagebox.askyesno("Confirmar Eliminación", 
                                  f"¿Está seguro de eliminar el producto?\n\n"
                                  f"ID: {pid}\n"
                                  f"Nombre: {nombre}")
    if confirmar:
        try:
            cursor.execute("DELETE FROM productos WHERE id = %s", (pid,))
            conexion.commit()
            messagebox.showinfo("✅ Éxito", "Producto eliminado correctamente")
            cargar_productos()
            limpiar_formulario()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar el producto: {str(e)}")

def seleccionar_producto(event):
    """Llena el formulario al seleccionar un producto"""
    seleccionado = tree.focus()
    if seleccionado:
        valores = tree.item(seleccionado, "values")
        entry_nombre.delete(0, tk.END)
        entry_nombre.insert(0, valores[1])
        
        entry_stock.delete(0, tk.END)
        # Remover "S/." del precio si existe y mostrar solo el número
        stock_valor = valores[2]
        entry_stock.insert(0, stock_valor)
        
        entry_precio.delete(0, tk.END)
        # Remover "S/." del precio si existe y mostrar solo el número
        precio_valor = valores[3].replace("S/.", "").strip()
        entry_precio.insert(0, precio_valor)

def limpiar_formulario():
    """Limpia todos los campos del formulario"""
    entry_nombre.delete(0, tk.END)
    entry_stock.delete(0, tk.END)
    entry_precio.delete(0, tk.END)
    tree.selection_remove(tree.selection())

# --- Interfaz Tkinter Mejorada ---
ventana = tk.Tk()
ventana.title("Sistema de Telas DANITEX S.A.C.")
ventana.geometry("900x500")

#icono
ventana.iconbitmap(resource_path("icono.ico"))

ventana.configure(bg="#ecf0f1")

# Frame de tabla
frame_tabla = tk.LabelFrame(ventana, text="📋 LISTA DE PRODUCTOS", 
                           bg="#ecf0f1", font=("Arial", 12, "bold"), fg="#2c3e50")
frame_tabla.pack(side="left", fill="both", expand=True, padx=10, pady=10)

tree = ttk.Treeview(frame_tabla, columns=("ID", "Nombre", "Stock", "Precio"), 
                   show="headings", height=15)
tree.heading("ID", text="ID")
tree.heading("Nombre", text="Nombre de Tela")
tree.heading("Stock", text="Stock (kilos)")  # Indicar que es en kilos
tree.heading("Precio", text="Precio (S/.)")

# Ajustar tamaño de columnas
tree.column("ID", width=60, anchor="center")
tree.column("Nombre", width=200, anchor="w")
tree.column("Stock", width=100, anchor="center")
tree.column("Precio", width=100, anchor="center")
tree.pack(fill="both", expand=True)

# Scrollbar
scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
tree.configure(yscroll=scroll_y.set)
scroll_y.pack(side="right", fill="y")

tree.bind("<<TreeviewSelect>>", seleccionar_producto)

# Frame de formulario
frame_form = tk.LabelFrame(ventana, text="⚙️ GESTIÓN DE PRODUCTOS", 
                          bg="#ecf0f1", font=("Arial", 12, "bold"), fg="#2c3e50")
frame_form.pack(side="right", padx=15, pady=10, fill="y")

# Configurar grid para mejor alineación
frame_form.columnconfigure(1, weight=1)

tk.Label(frame_form, text="Nombre:", bg="#ecf0f1", font=("Arial", 10, "bold")).grid(
    row=0, column=0, sticky="w", pady=8, padx=5)
entry_nombre = tk.Entry(frame_form, width=20, font=("Arial", 10))
entry_nombre.grid(row=0, column=1, pady=8, padx=5, sticky="ew")

tk.Label(frame_form, text="Stock (kilos):", bg="#ecf0f1", font=("Arial", 10, "bold")).grid(
    row=1, column=0, sticky="w", pady=8, padx=5)
entry_stock = tk.Entry(frame_form, width=20, font=("Arial", 10))
entry_stock.grid(row=1, column=1, pady=8, padx=5, sticky="ew")

tk.Label(frame_form, text="Precio (S/.):", bg="#ecf0f1", font=("Arial", 10, "bold")).grid(
    row=2, column=0, sticky="w", pady=8, padx=5)
entry_precio = tk.Entry(frame_form, width=20, font=("Arial", 10))
entry_precio.grid(row=2, column=1, pady=8, padx=5, sticky="ew")

# Frame para botones
frame_botones = tk.Frame(frame_form, bg="#ecf0f1")
frame_botones.grid(row=3, column=0, columnspan=2, pady=20)

btn_agregar = tk.Button(frame_botones, text="➕ Agregar Producto", command=agregar_producto, 
                       bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                       width=18, height=1)
btn_agregar.pack(pady=5)

btn_editar = tk.Button(frame_botones, text="✏️ Actualizar Producto", command=editar_producto, 
                      bg="#2980b9", fg="white", font=("Arial", 10, "bold"),
                      width=18, height=1)
btn_editar.pack(pady=5)

btn_eliminar = tk.Button(frame_botones, text="🗑️ Eliminar Producto", command=eliminar_producto, 
                        bg="#c0392b", fg="white", font=("Arial", 10, "bold"),
                        width=18, height=1)
btn_eliminar.pack(pady=5)

btn_limpiar = tk.Button(frame_botones, text="🔄 Limpiar Formulario", command=limpiar_formulario, 
                       bg="#f39c12", fg="white", font=("Arial", 10, "bold"),
                       width=18, height=1)
btn_limpiar.pack(pady=5)

# Información de uso
info_frame = tk.Frame(frame_form, bg="#ecf0f1")
info_frame.grid(row=4, column=0, columnspan=2, pady=10)

tk.Label(info_frame, text="💡 Instrucciones:", bg="#ecf0f1", font=("Arial", 9, "bold")).pack(anchor="w")
tk.Label(info_frame, text="• Stock en kilos (ej: 50.5)", bg="#ecf0f1", font=("Arial", 8)).pack(anchor="w")
tk.Label(info_frame, text="• Precio en soles (ej: 25.90)", bg="#ecf0f1", font=("Arial", 8)).pack(anchor="w")
tk.Label(info_frame, text="• No ingresar valores negativos", bg="#ecf0f1", font=("Arial", 8)).pack(anchor="w")
tk.Label(info_frame, text="• Click en un producto para editar", bg="#ecf0f1", font=("Arial", 8)).pack(anchor="w")



# Cargar productos al inicio
cargar_productos()

ventana.mainloop()

# Cerrar conexión
cursor.close()
conexion.close()