from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

HORARIOS_URL = "http://127.0.0.1:5001/horarios/validar"
API_TOKEN = "token_secreto_horarios"

asistencia_db = []

@app.post("/asistencia/registrar")
def registrar_asistencia():
    data = request.get_json()
    profesor_id = data.get("profesor_id")
    hora = data.get("hora")
    tipo = data.get("tipo")

    # Llamada al servicio de horarios
    r = requests.get(
        HORARIOS_URL,
        params={"profesor_id": profesor_id, "hora": hora, "tipo": tipo},
        headers={"X-API-TOKEN": API_TOKEN}
    )
    val = r.json()

    if not val.get("valido"):
        return jsonify({
            "registrado": False,
            "motivo": f"No coincide con horario oficial (esperado {val.get('esperado')}, recibido {hora})"
        }), 400

    asistencia_db.append({"profesor_id": profesor_id, "hora": hora, "tipo": tipo})
    return jsonify({"registrado": True})

if __name__ == "__main__":
    app.run(port=5000, debug=True)