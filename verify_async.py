import requests
import time
import threading

BASE_URL = "http://127.0.0.1:5007"

def test_async_behavior():
    session = requests.Session()
    
    # 1. LOGIN
    print("[TEST] Logging in as Julia...")
    resp = session.post(f"{BASE_URL}/", data={"usuario": "Julia", "clave": "12345678"})
    if resp.url != f"{BASE_URL}/dashboard":
        print("[FAIL] Login failed or did not redirect to dashboard.")
        return
    print("[PASS] Login successful.")

    # 2. TRIGGER ASYNC REPORT
    print("[TEST] Triggering Async Report (should return immediately)...")
    start_time = time.time()
    resp = session.post(f"{BASE_URL}/generar_reporte")
    elapsed = time.time() - start_time
    
    print(f"[INFO] Report endpoint took {elapsed:.4f} seconds.")
    if elapsed > 2.0:
        print("[FAIL] /generar_reporte took too long (>2s). Is it blocking?")
        return
    else:
        print("[PASS] /generar_reporte returned quickly (Non-blocking).")

    # 3. VERIFY SERVER IS STILL RESPONSIVE
    print("[TEST] Checking server responsiveness while report generates in background...")
    start_time = time.time()
    resp = session.get(f"{BASE_URL}/dashboard")
    elapsed = time.time() - start_time
    
    if resp.status_code == 200:
        print(f"[PASS] Server responded to /dashboard in {elapsed:.4f} seconds while background task is running.")
    else:
        print(f"[FAIL] Server returned {resp.status_code}.")

if __name__ == "__main__":
    try:
        test_async_behavior()
    except Exception as e:
        print(f"[ERROR] Test failed via exception: {e}")
