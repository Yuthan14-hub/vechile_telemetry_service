#!/usr/bin/env python3
"""
Interactive Telemetry Data Tool
Run this script to send telemetry readings with your custom inputs.
"""

import requests
import json
from datetime import datetime

API_BASE_URL = "http://localhost:8000"

def get_vehicles():
    """Fetch available vehicles"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/vehicles/")
        return response.json()
    except Exception as e:
        print(f"❌ Error fetching vehicles: {e}")
        return []

def select_vehicle(vehicles):
    """Let user select a vehicle"""
    if not vehicles:
        print("❌ No vehicles found. Please create a vehicle first.")
        return None
    
    print("\n🚗 Available Vehicles:")
    for i, vehicle in enumerate(vehicles, 1):
        print(f"   {i}. {vehicle['make']} {vehicle['model']} ({vehicle['vin']}) - ID: {vehicle['id'][:8]}...")
    
    while True:
        try:
            choice = int(input(f"\nSelect vehicle (1-{len(vehicles)}): ")) - 1
            if 0 <= choice < len(vehicles):
                return vehicles[choice]
            else:
                print("Invalid choice. Please try again.")
        except ValueError:
            print("Please enter a valid number.")

def get_telemetry_input(vehicle):
    """Get telemetry data from user"""
    print(f"\n📊 Telemetry Data for {vehicle['make']} {vehicle['model']}")
    print("=" * 50)
    print("Enter values for the following metrics (press Enter to skip):")
    
    metrics = {}
    
    # Common metrics with input prompts
    metric_prompts = {
        "speed": "Speed (km/h): ",
        "rpm": "Engine RPM: ",
        "engine_temperature": "Engine Temperature (°C): ",
        "battery_level": "Battery Level (0-100%): ",
        "fuel_level": "Fuel Level (0-100%): ", 
        "tire_pressure": "Tire Pressure (PSI): ",
        "acceleration": "Acceleration (m/s²): ",
        "brake_pressure": "Brake Pressure (PSI): ",
        "gps_latitude": "GPS Latitude (-90 to 90): ",
        "gps_longitude": "GPS Longitude (-180 to 180): ",
        "odometer": "Odometer Reading (km): ",
        "coolant_temperature": "Coolant Temperature (°C): ",
        "oil_pressure": "Oil Pressure (PSI): ",
        "voltage": "Voltage (V): ",
        "current": "Current (A): "
    }
    
    for metric, prompt in metric_prompts.items():
        value_str = input(f"   {prompt}")
        if value_str.strip():
            try:
                metrics[metric] = float(value_str)
            except ValueError:
                print(f"   ⚠️  Invalid number for {metric}, skipping...")
    
    if not metrics:
        print("❌ No valid metrics entered!")
        return None
    
    # Location data
    location = {}
    if "gps_latitude" in metrics and "gps_longitude" in metrics:
        location = {
            "latitude": metrics["gps_latitude"],
            "longitude": metrics["gps_longitude"]
        }
        
        altitude_str = input("   Altitude (meters, optional): ")
        if altitude_str.strip():
            try:
                location["altitude"] = float(altitude_str)
            except ValueError:
                pass
    
    # Device ID
    device_id = input("   Device ID (optional): ") or f"device-{vehicle['id'][:8]}"
    
    telemetry_data = {
        "vehicle_id": vehicle["id"],
        "timestamp": datetime.utcnow().isoformat(),
        "metrics": metrics,
        "device_id": device_id
    }
    
    if location:
        telemetry_data["location"] = location
    
    return telemetry_data

def send_telemetry(telemetry_data):
    """Send telemetry data to API"""
    try:
        print("\n🚀 Sending telemetry data...")
        response = requests.post(
            f"{API_BASE_URL}/api/telemetry/",
            json=telemetry_data
        )
        response.raise_for_status()
        
        result = response.json()
        print("✅ Telemetry data sent successfully!")
        print(f"   Reading ID: {result['id']}")
        print(f"   Timestamp: {result['timestamp']}")
        print(f"   Metrics sent: {len(result['metrics'])}")
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send telemetry: {e}")
        if hasattr(e, 'response') and e.response:
            try:
                error_detail = e.response.json() 
                print(f"   Error details: {error_detail}")
            except:
                print(f"   Error text: {e.response.text}")
        return None

def view_recent_data(vehicle_id):
    """Show recent telemetry data for the vehicle"""
    try:
        print("\n📈 Recent Telemetry Data:")
        response = requests.get(f"{API_BASE_URL}/api/telemetry/vehicle/{vehicle_id}?limit=5")
        readings = response.json()
        
        if not readings:
            print("   No telemetry data found.")
            return
            
        for i, reading in enumerate(readings, 1):
            print(f"\n   #{i} - {reading['timestamp']}")
            metrics = reading.get('metrics', {})
            for metric, value in sorted(metrics.items()):
                print(f"      {metric}: {value}")
                
    except Exception as e:
        print(f"❌ Error fetching recent data: {e}")

def main():
    """Main interactive loop"""
    print("📊 Vehicle Telemetry Data Sender")
    print("=" * 40)
    
    while True:
        try:
            # Get vehicles
            vehicles = get_vehicles()
            if not vehicles:
                print("\n❌ No vehicles available. Please create a vehicle first.")
                print("   Run: python interactive_vehicle_creator.py")
                break
            
            # Select vehicle
            vehicle = select_vehicle(vehicles)
            if not vehicle:
                break
            
            # Get telemetry data
            telemetry_data = get_telemetry_input(vehicle)
            if not telemetry_data:
                continue
            
            # Show preview
            print(f"\n📋 Telemetry Data Preview:")
            print(json.dumps(telemetry_data, indent=2))
            
            # Confirm and send
            confirm = input("\n✅ Send this telemetry data? (y/n): ").lower()
            if confirm == 'y':
                result = send_telemetry(telemetry_data)
                if result:
                    view_recent_data(vehicle["id"])
                    
                    # Show stats
                    print(f"\n📊 View vehicle stats: {API_BASE_URL}/api/telemetry/vehicle/{vehicle['id']}/stats")
            
            # Continue?
            another = input("\n🔄 Send more telemetry data? (y/n): ").lower()
            if another != 'y':
                break
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue
    
    print(f"\n🌐 View all data at: {API_BASE_URL}/docs")

if __name__ == "__main__":
    main()