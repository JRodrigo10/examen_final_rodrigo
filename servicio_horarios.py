from flask import Flask, request, jsonify

app = Flask(__name__)
API_TOKEN = "token_secreto_horarios"

horarios_oficiales = {
    1: {"hora_entrada": "07:30:00", "hora_salida": "12:20:00"},
    2: {"hora_entrada": "07:30:00", "hora_salida": "12:20:00"},
}

@app.get("/horarios/validar")
def validar_hora():
    token = request.headers.get("X-API-TOKEN")
    if token != API_TOKEN:
        return jsonify({"error": "No autorizado"}), 401

    profesor_id = request.args.get("profesor_id", type=int)
    hora = request.args.get("hora")
    tipo = request.args.get("tipo")

    horario = horarios_oficiales.get(profesor_id)
    if not horario:
        return jsonify({"valido": False, "motivo": "Profesor sin horario oficial"}), 404

    esperado = horario["hora_entrada"] if tipo == "entrada" else horario["hora_salida"]
    valido = (hora == esperado)

    return jsonify({"valido": valido, "esperado": esperado, "recibido": hora})

if __name__ == "__main__":
    app.run(port=5001, debug=True)