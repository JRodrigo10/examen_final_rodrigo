import sys
import os
import threading
import time
import webbrowser
from flask import Flask, render_template, request, redirect, url_for, session, send_file

# Add the parent directory to sys.path to allow importing db
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from db.db import get_connection
except ImportError:
    # Fallback if run from root
    from db.db import get_connection

app = Flask(__name__)
app.secret_key = "secreto_super_seguro_biometrico"

# Configuración del reporte simulado
REPORT_PATH = os.path.join("escena3", "static", "reporte.pdf")
os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)

# ----------------- INTELIGENCIA DE APERTURA -----------------
def open_browser():
    """Abre el navegador automáticamente después de un breve retraso."""
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:5007/")

# ----------------- DB HELPERS -----------------
def db_query(query, params=(), fetch=None):
    """Helper para ejecutar queries simples."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params)
        if fetch == "one":
            result = cursor.fetchone()
        elif fetch == "all":
            result = cursor.fetchall()
        else:
            conn.commit()
            result = None
        return result
    finally:
        conn.close()

# ----------------- RUTAS -----------------

@app.route("/", methods=["GET", "POST"])
def login():
    """Maneja el inicio de sesión."""
    error = None
    if request.method == "POST":
        usuario = request.form.get("usuario")
        clave = request.form.get("clave")

        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            # Consulta segura usando parámetros
            cursor.execute("SELECT * FROM profesores WHERE nombre=%s AND dni=%s", (usuario, clave))
            user = cursor.fetchone()
            conn.close()

            if user:
                session["usuario"] = user["nombre"]
                session["user_id"] = user["id"]
                return redirect(url_for("dashboard"))
            else:
                error = "Credenciales incorrectas. Intente nuevamente."
        except Exception as e:
            error = f"Error de conexión: {e}"

    return render_template("login.html", error=error)

@app.route("/dashboard")
def dashboard():
    """Muestra el panel principal."""
    if "usuario" not in session:
        return redirect(url_for("login"))

    usuario = session["usuario"]
    asistencias = []
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        # Obtenemos las asistencias (limitadas a las últimas 50 por eficiencia)
        cursor.execute("SELECT * FROM asistencia ORDER BY id DESC LIMIT 50")
        asistencias = cursor.fetchall()
        conn.close()
    except Exception as e:
        print(f"Error cargando dashboard: {e}")

    return render_template("dashboard.html", usuario=usuario, asistencias=asistencias)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ----------------- LÓGICA ASÍNCRONA (ESCENA 3) -----------------

def background_pdf_task(user_id):
    """
    Simula una tarea pesada de generación de PDF.
    Esta función se ejecuta en un hilo separado.
    """
    print(f"[{threading.current_thread().name}] Iniciando generación de PDF para usuario {user_id}...")
    
    # Simulación de carga pesada (Escena 3: Cuello de botella simulado)
    time.sleep(8) 
    
    # Crear un archivo "PDF" dummy
    with open(REPORT_PATH, "w") as f:
        f.write(f"REPORTE DE ASISTENCIA\nGenerado para ID: {user_id}\nFecha: {time.ctime()}\n" + "="*40)
    
    print(f"[{threading.current_thread().name}] ¡PDF generado exitosamente!")


@app.route("/generar_reporte", methods=["POST"])
def generar_reporte():
    """
    Endpoint que inicia la tarea asíncrona.
    Retorna inmediatamente al cliente para no bloquear la UI.
    """
    if "usuario" not in session:
        return redirect(url_for("login"))

    user_id = session.get("user_id")
    
    # ASINCRONÍA: Lanzamos un hilo demonio para que corra en fondo
    thread = threading.Thread(target=background_pdf_task, args=(user_id,), daemon=True)
    thread.start()

    # Respondemos RÁPIDO para que el usuario siga trabajando
    return {
        "status": "success", 
        "message": "El reporte se está generando en segundo plano. Te avisaremos cuando esté listo (bueno, revisa la consola)."
    }

@app.route("/descargar_reporte")
def descargar_reporte():
    """Permite descargar el último reporte generado."""
    try:
        return send_file(os.path.abspath(REPORT_PATH), as_attachment=True, download_name="Reporte_Asistencia.pdf")
    except Exception as e:
        return f"No se encontró el reporte (o aún se está generando). Error: {e}", 404

# ----------------- CRUD PROFESORES -----------------
@app.route("/profesores")
def profesores():
    if "usuario" not in session: return redirect(url_for("login"))
    lista = db_query("SELECT * FROM profesores")
    return render_template("profesores.html", profesores=lista, usuario=session["usuario"])

@app.route("/profesores/agregar", methods=["POST"])
def agregar_profesor():
    if "usuario" not in session: return redirect(url_for("login"))
    try:
        db_query("INSERT INTO profesores (nombre, dni) VALUES (%s, %s)", 
                 (request.form["nombre"], request.form["dni"]))
    except Exception as e:
        print(f"Error: {e}")
    return redirect(url_for("profesores"))

@app.route("/profesores/editar", methods=["POST"])
def editar_profesor():
    if "usuario" not in session: return redirect(url_for("login"))
    db_query("UPDATE profesores SET nombre=%s, dni=%s WHERE id=%s",
             (request.form["nombre"], request.form["dni"], request.form["id"]))
    return redirect(url_for("profesores"))

@app.route("/profesores/eliminar", methods=["POST"])
def eliminar_profesor():
    if "usuario" not in session: return redirect(url_for("login"))
    # Opcional: Eliminar dependencias primero si no hay ON DELETE CASCADE configurado
    # db_query("DELETE FROM asistencia WHERE profesor_id=%s", (request.form["id"],))
    db_query("DELETE FROM profesores WHERE id=%s", (request.form["id"],))
    return redirect(url_for("profesores"))

# ----------------- CRUD HORARIOS -----------------
@app.route("/horarios")
def horarios():
    if "usuario" not in session: return redirect(url_for("login"))
    # Unimos con profesores para mostrar nombres
    query = """
        SELECT h.id, h.hora_entrada, h.hora_salida, p.nombre as profesor_nombre, p.id as profesor_id
        FROM horarios_oficiales h
        JOIN profesores p ON h.profesor_id = p.id
    """
    lista = db_query(query, fetch="all")
    profesores = db_query("SELECT * FROM profesores", fetch="all")
    return render_template("horarios.html", horarios=lista, profesores=profesores, usuario=session["usuario"])

@app.route("/horarios/agregar", methods=["POST"])
def agregar_horario():
    if "usuario" not in session: return redirect(url_for("login"))
    db_query("INSERT INTO horarios_oficiales (profesor_id, hora_entrada, hora_salida) VALUES (%s, %s, %s)",
             (request.form["profesor_id"], request.form["hora_entrada"], request.form["hora_salida"]))
    return redirect(url_for("horarios"))

@app.route("/horarios/editar", methods=["POST"])
def editar_horario():
    if "usuario" not in session: return redirect(url_for("login"))
    db_query("UPDATE horarios_oficiales SET profesor_id=%s, hora_entrada=%s, hora_salida=%s WHERE id=%s",
             (request.form["profesor_id"], request.form["hora_entrada"], request.form["hora_salida"], request.form["id"]))
    return redirect(url_for("horarios"))

@app.route("/horarios/eliminar", methods=["POST"])
def eliminar_horario():
    if "usuario" not in session: return redirect(url_for("login"))
    db_query("DELETE FROM horarios_oficiales WHERE id=%s", (request.form["id"],))
    return redirect(url_for("horarios"))


if __name__ == "__main__":
    # Iniciar hilo para abrir navegador
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        # Evitar abrir dos veces en modo debug
        threading.Thread(target=open_browser).start()
    else:
        # Modo normal
        threading.Thread(target=open_browser).start()

    # Corremos la app en un puerto diferente para evitar conflictos (5007)
    app.run(port=5007, debug=True)
