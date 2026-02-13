import urllib.request
import json
import time

BASE_URL = "http://localhost:5000"

def test_api():
    print("Testing Atelier API...")
    
    # 1. Test GET / (Health Check)
    try:
        with urllib.request.urlopen(BASE_URL) as response:
            data = json.loads(response.read().decode())
            print(f"GET / Response: {data}")
    except Exception as e:
        print(f"Failed to connect to server: {e}")
        return

    # 2. Create Client
    print("\nCreating Client...")
    client_data = {"name": "Test Client", "phone": "123456", "address": "Test St"}
    req = urllib.request.Request(f"{BASE_URL}/clients", 
                                 data=json.dumps(client_data).encode(),
                                 headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Client Created: {response.read().decode()}")
    except Exception as e:
        print(f"Failed to create client: {e}")

    # 3. Get Clients
    print("\nGetting Clients...")
    with urllib.request.urlopen(f"{BASE_URL}/clients") as response:
        print(f"Clients List: {response.read().decode()}")

    print("\nAPI Verification Complete!")

if __name__ == "__main__":
    time.sleep(2) # Wait for server to stabilize
    test_api()
