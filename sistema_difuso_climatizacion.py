# Importar librerías necesarias.

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import messagebox

# Definir variables difusas.

# Entradas:
temperatura = ctrl.Antecedent(np.arange(15, 36, 1), 'temperatura')  # Rango de 15 a 35 °C.
ocupacion   = ctrl.Antecedent(np.arange(0, 31, 1), 'ocupacion')     # Rango de 0 a 30 personas.

# Salida:
potencia = ctrl.Consequent(np.arange(0, 11, 1), 'potencia')         # Rango de 0 a 10 (nivel de aire acondicionado).


# Funciones de membresía (con solape para evitar vacíos).

# Temperatura:
temperatura['baja']  = fuzz.trimf(temperatura.universe, [15, 15, 22])
temperatura['media'] = fuzz.trimf(temperatura.universe, [20, 25, 32])
temperatura['alta']  = fuzz.trimf(temperatura.universe, [28, 35, 35])

# Ocupación:
ocupacion['pocas']   = fuzz.trimf(ocupacion.universe, [0, 0, 12])
ocupacion['media']   = fuzz.trimf(ocupacion.universe, [8, 15, 25])
ocupacion['muchas']  = fuzz.trimf(ocupacion.universe, [20, 30, 30])

# Potencia del aire:
potencia['baja']  = fuzz.trimf(potencia.universe, [0, 0, 4])
potencia['media'] = fuzz.trimf(potencia.universe, [3, 5, 7])
potencia['alta']  = fuzz.trimf(potencia.universe, [6, 10, 10])


# Definir reglas difusas.

# Nota: aquí guardamos referencias para poder imprimir después los nombres de las reglas.
reglas = [
    ctrl.Rule(temperatura['baja']  & ocupacion['pocas'],  potencia['baja'],  label="Regla 1: Temp Baja & Ocupación Pocas -> Potencia Baja"),
    ctrl.Rule(temperatura['baja']  & ocupacion['muchas'], potencia['media'], label="Regla 2: Temp Baja & Ocupación Muchas -> Potencia Media"),
    ctrl.Rule(temperatura['media'] & ocupacion['pocas'],  potencia['media'], label="Regla 3: Temp Media & Ocupación Pocas -> Potencia Media"),
    ctrl.Rule(temperatura['media'] & ocupacion['muchas'], potencia['alta'],  label="Regla 4: Temp Media & Ocupación Muchas -> Potencia Alta"),
    ctrl.Rule(temperatura['alta']  & ocupacion['pocas'],  potencia['alta'],  label="Regla 5: Temp Alta & Ocupación Pocas -> Potencia Alta"),
    ctrl.Rule(temperatura['alta']  & ocupacion['muchas'], potencia['alta'],  label="Regla 6: Temp Alta & Ocupación Muchas -> Potencia Alta"),

    # Reglas de respaldo.
    ctrl.Rule(temperatura['media'] & ocupacion['media'], potencia['media'], label="Regla 7: Temp Media & Ocupación Media -> Potencia Media"),
    ctrl.Rule(temperatura['alta']  & ocupacion['media'], potencia['alta'],  label="Regla 8: Temp Alta & Ocupación Media -> Potencia Alta"),
    ctrl.Rule(temperatura['baja']  & ocupacion['media'], potencia['media'], label="Regla 9: Temp Baja & Ocupación Media -> Potencia Media")
]


# Crear sistema de control.
sistema_ctrl = ctrl.ControlSystem(reglas)


# Interfaz gráfica Tkinter.
def calcular():
    # Crear una nueva simulación en cada ejecución.
    sistema = ctrl.ControlSystemSimulation(sistema_ctrl)

    # Obtener valores desde los sliders.
    temp = slider_temp.get()
    occ  = slider_occ.get()

    # Asignar entradas al sistema difuso.
    sistema.input['temperatura'] = temp
    sistema.input['ocupacion'] = occ

    try:
        # Ejecutar el motor difuso.
        sistema.compute()

        # Obtener la salida (nivel de potencia recomendado).
        salida = sistema.output['potencia']

        # Determinar las reglas activadas.

        # Evaluamos los grados de pertenencia de las entradas.
        grados_temp = {etq: fuzz.interp_membership(temperatura.universe, temperatura[etq].mf, temp)
                       for etq in temperatura.terms}
        grados_occ = {etq: fuzz.interp_membership(ocupacion.universe, ocupacion[etq].mf, occ)
                      for etq in ocupacion.terms}

        reglas_activadas = []
        for r in reglas:
            # Analizamos el label de la regla para saber qué términos usa.
            label = r.label.lower()
            if "temp baja" in label and grados_temp["baja"] > 0: 
                if "ocupación pocas" in label and grados_occ["pocas"] > 0: reglas_activadas.append(r.label)
                if "ocupación muchas" in label and grados_occ["muchas"] > 0: reglas_activadas.append(r.label)
                if "ocupación media" in label and grados_occ["media"] > 0: reglas_activadas.append(r.label)

            if "temp media" in label and grados_temp["media"] > 0:
                if "ocupación pocas" in label and grados_occ["pocas"] > 0: reglas_activadas.append(r.label)
                if "ocupación muchas" in label and grados_occ["muchas"] > 0: reglas_activadas.append(r.label)
                if "ocupación media" in label and grados_occ["media"] > 0: reglas_activadas.append(r.label)

            if "temp alta" in label and grados_temp["alta"] > 0:
                if "ocupación pocas" in label and grados_occ["pocas"] > 0: reglas_activadas.append(r.label)
                if "ocupación muchas" in label and grados_occ["muchas"] > 0: reglas_activadas.append(r.label)
                if "ocupación media" in label and grados_occ["media"] > 0: reglas_activadas.append(r.label)

        if not reglas_activadas:
            reglas_activadas.append("Ninguna regla disparada claramente (se usó interpolación difusa).")

        explicacion = "\n".join(reglas_activadas)

        # Mostrar resultados en ventana emergente.
        messagebox.showinfo("Resultado",
                            f"Temperatura: {temp}°C\n"
                            f"Ocupación: {occ} personas\n"
                            f"Potencia recomendada: {salida:.2f}\n\n"
                            f"Reglas aplicadas:\n{explicacion}")

        # Mostrar gráfico de salida.
        potencia.view(sim=sistema)
        plt.show()

    except Exception as e:
        messagebox.showwarning("Atención",
                               f"No se pudo calcular potencia.\nDetalles: {str(e)}")



# Crear la interfaz gráfica.
root = tk.Tk()
root.title("Sistema Difuso de Climatización")
root.geometry("400x300")

# Slider de temperatura.
tk.Label(root, text="Temperatura (°C):", font=("Arial", 12, "bold")).pack()
slider_temp = tk.Scale(root, from_=15, to=35, orient="horizontal", length=300)
slider_temp.set(25)  # valor inicial.
slider_temp.pack()

# Slider de ocupación.
tk.Label(root, text="Ocupación (personas):", font=("Arial", 12, "bold")).pack()
slider_occ = tk.Scale(root, from_=0, to=30, orient="horizontal", length=300)
slider_occ.set(10)  # valor inicial.
slider_occ.pack()

# Botón para calcular.
btn = tk.Button(root, text="Calcular Potencia", command=calcular,
                bg="blue", fg="white", font=("Arial", 12, "bold"))
btn.pack(pady=20)

# Mantener la ventana.
root.mainloop()