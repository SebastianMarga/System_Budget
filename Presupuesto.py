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
METODOS_PAGO = ["Efectivo", "Yape", "Plin"]

# Saldos base iniciales (Rastreo dinámico)
saldos_base = {
    "Efectivo": 2.5,
    "Yape": 0.0,
    "Plin": 0.0
}

def registrar_movimiento(monto, tipo_movimiento, categoria, metodo, concepto="Automático"):
    """Función expuesta para ser importada por lector_gmail.py"""
    monto_abs = abs(float(monto))
    monto_final = monto_abs if tipo_movimiento.lower() == "ingreso" else -monto_abs
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    
    num_semana = 1
    historial = []
    
    if os.path.exists(ARCHIVO_CSV):
        with open(ARCHIVO_CSV, mode='r', encoding='utf-8') as f:
            reader = list(csv.DictReader(f))
            for row in reader:
                if 'metodo' not in row:
                    row['metodo'] = 'Efectivo'
                historial.append(row)
                
            if historial:
                fecha_inicio = datetime.strptime(historial[0]['fecha'], "%Y-%m-%d")
                delta = datetime.now() - fecha_inicio
                num_semana = (delta.days // 7) + 1

    nuevo = {
        "fecha": fecha_hoy,
        "semana": num_semana,
        "concepto": concepto,
        "monto": monto_final,
        "categoria": categoria,
        "metodo": metodo
    }
    
    historial.append(nuevo)
    
    with open(ARCHIVO_CSV, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["fecha", "semana", "concepto", "monto", "categoria", "metodo"])
        writer.writeheader()
        writer.writerows(historial)
        
    return True

class PresupuestoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ingeniería de Presupuesto v9.0")
        self.root.geometry("450x650")
        
        self.historial = []
        self.fecha_inicio = None
        self.saldos = saldos_base.copy()
        
        self.cargar_datos()
        self.crear_interfaz()

    def cargar_datos(self):
        self.saldos = saldos_base.copy()
        if os.path.exists(ARCHIVO_CSV):
            with open(ARCHIVO_CSV, mode='r', encoding='utf-8') as f:
                reader = list(csv.DictReader(f))
                self.historial = reader
                for m in self.historial:
                    monto = float(m['monto'])
                    m['monto'] = monto
                    metodo = m.get('metodo', 'Efectivo')
                    if metodo in self.saldos:
                        self.saldos[metodo] += monto
                
                if self.historial:
                    self.fecha_inicio = datetime.strptime(self.historial[0]['fecha'], "%Y-%m-%d")
        
        if not self.fecha_inicio:
            self.fecha_inicio = datetime.now()

    def calcular_semana(self):
        delta = datetime.now() - self.fecha_inicio
        return (delta.days // 7) + 1

    def guardar_registro(self):
        try:
            concepto = self.ent_concepto.get()
            monto = self.ent_monto.get()
            tipo = self.combo_tipo.get()
            categoria = self.combo_cat.get()
            metodo = self.combo_metodo.get()
            
            if not concepto or not categoria or not metodo:
                raise ValueError("Campos vacíos")

            registrar_movimiento(monto, tipo, categoria, metodo, concepto)
            
            self.cargar_datos()
            self.actualizar_ui()
            messagebox.showinfo("Éxito", "Movimiento registrado")
            
        except ValueError:
            messagebox.showerror("Error", "Revisa los datos ingresados.")

    def crear_interfaz(self):
        self.lbl_saldo_total = tk.Label(self.root, text="", font=("Arial", 16, "bold"), fg="green")
        self.lbl_saldo_total.pack(pady=10)
        self.lbl_saldos_detalles = tk.Label(self.root, text="", font=("Arial", 10))
        self.lbl_saldos_detalles.pack(pady=5)
        
        self.actualizar_etiquetas_saldo()

        frame = tk.LabelFrame(self.root, text=" Nuevo Movimiento ", padx=10, pady=10)
        frame.pack(padx=20, fill="x")

        tk.Label(frame, text="Concepto:").grid(row=0, column=0, sticky="w")
        self.ent_concepto = tk.Entry(frame)
        self.ent_concepto.grid(row=0, column=1, pady=5, sticky="ew")

        tk.Label(frame, text="Monto (S/):").grid(row=1, column=0, sticky="w")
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

        tk.Label(frame, text="Método:").grid(row=4, column=0, sticky="w")
        self.combo_metodo = ttk.Combobox(frame, values=METODOS_PAGO, state="readonly")
        self.combo_metodo.current(0)
        self.combo_metodo.grid(row=4, column=1, pady=5, sticky="ew")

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

    def actualizar_etiquetas_saldo(self):
        total = sum(self.saldos.values())
        self.lbl_saldo_total.config(text=f"SALDO TOTAL: S/ {total:.2f}")
        detalles = f"Efectivo: S/ {self.saldos['Efectivo']:.2f} | Yape: S/ {self.saldos['Yape']:.2f} | Plin: S/ {self.saldos['Plin']:.2f}"
        self.lbl_saldos_detalles.config(text=detalles)

    def actualizar_ui(self):
        self.actualizar_etiquetas_saldo()
        self.ent_concepto.delete(0, tk.END)
        self.ent_monto.delete(0, tk.END)

    def mostrar_grafica(self):
        if not self.historial: return
        semanas = [int(m['semana']) for m in self.historial]
        montos = [m['monto'] for m in self.historial]
        
        plt.figure(figsize=(7,5))
        plt.bar(semanas, montos, color='skyblue')
        plt.xlabel("Semana")
        plt.ylabel("Monto (S/)")
        plt.title("Flujo de Caja por Semanas")
        plt.show()

    def generar_pdf(self):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "REPORTE SEMANAL DE SISTEMAS", ln=True, align="C")
        pdf.set_font("Arial", "", 12)
        total = sum(self.saldos.values())
        pdf.cell(0, 10, f"Saldo Final Total: S/ {total:.2f}", ln=True)
        pdf.ln(5)
        
        pdf.set_font("Arial", "B", 10)
        pdf.cell(25, 8, "Fecha", 1)
        pdf.cell(15, 8, "Sem.", 1)
        pdf.cell(60, 8, "Concepto", 1)
        pdf.cell(25, 8, "Método", 1)
        pdf.cell(25, 8, "Monto", 1, ln=True)
        
        pdf.set_font("Arial", "", 9)
        for m in self.historial:
            pdf.cell(25, 7, m['fecha'], 1)
            pdf.cell(15, 7, str(m['semana']), 1)
            pdf.cell(60, 7, m['concepto'], 1)
            metodo = m.get('metodo', 'Efectivo')
            pdf.cell(25, 7, metodo, 1)
            pdf.cell(25, 7, f"S/ {m['monto']:.2f}", 1, ln=True)
            
        pdf.output("Reporte_Semanal.pdf")
        messagebox.showinfo("PDF", "Reporte_Semanal.pdf creado con éxito.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PresupuestoApp(root)
    root.mainloop()