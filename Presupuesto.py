import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime
import matplotlib.pyplot as plt
from fpdf import FPDF

# --- CONFIGURACIÓN TÉCNICA ---
ARCHIVO_CSV = "data_presupuesto.csv"
CATEGORIAS_GASTO = ["Comida", "Transporte", "Vivienda", "Ocio", "Salud", "Otros"]
CATEGORIAS_INGRESO = ["Sueldo", "Venta", "Regalo", "Inversión", "Otros"]

class PresupuestoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ingeniería de Presupuesto v9.0")
        self.root.geometry("450x600")
        
        self.saldo = 0.0
        self.historial = []
        self.fecha_inicio = None
        
        self.cargar_datos()
        self.crear_interfaz()

    def cargar_datos(self):
        """Carga datos y determina la 'Semana 1' basándose en el primer registro."""
        if os.path.exists(ARCHIVO_CSV):
            with open(ARCHIVO_CSV, mode='r', encoding='utf-8') as f:
                reader = list(csv.DictReader(f))
                self.historial = reader
                for m in self.historial:
                    m['monto'] = float(m['monto'])
                self.saldo = sum(m['monto'] for m in self.historial)
                
                if self.historial:
                    # La fecha del primer registro es nuestra referencia para 'Semana 1'
                    self.fecha_inicio = datetime.strptime(self.historial[0]['fecha'], "%Y-%m-%d")
        
        if not self.fecha_inicio:
            self.fecha_inicio = datetime.now()

    def calcular_semana(self):
        """Calcula cuántas semanas han pasado desde el inicio."""
        delta = datetime.now() - self.fecha_inicio
        return (delta.days // 7) + 1

    def guardar_registro(self):
        try:
            concepto = self.ent_concepto.get()
            monto = abs(float(self.ent_monto.get()))
            tipo = self.combo_tipo.get()
            categoria = self.combo_cat.get()
            
            if not concepto or not categoria:
                raise ValueError("Campos vacíos")

            monto_final = monto if tipo == "Ingreso" else -monto
            num_semana = self.calcular_semana()
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")

            nuevo = {
                "fecha": fecha_hoy,
                "semana": num_semana,
                "concepto": concepto,
                "monto": monto_final,
                "categoria": categoria
            }

            self.historial.append(nuevo)
            self.saldo += monto_final
            
            # Guardar en CSV
            with open(ARCHIVO_CSV, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=["fecha", "semana", "concepto", "monto", "categoria"])
                writer.writeheader()
                writer.writerows(self.historial)

            self.actualizar_ui()
            messagebox.showinfo("Éxito", f"Registrado en Semana {num_semana}")
            
        except ValueError:
            messagebox.showerror("Error", "Revisa los datos ingresados.")

    def crear_interfaz(self):
        # --- Estilos y Saldo ---
        self.lbl_saldo = tk.Label(self.root, text=f"SALDO: ${self.saldo:.2f}", font=("Arial", 20, "bold"), fg="green")
        self.lbl_saldo.pack(pady=20)

        # --- Formulario ---
        frame = tk.LabelFrame(self.root, text=" Nuevo Movimiento ", padx=10, pady=10)
        frame.pack(padx=20, fill="x")

        tk.Label(frame, text="Concepto:").grid(row=0, column=0, sticky="w")
        self.ent_concepto = tk.Entry(frame)
        self.ent_concepto.grid(row=0, column=1, pady=5, sticky="ew")

        tk.Label(frame, text="Monto ($):").grid(row=1, column=0, sticky="w")
        self.ent_monto = tk.Entry(frame)
        self.ent_monto.grid(row=1, column=1, pady=5, sticky="ew")

        tk.Label(frame, text="Tipo:").grid(row=2, column=0, sticky="w")
        self.combo_tipo = ttk.Combobox(frame, values=["Gasto", "Ingreso"], state="readonly")
        self.combo_tipo.current(0)
        self.combo_tipo.grid(row=2, column=1, pady=5, sticky="ew")
        self.combo_tipo.bind("<<ComboboxSelected>>", self.actualizar_categorias)

        tk.Label(frame, text="Categoría:").grid(row=3, column=0, sticky="w")
        self.combo_cat = ttk.Combobox(frame, values=CATEGORIAS_GASTO, state="readonly")
        self.combo_cat.grid(row=3, column=1, pady=5, sticky="ew")

        # --- Botones ---
        btn_add = tk.Button(self.root, text="Añadir Movimiento", bg="#4CAF50", fg="white", command=self.guardar_registro)
        btn_add.pack(pady=10, fill="x", padx=20)

        btn_grafica = tk.Button(self.root, text="Ver Gráfica Semanal", command=self.mostrar_grafica)
        btn_grafica.pack(pady=5, fill="x", padx=20)

        btn_reporte = tk.Button(self.root, text="Generar Reporte PDF", bg="#2196F3", fg="white", command=self.generar_pdf)
        btn_reporte.pack(pady=5, fill="x", padx=20)

    def actualizar_categorias(self, event=None):
        if self.combo_tipo.get() == "Ingreso":
            self.combo_cat['values'] = CATEGORIAS_INGRESO
        else:
            self.combo_cat['values'] = CATEGORIAS_GASTO
        self.combo_cat.current(0)

    def actualizar_ui(self):
        self.lbl_saldo.config(text=f"SALDO: ${self.saldo:.2f}")
        self.ent_concepto.delete(0, tk.END)
        self.ent_monto.delete(0, tk.END)

    def mostrar_grafica(self):
        if not self.historial: return
        semanas = [int(m['semana']) for m in self.historial]
        montos = [m['monto'] for m in self.historial]
        
        plt.figure(figsize=(7,5))
        plt.bar(semanas, montos, color='skyblue')
        plt.xlabel("Semana")
        plt.ylabel("Monto ($)")
        plt.title("Flujo de Caja por Semanas")
        plt.show()

    def generar_pdf(self):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "REPORTE SEMANAL DE SISTEMAS", ln=True, align="C")
        pdf.set_font("Arial", "", 12)
        pdf.cell(0, 10, f"Saldo Final: ${self.saldo:.2f}", ln=True)
        pdf.ln(5)
        
        # Encabezados
        pdf.set_font("Arial", "B", 10)
        pdf.cell(30, 8, "Fecha", 1)
        pdf.cell(20, 8, "Sem.", 1)
        pdf.cell(80, 8, "Concepto", 1)
        pdf.cell(40, 8, "Monto", 1, ln=True)
        
        pdf.set_font("Arial", "", 9)
        for m in self.historial:
            pdf.cell(30, 7, m['fecha'], 1)
            pdf.cell(20, 7, str(m['semana']), 1)
            pdf.cell(80, 7, m['concepto'], 1)
            pdf.cell(40, 7, f"${m['monto']:.2f}", 1, ln=True)
            

            
        pdf.output("Reporte_Semanal.pdf")
        messagebox.showinfo("PDF", "Reporte_Semanal.pdf creado con éxito.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PresupuestoApp(root)
    root.mainloop()