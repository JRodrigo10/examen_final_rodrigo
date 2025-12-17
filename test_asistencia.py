import requests

r = requests.post(
    "http://127.0.0.1:5000/asistencia/registrar",
    json={"profesor_id": 1, "hora": "07:30:00", "tipo": "entrada"}
)

print(r.json())