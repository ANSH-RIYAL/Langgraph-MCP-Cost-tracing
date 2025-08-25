import requests

BASE = "http://localhost:8000"

print("Checking available tools...")
print(requests.get(f"{BASE}/tools").json())

print("Executing sample task...")
print(requests.post(f"{BASE}/execute", json={"task": "What is the sum of 10, 20, 30?"}).json())

print("Costs summary...")
print(requests.get(f"{BASE}/costs").json())
