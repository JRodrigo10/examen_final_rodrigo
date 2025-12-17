import threading
import time
from db import get_conn

semaforo = threading.Semaphore(1)

def registrar_asistencia(profesor_id):
    with semaforo:
        time.sleep(0.01)  # simula retardo
        conn = get_conn()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO asistencia (profesor_id, hora, tipo) VALUES (%s, %s, %s)",
            (profesor_id, "07:30:00", "entrada")
        )
        conn.commit()
        cur.close()
        conn.close()
        print(f"✅ Profesor {profesor_id} marcó entrada a las 07:30")

def main():
    hilos = []
    for i in range(1, 11):  # 10 profesores
        t = threading.Thread(target=registrar_asistencia, args=(i,))
        hilos.append(t)
        t.start()
    for t in hilos:
        t.join()

if __name__ == "__main__":
    main()