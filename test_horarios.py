import requests

r = requests.get(
    "http://127.0.0.1:5001/horarios/validar",
    params={"profesor_id": 1, "hora": "07:30:00", "tipo": "entrada"},
    headers={"X-API-TOKEN": "token_secreto_horarios"}
)

print(r.json())