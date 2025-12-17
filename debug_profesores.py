import requests

BASE_URL = "http://127.0.0.1:5007"

def debug_profesores():
    s = requests.Session()
    # Login first
    print("Logging in...")
    s.post(f"{BASE_URL}/", data={"usuario": "Julia", "clave": "12345678"})
    
    # Request profesores
    print("Requesting /profesores...")
    resp = s.get(f"{BASE_URL}/profesores")
    
    print(f"Status Code: {resp.status_code}")
    if resp.status_code != 200:
        print("Error content:")
        print(resp.text)
    else:
        print("Success. Content preview:")
        print(resp.text[:500])

if __name__ == "__main__":
    debug_profesores()
