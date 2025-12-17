import threading
import time
from datetime import datetime

# "Base de datos" simulada en memoria
db_simulada = {
    "asistencia": []  # cada registro: {"profesor_id": int, "hora": "HH:MM:SS", "tipo": "entrada/salida"}
}

# Semáforo para controlar el acceso concurrente al "insert"
candado = threading.Semaphore(1)

# Configuración de las horas exactas que exige el Tío Caimán
HORA_ENTRADA_EXACTA = "07:30:00"
HORA_SALIDA_EXACTA = "12:20:00"

# --- Versión SIN semáforo (para mostrar el problema de concurrencia) ---
def registrar_sin_lock(profesor_id, hora_str, tipo):
    # Simula retardo y cálculo de hora que puede "pichulearse"
    # (ejemplo: toma hora del sistema; si hay cola, se va a desfazar)
    time.sleep(0.005)
    hora_calculada = datetime.now().strftime("%H:%M:%S")  # potencialmente NO exacta
    db_simulada["asistencia"].append({
        "profesor_id": profesor_id,
        "hora": hora_calculada,
        "tipo": tipo,
        "con_lock": False
    })

# --- Versión CON semáforo (solución correcta) ---
def registrar_con_lock(profesor_id, hora_str, tipo):
    # El candado garantiza que el "insert" ocurra en orden
    with candado:
        time.sleep(0.005)  # simula retardo de IO/CPU
        # Hora EXACTA exigida (no dependemos del reloj de ejecución)
        db_simulada["asistencia"].append({
            "profesor_id": profesor_id,
            "hora": hora_str,  # fija y exacta
            "tipo": tipo,
            "con_lock": True
        })

def simular_marcado(func_registro, hora_str, tipo, n_profesores=50):
    hilos = []
    for i in range(1, n_profesores + 1):
        t = threading.Thread(target=func_registro, args=(i, hora_str, tipo))
        hilos.append(t)
        t.start()
    for t in hilos:
        t.join()

def resumen(label):
    entradas = [r for r in db_simulada["asistencia"] if r["tipo"] == "entrada"]
    salidas  = [r for r in db_simulada["asistencia"] if r["tipo"] == "salida"]
    entradas_exactas = sum(1 for r in entradas if r["hora"] == HORA_ENTRADA_EXACTA)
    salidas_exactas  = sum(1 for r in salidas  if r["hora"] == HORA_SALIDA_EXACTA)

    print(f"\n--- Resumen {label} ---")
    print(f"Total entradas: {len(entradas)} | Exactas 07:30:00: {entradas_exactas}")
    print(f"Total salidas:  {len(salidas)}  | Exactas 12:20:00: {salidas_exactas}")

    # Muestra algunas filas para inspección rápida
    mostrar = min(5, len(db_simulada["asistencia"]))
    print("\nEjemplos de registros:")
    for r in db_simulada["asistencia"][:mostrar]:
        print(f"Profesor {r['profesor_id']} | {r['tipo']} | hora={r['hora']} | con_lock={r['con_lock']}")

def limpiar_db():
    db_simulada["asistencia"].clear()

if __name__ == "__main__":
    # 1) Demostración del problema: SIN semáforo (tiempos se “pichulean” por el reloj en ejecución)
    limpiar_db()
    print("⚠️ Simulación SIN semáforo (problema de concurrencia):")
    simular_marcado(registrar_sin_lock, HORA_ENTRADA_EXACTA, "entrada", n_profesores=50)
    simular_marcado(registrar_sin_lock, HORA_SALIDA_EXACTA,  "salida",  n_profesores=50)
    resumen("SIN semáforo")

    # 2) Solución: CON semáforo + hora exacta fijada (consistencia garantizada)
    limpiar_db()
    print("\n✅ Simulación CON semáforo (solución):")
    simular_marcado(registrar_con_lock, HORA_ENTRADA_EXACTA, "entrada", n_profesores=50)
    simular_marcado(registrar_con_lock, HORA_SALIDA_EXACTA,  HORA_SALIDA_EXACTA, n_profesores=50)  # ojo: hora_str es 12:20:00
    # Corrección del segundo call: tipo='salida'
    limpiar_db()
    print("\n✅ Simulación CON semáforo (solución) - ENTRADA y SALIDA exactas:")
    simular_marcado(registrar_con_lock, HORA_ENTRADA_EXACTA, "entrada", n_profesores=50)
    simular_marcado(registrar_con_lock, HORA_SALIDA_EXACTA,  "salida",  n_profesores=50)
    resumen("CON semáforo")