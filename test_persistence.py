import requests
import json

# Test creating a vehicle
vehicle_data = {
    "vin": "TEST123456789ABCD",
    "make": "Test",
    "model": "Vehicle",
    "year": 2024
}

print("Creating a test vehicle...")
response = requests.post(
    "http://localhost:8000/api/vehicles/",
    json=vehicle_data
)

if response.status_code == 201:
    created_vehicle = response.json()
    print(f"✅ Vehicle created: {created_vehicle['id']}")
    
    # Immediately check if we can retrieve it
    print("Checking if vehicle persists...")
    response = requests.get("http://localhost:8000/api/vehicles/")
    vehicles = response.json()
    
    if vehicles and any(v['id'] == created_vehicle['id'] for v in vehicles):
        print(f"✅ Vehicle persists! Found {len(vehicles)} total vehicles")
    else:
        print(f"❌ Vehicle not found! Total vehicles: {len(vehicles)}")
        
else:
    print(f"❌ Failed to create vehicle: {response.text}")