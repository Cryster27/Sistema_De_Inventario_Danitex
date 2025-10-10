import tkinter as tk
from tkinter import ttk
from pygame import mixer
import threading
import os
import sys

def resource_path(relative_path):
    """Obtiene la ruta correcta para archivos en el .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class VentanaBienvenida:
    def __init__(self):
        # Crear ventana principal
        self.root = tk.Tk()
        self.root.title("Bienvenida")
        self.root.geometry("600x500")
        self.root.configure(bg='black')
        
        # Centrar ventana
        self.centrar_ventana()
        
        # Cargar y mostrar imagen
        self.mostrar_imagen()
        
        # Crear barra de progreso
        self.crear_barra_progreso()
        
        # Iniciar sonido y progreso
        self.iniciar_sonido()
        self.iniciar_progreso()
    
        # Icono
        self.root.iconbitmap(resource_path("icono.ico"))
    
    def centrar_ventana(self):
        """Centrar la ventana en la pantalla"""
        self.root.update_idletasks()
        ancho = 600
        alto = 500
        x = (self.root.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.root.winfo_screenheight() // 2) - (alto // 2)
        self.root.geometry(f'{ancho}x{alto}+{x}+{y}')
    
    def mostrar_imagen(self):
        """Mostrar imagen de bienvenida escalada proporcionalmente"""
        try:
            from PIL import Image, ImageTk
            # CORRECCIÓN 1: Quitar file=
            imagen = Image.open(resource_path("welcome.png"))
            
            # Tamaño de la ventana
            ancho_ventana, alto_ventana = 600, 500

            # Escalar proporcional al 70% del ancho de la ventana
            nuevo_ancho = int(ancho_ventana * 0.7)
            ratio = nuevo_ancho / imagen.width
            nuevo_alto = int(imagen.height * ratio)

            imagen = imagen.resize((nuevo_ancho, nuevo_alto), Image.Resampling.LANCZOS)
            self.foto = ImageTk.PhotoImage(imagen)

            # Guardar label como atributo para posibles redimensiones
            self.label_imagen = tk.Label(self.root, image=self.foto, bg='black')
            self.label_imagen.pack(pady=20)

        except Exception as e:
            print(f"No se pudo cargar la imagen: {e}")
            self.label_imagen = tk.Label(self.root, text="🎉 BIENVENIDO 🎉", 
                                         font=("Arial", 20, "bold"), 
                                         fg="white", bg="black")
            self.label_imagen.pack(pady=40)
    
    def crear_barra_progreso(self):
        """Crear barra de progreso"""
        frame_barra = tk.Frame(self.root, bg='black')
        frame_barra.pack(pady=20)
        
        self.barra = ttk.Progressbar(frame_barra, length=300, 
                                     mode='determinate', maximum=100)
        self.barra.pack(pady=5)
        
        self.texto_progreso = tk.Label(frame_barra, text="0%", 
                                       font=("Arial", 12), 
                                       fg="white", bg="black")
        self.texto_progreso.pack()
    
    def iniciar_sonido(self):
        """Iniciar reproducción de sonido en hilo separado"""
        def reproducir_sonido():
            try:
                mixer.init()
                
                archivos_sonido = [
                    "welcome.mp3", "bienvenida.mp3", "sound.mp3",
                    "audio.mp3", "sonido.mp3", "inicio.mp3"
                ]
                
                for archivo in archivos_sonido:
                    # CORRECCIÓN 2: Usar resource_path aquí también
                    ruta_audio = resource_path(archivo)
                    if os.path.exists(ruta_audio):
                        print(f"Reproduciendo: {archivo}")
                        mixer.music.load(ruta_audio)  # Usar ruta corregida
                        mixer.music.play()
                        return
                
                # Sonido alternativo
                print("No se encontró archivo MP3, usando beep del sistema")
                import winsound
                winsound.Beep(1000, 500)
                winsound.Beep(1200, 500)
                
            except Exception as e:
                print(f"Error con el sonido: {e}")
        
        threading.Thread(target=reproducir_sonido, daemon=True).start()
    
    def iniciar_progreso(self):
        """Iniciar animación de la barra de progreso"""
        self.progreso = 0
        self.actualizar_progreso()
    
    def actualizar_progreso(self):
        """Actualizar barra cada 25ms (100 pasos = 2.5s aprox)"""
        if self.progreso < 100:
            self.progreso += 1
            self.barra['value'] = self.progreso
            self.texto_progreso.config(text=f"{self.progreso}%")
            self.root.after(25, self.actualizar_progreso)
        else:
            self.root.after(500, self.cerrar_ventana)
    
    def cerrar_ventana(self):
        """Cerrar ventana de bienvenida"""
        try:
            mixer.music.stop()
        except:
            pass
        self.root.destroy()
        print("¡Bienvenida completada!")
    
    def run(self):
        """Ejecutar la aplicación"""
        self.root.mainloop()


# Ejecutar el programa
if __name__ == "__main__":
    print("Iniciando ventana de bienvenida...")
    app = VentanaBienvenida()
    app.run()
    print("Programa principal puede continuar aquí...")
    
    try:
        import subprocess
        print("Ejecutando Vista_Principal.py...")
        # CORRECCIÓN 3: Usar resource_path para el archivo Python
        subprocess.Popen(['python', resource_path('Vista_Principal.py')])
    except Exception as e:
        print(f"Error abriendo Vista_Principal.py: {e}")
        
        