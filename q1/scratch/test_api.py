import requests
import json

API_BASE = "http://127.0.0.1:1224" # Adjust if necessary

def test_filtering():
    try:
        # Test 1: No username (should return everything)
        print("Test 1: No username")
        r = requests.get(f"{API_BASE}/ttt/sessions")
        print(f"Status: {r.status_code}, Count: {len(r.json())}")
        
        # Test 2: anonymous username (should return 468)
        print("\nTest 2: username=anonymous")
        r = requests.get(f"{API_BASE}/ttt/sessions", params={"username": "anonymous"})
        print(f"Status: {r.status_code}, Count: {len(r.json())}")
        
        # Test 3: non-existent username (should return 0)
        print("\nTest 3: username=sourav@gmail.com")
        r = requests.get(f"{API_BASE}/ttt/sessions", params={"username": "sourav@gmail.com"})
        print(f"Status: {r.status_code}, Count: {len(r.json())}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_filtering()
