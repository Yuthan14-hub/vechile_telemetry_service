import requests

response = requests.get("http://localhost:8000/api/vehicles/")
vehicles = response.json()

print(f"Found {len(vehicles)} vehicles:")
for vehicle in vehicles:
    print(f"- {vehicle['make']} {vehicle['model']} (ID: {vehicle['id'][:8]}...)")