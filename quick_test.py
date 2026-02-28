#!/usr/bin/env python3
"""
Quick Test Script - Test the Vehicle Telemetry API
Run this to quickly test if everything is working.
"""

import requests
import json

def test_api():
    """Quick API functionality test"""
    base_url = "http://localhost:8000"
    
    print("🧪 Quick API Test")
    print("=" * 30)
    
    # 1. Health Check
    print("\n1️⃣  Testing Health Check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("   ✅ Server is running!")
            health = response.json()
            print(f"   📊 Service: {health['service']}")
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Cannot connect to server: {e}")
        return False
    
    # 2. Create Test Vehicle
    print("\n2️⃣  Creating Test Vehicle...")
    test_vehicle = {
        "vin": "TEST123456789ABCD",
        "make": "TestCorp",
        "model": "TestModel", 
        "year": 2024,
        "license_plate": "TEST001"
    }
    
    try:
        response = requests.post(f"{base_url}/api/vehicles/", json=test_vehicle)
        if response.status_code == 201:
            vehicle = response.json()
            print(f"   ✅ Vehicle created! ID: {vehicle['id'][:8]}...")
            vehicle_id = vehicle['id']
        else:
            print(f"   ❌ Failed to create vehicle: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Error creating vehicle: {e}")
        return False
    
    # 3. Send Telemetry Data
    print("\n3️⃣  Sending Telemetry Data...")
    test_telemetry = {
        "vehicle_id": vehicle_id,
        "metrics": {
            "speed": 75.5,
            "engine_temperature": 98.2,
            "fuel_level": 67.8,
            "gps_latitude": 40.7128,
            "gps_longitude": -74.0060
        },
        "location": {
            "latitude": 40.7128,
            "longitude": -74.0060
        },
        "device_id": "test-device-001"
    }
    
    try:
        response = requests.post(f"{base_url}/api/telemetry/", json=test_telemetry)
        if response.status_code == 201:
            reading = response.json()
            print(f"   ✅ Telemetry sent! Reading ID: {reading['id'][:8]}...")
        else:
            print(f"   ❌ Failed to send telemetry: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Error sending telemetry: {e}")
        return False
    
    # 4. Retrieve Data
    print("\n4️⃣  Retrieving Data...")
    try:
        # Get vehicle data
        response = requests.get(f"{base_url}/api/vehicles/{vehicle_id}")
        if response.status_code == 200:
            print("   ✅ Vehicle data retrieved!")
        
        # Get telemetry data
        response = requests.get(f"{base_url}/api/telemetry/vehicle/{vehicle_id}")
        if response.status_code == 200:
            readings = response.json()
            print(f"   ✅ Telemetry data retrieved! {len(readings)} readings found")
        
        # Get latest reading
        response = requests.get(f"{base_url}/api/telemetry/vehicle/{vehicle_id}/latest")
        if response.status_code == 200:
            latest = response.json()
            print(f"   ✅ Latest reading retrieved! Speed: {latest['metrics']['speed']} km/h")
            
    except Exception as e:
        print(f"   ❌ Error retrieving data: {e}")
        return False
    
    # 5. Statistics
    print("\n5️⃣  Checking Statistics...")
    try:
        response = requests.get(f"{base_url}/api/vehicles/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   ✅ Vehicle stats: {stats['total']} total, {stats['active']} active")
        
        response = requests.get(f"{base_url}/api/telemetry/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   ✅ Telemetry stats: {stats['total_readings']} readings, {stats['total_vehicles']} vehicles")
            
    except Exception as e:
        print(f"   ❌ Error checking statistics: {e}")
        return False
    
    print(f"\n🎉 All Tests Passed!")
    print(f"🌐 API Documentation: {base_url}/docs")
    print(f"📊 View your data: {base_url}/api/vehicles/")
    return True

if __name__ == "__main__":
    test_api()