#!/usr/bin/env python3
"""
Example script to create sample vehicles using the Vehicle Telemetry API.

Run this script to populate the service with sample vehicle data.
"""

import requests
import json
from datetime import datetime

# API configuration
API_BASE_URL = "http://localhost:8000"
VEHICLES_URL = f"{API_BASE_URL}/api/vehicles/"

# Sample vehicle data
sample_vehicles = [
    {
        "vin": "1HGBH41JXMN109186",
        "make": "Toyota",
        "model": "Camry",
        "year": 2023,
        "license_plate": "ABC123",
        "owner": {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "phone": "+1-555-0123"
        },
        "specifications": {
            "fuel_type": "gasoline",
            "transmission": "automatic",
            "color": "blue",
            "weight": 1500.5,
            "max_speed": 180.0,
            "engine_capacity": 2.5
        }
    },
    {
        "vin": "2T1BURHE0JC123456",
        "make": "Tesla",
        "model": "Model 3",
        "year": 2024,
        "license_plate": "TESLA01",
        "owner": {
            "name": "Jane Smith",
            "email": "jane.smith@example.com",
            "phone": "+1-555-0456"
        },
        "specifications": {
            "fuel_type": "electric",
            "transmission": "automatic",
            "color": "white",
            "weight": 1690.0,
            "max_speed": 225.0
        }
    },
    {
        "vin": "3VWDX7AJ5DM123789",
        "make": "Ford",
        "model": "F-150",
        "year": 2023,
        "license_plate": "TRUCK99",
        "owner": {
            "name": "Mike Johnson",
            "email": "mike.johnson@example.com",
            "phone": "+1-555-0789"
        },
        "specifications": {
            "fuel_type": "gasoline",
            "transmission": "automatic",
            "color": "black",
            "weight": 2100.0,
            "max_speed": 160.0,
            "engine_capacity": 5.0
        }
    }
]

def create_vehicle(vehicle_data):
    """Create a single vehicle via API"""
    try:
        response = requests.post(
            VEHICLES_URL,
            json=vehicle_data,
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        
        vehicle = response.json()
        print(f"✅ Created vehicle: {vehicle['make']} {vehicle['model']} (ID: {vehicle['id']})")
        return vehicle
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to create vehicle {vehicle_data['make']} {vehicle_data['model']}: {e}")
        if hasattr(e.response, 'text'):
            print(f"   Error details: {e.response.text}")
        return None

def main():
    """Main function to create sample vehicles"""
    print(f"🚗 Creating sample vehicles...")
    print(f"API URL: {VEHICLES_URL}")
    print("=" * 50)
    
    created_vehicles = []
    
    for vehicle_data in sample_vehicles:
        vehicle = create_vehicle(vehicle_data)
        if vehicle:
            created_vehicles.append(vehicle)
    
    print("=" * 50)
    print(f"📊 Summary:")
    print(f"   Total vehicles to create: {len(sample_vehicles)}")
    print(f"   Successfully created: {len(created_vehicles)}")
    print(f"   Failed: {len(sample_vehicles) - len(created_vehicles)}")
    
    if created_vehicles:
        print("\n🔍 Created vehicle IDs:")
        for vehicle in created_vehicles:
            print(f"   - {vehicle['make']} {vehicle['model']}: {vehicle['id']}")
    
    print(f"\n🌐 View all vehicles at: {API_BASE_URL}/api/vehicles/")
    print(f"📖 API documentation: {API_BASE_URL}/docs")

if __name__ == "__main__":
    main()