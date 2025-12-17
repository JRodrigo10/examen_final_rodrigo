from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import json
import threading
import http.client

# Configuración
HORARIOS_PORT = 8001
ASISTENCIA_PORT = 8000
API_TOKEN = "token_secreto_horarios"

# Base de datos simulada
asistencia_db = []

# --- Servicio de Horarios Oficiales ---
class HorariosHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/horarios/validar":
            self.send_response(404)
            self.end_headers()
            return

        # Validar token
        token = self.headers.get("X-API-TOKEN")
        if token != API_TOKEN:
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b'{"error":"No autorizado"}')
            return

        params = urllib.parse.parse_qs(parsed.query)
        profesor_id = params.get("profesor_id", [""])[0]
        hora = params.get("hora", [""])[0]
        tipo = params.get("tipo", [""])[0]

        esperado = "07:30:00" if tipo == "entrada" else "12:20:00"
        valido = (hora == esperado)

        respuesta = {
            "valido": valido,
            "esperado": esperado,
            "recibido": hora
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(respuesta).encode())

# --- Servicio de Asistencia Diaria ---
class AsistenciaHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/asistencia/registrar":
            self.send_response(404)
            self.end_headers()
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        data = json.loads(body)

        profesor_id = data.get("profesor_id")
        hora = data.get("hora")
        tipo = data.get("tipo")

        # Llamada interna al servicio de horarios
        conn = http.client.HTTPConnection("localhost", HORARIOS_PORT)
        path = f"/horarios/validar?profesor_id={profesor_id}&hora={hora}&tipo={tipo}"
        conn.request("GET", path, headers={"X-API-TOKEN": API_TOKEN})
        resp = conn.getresponse()
        val = json.loads(resp.read().decode())

        if not val.get("valido"):
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "registrado": False,
                "motivo": f"No coincide con horario oficial (esperado {val.get('esperado')}, recibido {hora})"
            }).encode())
            return

        # Registrar en la "DB"
        asistencia_db.append({
            "profesor_id": profesor_id,
            "hora": hora,
            "tipo": tipo
        })

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"registrado": true}')

# --- Lanzar servidores en paralelo ---
def run_server(handler, port):
    server = HTTPServer(("localhost", port), handler)
    print(f"Servidor {handler.__name__} corriendo en puerto {port}")
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_server, args=(HorariosHandler, HORARIOS_PORT), daemon=True).start()
    threading.Thread(target=run_server, args=(AsistenciaHandler, ASISTENCIA_PORT), daemon=True).start()

    print("Escena 2 lista: Horarios en 8001, Asistencia en 8000")
    print("Prueba con: curl.exe o navegador")
    input("Presiona ENTER para salir...\n")