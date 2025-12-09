import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd

# IMPORTAMOS TU LÓGICA DE PREDICCIÓN
from predict import predecir_nuevo_alumno

class AplicacionPrediccion:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Predicción de Talento - Idiomas")
        self.root.geometry("600x750")
        
        # Título
        lbl_titulo = tk.Label(root, text="Ingrese Datos del Alumno", font=("Arial", 16, "bold"))
        lbl_titulo.pack(pady=10)

        # Canvas para hacer Scroll si la ventana es chica
        self.main_frame = tk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=1)
        
        self.canvas = tk.Canvas(self.main_frame)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=1)
        
        self.scrollbar = ttk.Scrollbar(self.main_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        self.frame_campos = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.frame_campos, anchor="nw")

        # --- DEFINICIÓN DE CAMPOS ---
        # Formato: (Nombre Etiqueta, Clave Diccionario, Tipo Input)
        self.campos_config = [
            ("Edad", "Edad", "entry"),
            ("País de Origen", "Pais_Origen", "entry"),
            ("Zona Residencia (Norte, Sur, Centro...)", "Zona_Residencia", "combo_zona"),
            ("Facultad", "Facultad", "entry"),
            ("Carrera", "Carrera", "entry"),
            ("Semestre Actual", "Semestre", "entry"),
            ("Nivel Educativo", "Nivel_Educativo", "entry"),
            ("Área de Estudio", "Area_Estudio", "entry"),
            ("Idioma Fuerte (ej. Ingles, Frances)", "Idioma_Fuerte", "entry"),
            ("¿Habla Segundo Idioma?", "Habla_Segundo_Idioma", "si_no"),
            ("Nombre Segundo Idioma", "Nombre_Segundo_Idioma", "entry"),
            ("Idioma Infancia", "Idioma_Infancia", "entry"),
            ("¿Familia Extranjera?", "Familia_Extranjero", "si_no"),
            ("Años de Estudio", "Anios_Estudio", "entry"),
            ("Cantidad de Cursos", "Cant_Cursos", "entry"),
            ("¿Tomó Cursos?", "Tomo_Cursos", "si_no"),
            ("¿Pagó Cursos?", "Pago_Cursos", "si_no"),
            ("Monto Pagado Total", "Monto_Pagado", "entry"),
            ("Horas Consumo Semanal", "Horas_Consumo", "entry"),
            ("Nivel Motivación (0-10)", "Motivacion", "entry"),
            ("¿Usa Apps?", "Usa_Apps", "si_no"),
            ("Nombres Apps (sep. por coma)", "Nombre_Apps", "entry"),
            ("Días a la semana (Apps)", "Dias_Apps", "entry"),
            ("¿Interés en Posgrado?", "Interes_Posgrado", "si_no"),
            ("País Destino Interés", "Pais_Destino", "entry")
        ]

        self.entradas = {} # Aquí guardaremos los widgets para leerlos después

        # Generar formulario dinámicamente
        row = 0
        for etiqueta, clave, tipo in self.campos_config:
            lbl = tk.Label(self.frame_campos, text=etiqueta, font=("Arial", 10))
            lbl.grid(row=row, column=0, padx=20, pady=5, sticky="e")

            if tipo == "entry":
                widget = tk.Entry(self.frame_campos, width=30)
            
            elif tipo == "si_no":
                widget = ttk.Combobox(self.frame_campos, values=["si", "no"], state="readonly", width=27)
                widget.current(0) # Default "si"
            
            elif tipo == "combo_zona":
                widget = ttk.Combobox(self.frame_campos, values=["norte", "sur", "centro", "este", "oeste"], width=27)
            
            widget.grid(row=row, column=1, padx=20, pady=5, sticky="w")
            self.entradas[clave] = widget
            row += 1

        # Botón Predecir
        btn_predecir = tk.Button(self.root, text="CALCULAR NIVEL", bg="green", fg="white", 
                                 font=("Arial", 12, "bold"), command=self.ejecutar_prediccion)
        btn_predecir.pack(pady=20, fill=tk.X, padx=50)

    def ejecutar_prediccion(self):
        # 1. Recolectar datos del formulario
        datos_alumno = {}
        try:
            for etiqueta, clave, tipo in self.campos_config:
                valor = self.entradas[clave].get()
                # Pequeña validación para evitar vacíos críticos
                if not valor and tipo == "entry":
                    valor = "0" if clave in ["Monto_Pagado", "Edad", "Semestre"] else "ninguno"
                datos_alumno[clave] = valor
            
            # 2. Llamar a tu script predict.py
            resultado = predecir_nuevo_alumno(datos_alumno)

            # 3. Mostrar Resultado
            if "Error" in resultado:
                messagebox.showerror("Error", resultado)
            else:
                color_map = {'BAJO RIESGO': 'red', 'MEDIO': 'orange', 'ALTO TALENTO': 'green'}
                mensaje = f"El modelo predice que este alumno es:\n\n✨ {resultado} ✨"
                messagebox.showinfo("Predicción Exitosa", mensaje)

        except Exception as e:
            messagebox.showerror("Error Crítico", f"Ocurrió un fallo: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AplicacionPrediccion(root)
    root.mainloop()