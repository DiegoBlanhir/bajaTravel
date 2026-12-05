# BajaTravel
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# HECHOS
CATEGORIAS = ["playa", "cultura", "gastronomía", "naturaleza", "aventura"]
TODOS, AUTO_AVION, SOLO_AUTO = ["automóvil", "autobús", "avión"], ["automóvil", "avión"], ["automóvil"]
CAMPOS = ("nombre", "municipio", "categorias", "costo", "dias_min", "dias_max", "transportes", "extra")
DESTINOS = [  # "extra" = horas de camino extra desde la cabecera de su municipio
    ("Ensenada", "Ensenada", ["cultura", "gastronomía", "playa"], 3000, 2, 4, TODOS, 0),
    ("La Bufadora", "Ensenada", ["naturaleza", "aventura"], 1800, 1, 2, TODOS, 0.5),
    ("Valle de Guadalupe", "Ensenada", ["gastronomía", "cultura"], 3500, 2, 3, AUTO_AVION, 0.5),
    ("Playas de Rosarito", "Playas de Rosarito", ["playa", "gastronomía"], 2500, 2, 3, TODOS, 0),
    ("Tijuana", "Tijuana", ["cultura", "gastronomía"], 2800, 2, 4, TODOS, 0),
    ("Tecate", "Tecate", ["cultura", "gastronomía", "naturaleza"], 2200, 1, 3, TODOS, 0),
    ("Mexicali", "Mexicali", ["cultura", "gastronomía"], 2300, 1, 3, TODOS, 0),
    ("San Felipe", "San Felipe", ["playa", "aventura"], 3200, 2, 4, TODOS, 0),
    ("San Quintín", "San Quintín", ["naturaleza", "playa", "gastronomía"], 2600, 2, 3, TODOS, 0),
    ("Sierra de San Pedro Mártir", "Ensenada", ["naturaleza", "aventura"], 3000, 2, 4, SOLO_AUTO, 3.5),
    ("Bahía de los Ángeles", "Ensenada", ["naturaleza", "aventura", "playa"], 4500, 3, 5, SOLO_AUTO, 5.5),
]
MUNICIPIOS = ["Tijuana", "Playas de Rosarito", "Tecate", "Ensenada", "Mexicali", "San Felipe", "San Quintín"]
HORAS = [  # horas de traslado de ejemplo entre municipios (mismo orden que MUNICIPIOS)
    [0, 0.5, 1, 1.5, 2.5, 4, 4], [0.5, 0, 1.5, 1, 3, 4.5, 3.5], [1, 1.5, 0, 1.5, 1.5, 3.5, 4],
    [1.5, 1, 1.5, 0, 3.5, 4, 2.5], [2.5, 3, 1.5, 3.5, 0, 2, 6], [4, 4.5, 3.5, 4, 2, 0, 6.5],
    [4, 3.5, 4, 2.5, 6, 6.5, 0],
]
LIMITE_BAJO = 2500   # presupuesto "limitado" (R12)
MAX_HORAS = 8        # traslado máximo viable (R14)
TRASLADO_LARGO = 4   # un traslado de más de 4 h consume un día del viaje (R13)

def horas_entre(a, b):
    return HORAS[MUNICIPIOS.index(a)][MUNICIPIOS.index(b)]

def horas_totales(m):  # tiempo desde el origen hasta el destino
    return horas_entre(m["origen"], m["municipio"]) + m["extra"]

def aeropuerto_cercano(m):  # R11: el avión llega a Tijuana o Mexicali (el más cercano al destino)
    return min(["Tijuana", "Mexicali"], key=lambda a: horas_entre(a, m["municipio"]))

# REGLAS SI-ENTONCES
def prefiere(cat):  # condición de R1-R5: el usuario prefiere "cat" y el destino la tiene
    return lambda m: m["preferencia"] == cat and cat in m["categorias"]

def viaja_en(medio):  # condición de R9-R11: el usuario usa "medio" y el destino lo permite
    return lambda m: m["transporte"] == medio and medio in m["transportes"]

# Cada regla: (id, SI condición, ENTONCES hechos nuevos, motivo que se usa en la justificación)
REGLAS = [
    ("R1", prefiere("playa"), lambda m: {"pref_ok": True}, "es un destino de playa"),
    ("R2", prefiere("cultura"), lambda m: {"pref_ok": True}, "es un destino cultural"),
    ("R3", prefiere("gastronomía"), lambda m: {"pref_ok": True}, "es un destino gastronómico"),
    ("R4", prefiere("naturaleza"), lambda m: {"pref_ok": True}, "es un destino de naturaleza"),
    ("R5", prefiere("aventura"), lambda m: {"pref_ok": True}, "tiene actividades de aventura"),
    ("R6", lambda m: m["costo"] <= m["presupuesto"], lambda m: {"costo_ok": True},
     "su costo de ejemplo (${costo}) no supera tu presupuesto (${presupuesto})"),
    ("R7", lambda m: "dias_utiles" in m and m["dias_utiles"] >= m["dias_min"], lambda m: {"dias_ok": True},
     "eso alcanza para el mínimo sugerido de {dias_min} día(s)"),
    ("R8", lambda m: "dias_utiles" in m and m["dias_utiles"] > m["dias_max"], lambda m: {"aviso": True},
     "te sobran días (lo sugerido es máximo {dias_max}): puedes combinarlo con otro destino o ajustar la duración"),
    ("R9", viaja_en("automóvil"), lambda m: {"transp_ok": True, "origen": m["salida"]},
     "se llega por carretera en automóvil desde {salida}"),
    ("R10", viaja_en("autobús"), lambda m: {"transp_ok": True, "origen": m["salida"]},
     "tiene servicio de autobús desde {salida}"),
    ("R11", viaja_en("avión"), lambda m: {"transp_ok": True, "origen": aeropuerto_cercano(m)},
     "puedes llegar en avión al aeropuerto de {origen} y de ahí trasladarte por tierra"),
    ("R12", lambda m: m["presupuesto"] <= LIMITE_BAJO, lambda m: {"limitado": True},
     "como tu presupuesto es limitado, se muestran primero las opciones de menor costo"),
    ("R13", lambda m: "horas" in m, lambda m: {"dias_utiles": m["dias"] - (m["horas"] > TRASLADO_LARGO)},
     "con el traslado ({horas:g} h) te quedan {dias_utiles} de tus {dias} días disponibles"),
    ("R14", lambda m: "origen" in m and horas_totales(m) <= MAX_HORAS,
     lambda m: {"horas": horas_totales(m), "traslado_ok": True},
     "el traslado desde {origen} (unas {horas:g} h) es viable"),
    ("R15", lambda m: all(h in m for h in ("pref_ok", "costo_ok", "dias_ok", "transp_ok", "traslado_ok")),
     lambda m: {"valido": True}, "cumple preferencia, presupuesto, duración y transporte a la vez"),
    ("R16", lambda m: "valido" in m, lambda m: {"recomendado": True}, "es la recomendación final"),
]

# MOTOR DE INFERENCIA
def motor_inferencia(memoria):
    """Dispara las reglas cuyo SI se cumple; los hechos nuevos pueden activar otras reglas."""
    activadas, hubo_cambio = [], True
    while hubo_cambio:                       # se repite mientras se concluyan hechos nuevos
        hubo_cambio = False
        for id_regla, si, entonces, motivo in REGLAS:
            ya_activada = id_regla in [a[0] for a in activadas]
            if not ya_activada and si(memoria):      # SI: se cumple la condición
                memoria.update(entonces(memoria))    # ENTONCES: se agregan hechos nuevos
                activadas.append((id_regla, motivo.format(**memoria)))
                hubo_cambio = True
    return activadas

def evaluar_destinos(usuario):
    """Corre el motor con cada destino y devuelve los recomendados con sus reglas activadas."""
    recomendados = []
    for fila in DESTINOS:
        memoria = {**usuario, **dict(zip(CAMPOS, fila))}  # memoria de trabajo = hechos usuario + destino
        activadas = motor_inferencia(memoria)
        if "recomendado" in memoria:
            recomendados.append((memoria, activadas))
    # R12: con presupuesto limitado se ordena de menor a mayor costo
    recomendados.sort(key=lambda r: r[0]["costo"] if "limitado" in r[0] else 0)
    return recomendados

def justificacion(m, activadas):
    """Convierte los motivos de las reglas activadas en un texto para el usuario."""
    motivos = dict(activadas)
    razones = [mo for i, mo in activadas if i not in ("R8", "R12", "R15", "R16")]
    texto = f"Te recomendamos {m['nombre']} porque " + ", ".join(razones[:-1]) + " y " + razones[-1] + "."
    for regla in ("R8", "R12"):  # avisos extra, solo si esas reglas se activaron
        if regla in motivos:
            texto += f" Nota: {motivos[regla]}."
    return texto

# INTERFAZ GRÁFICA
def recomendar(entradas, caja):
    """Se ejecuta al pulsar el botón: lee el formulario, llama al motor y muestra el resultado."""
    usuario = {hecho: campo.get() for hecho, campo in entradas.items()}
    try:
        usuario["presupuesto"], usuario["dias"] = int(usuario["presupuesto"]), int(usuario["dias"])
        if usuario["presupuesto"] <= 0 or usuario["dias"] <= 0:
            raise ValueError
    except ValueError:
        messagebox.showwarning("Datos inválidos", "Presupuesto y días deben ser números enteros mayores que 0.")
        return
    caja.config(state="normal")
    caja.delete("1.0", "end")
    caja.insert("end", f"Tus datos: ${usuario['presupuesto']} MXN, {usuario['dias']} día(s), preferencia "
                f"{usuario['preferencia']}, viaje en {usuario['transporte']} desde {usuario['salida']}.\n\n")
    recomendados = evaluar_destinos(usuario)
    if not recomendados:
        caja.insert("end", "Ningún destino cumple las condiciones. Prueba con más presupuesto o días, u otra opción.\n\n")
    for m, activadas in recomendados:
        caja.insert("end", f"{m['nombre']} ({m['municipio']}) - costo de ejemplo: ${m['costo']} MXN\n", "titulo")
        caja.insert("end", justificacion(m, activadas) + "\n\n")
    caja.insert("end", "Nota: costos y tiempos son datos de ejemplo, no precios reales ni actualizados.")
    caja.config(state="disabled")

def main():
    ventana = tk.Tk()
    ventana.title("BajaTravel - Turismo en Baja California")
    ventana.geometry("760x640")
    marco = ttk.Frame(ventana, padding=10)
    marco.pack(fill="x")
    formulario = [  # (hecho, etiqueta, opciones; None = el usuario escribe un número)
        ("presupuesto", "Presupuesto en pesos (MXN):", None), ("dias", "Días disponibles:", None),
        ("preferencia", "Preferencia turística:", CATEGORIAS), ("transporte", "Medio de transporte:", TODOS),
        ("salida", "Municipio de salida:", MUNICIPIOS)]
    entradas = {}
    for fila, (hecho, etiqueta, opciones) in enumerate(formulario):
        ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=3)
        if opciones:  # lista desplegable
            entradas[hecho] = ttk.Combobox(marco, values=opciones, state="readonly", width=28)
            entradas[hecho].current(0)
        else:         # cuadro de texto
            entradas[hecho] = ttk.Entry(marco, width=31)
        entradas[hecho].grid(row=fila, column=1, padx=8)
    caja = scrolledtext.ScrolledText(ventana, wrap="word", font=("Arial", 11), state="disabled")
    caja.tag_configure("titulo", font=("Arial", 12, "bold"))
    ttk.Button(marco, text="Recomendar destinos", command=lambda: recomendar(entradas, caja)).grid(
        row=5, column=0, columnspan=2, pady=8)
    caja.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    ventana.mainloop()

if __name__ == "__main__":
    main()