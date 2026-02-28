#!/usr/bin/env python3
"""
Example script to generate sample telemetry data for vehicles.

This script will:
1. Fetch existing vehicles from the API
2. Generate realistic telemetry data for each vehicle
3. Send the telemetry data to the API
"""

import requests
import json
import random
import time
from datetime import datetime, timedelta

# API configuration
API_BASE_URL = "http://localhost:8000"
VEHICLES_URL = f"{API_BASE_URL}/api/vehicles/"
TELEMETRY_URL = f"{API_BASE_URL}/api/telemetry/"
BATCH_TELEMETRY_URL = f"{API_BASE_URL}/api/telemetry/batch"

def get_vehicles():
    """Fetch all vehicles from the API"""
    try:
        response = requests.get(VEHICLES_URL)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to fetch vehicles: {e}")
        return []

def generate_realistic_metrics(vehicle_make, vehicle_model):
    """Generate realistic telemetry metrics based on vehicle type"""
    
    base_metrics = {
        "speed": random.uniform(0, 120),  # km/h
        "rpm": random.uniform(800, 6000),
        "engine_temperature": random.uniform(85, 105),  # Celsius
        "gps_latitude": random.uniform(40.0, 41.0),  # NYC area
        "gps_longitude": random.uniform(-74.5, -73.5),
        "tire_pressure": random.uniform(30, 35),  # PSI
        "odometer": random.uniform(10000, 150000),  # km
    }
    
    # Vehicle-specific adjustments
    if "tesla" in vehicle_make.lower() or "electric" in vehicle_model.lower():
        # Electric vehicle
        base_metrics.update({
            "battery_level": random.uniform(20, 100),  # %
            "voltage": random.uniform(350, 400),  # V
            "current": random.uniform(-50, 200),  # A (negative = regenerative braking)
        })
    else:
        # ICE vehicle
        base_metrics.update({
            "fuel_level": random.uniform(10, 100),  # %
            "oil_pressure": random.uniform(20, 60),  # PSI
            "coolant_temperature": random.uniform(80, 100),  # Celsius
        })
    
    # Add some variability based on speed
    if base_metrics["speed"] > 80:
        base_metrics["engine_temperature"] += random.uniform(5, 15)
        base_metrics["rpm"] += random.uniform(500, 1500)
    
    # Acceleration (can be negative for deceleration)
    base_metrics["acceleration"] = random.uniform(-3.0, 2.5)  # m/s²
    
    # Brake pressure (higher when decelerating)
    if base_metrics["acceleration"] < -1.0:
        base_metrics["brake_pressure"] = random.uniform(20, 80)  # PSI
    else:
        base_metrics["brake_pressure"] = random.uniform(0, 10)
    
    return base_metrics

def generate_telemetry_reading(vehicle):
    """Generate a single telemetry reading for a vehicle"""
    metrics = generate_realistic_metrics(vehicle["make"], vehicle["model"])
    
    # Create location data from GPS metrics
    location = {
        "latitude": metrics["gps_latitude"],
        "longitude": metrics["gps_longitude"],
        "altitude": random.uniform(0, 100),  # meters
        "accuracy": random.uniform(1, 10)  # meters
    }
    
    return {
        "vehicle_id": vehicle["id"],
        "timestamp": datetime.utcnow().isoformat(),
        "location": location,
        "metrics": metrics,
        "device_id": f"telematics-{vehicle['license_plate'] or vehicle['id'][:8]}"
    }

def send_telemetry_reading(reading):
    """Send a single telemetry reading to the API"""
    try:
        response = requests.post(
            TELEMETRY_URL,
            json=reading,
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send telemetry: {e}")
        return None

def send_batch_telemetry(readings):
    """Send multiple telemetry readings in batch"""
    try:
        batch_data = {"readings": readings}
        response = requests.post(
            BATCH_TELEMETRY_URL,
            json=batch_data,
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send batch telemetry: {e}")
        return None

def generate_historical_data(vehicles, hours_back=24, readings_per_hour=6):
    """Generate historical telemetry data for vehicles"""
    print(f"📈 Generating {hours_back} hours of historical data...")
    
    all_readings = []
    
    for hour_offset in range(hours_back):
        timestamp = datetime.utcnow() - timedelta(hours=hour_offset)
        
        for _ in range(readings_per_hour):
            for vehicle in vehicles:
                reading = generate_telemetry_reading(vehicle)
                # Adjust timestamp for historical data
                reading["timestamp"] = (timestamp + timedelta(
                    minutes=random.randint(0, 59)
                )).isoformat()
                all_readings.append(reading)
    
    # Send in batches to avoid overwhelming the API
    batch_size = 50
    successful_count = 0
    failed_count = 0
    
    for i in range(0, len(all_readings), batch_size):
        batch = all_readings[i:i + batch_size]
        print(f"📤 Sending batch {i//batch_size + 1}/{(len(all_readings) + batch_size - 1)//batch_size}...")
        
        result = send_batch_telemetry(batch)
        if result:
            successful_count += result.get("success_count", 0)
            failed_count += result.get("failed_count", 0)
        else:
            failed_count += len(batch)
        
        # Small delay to be nice to the API
        time.sleep(0.1)
    
    return successful_count, failed_count

def generate_realtime_data(vehicles, duration_seconds=60, interval_seconds=5):
    """Generate real-time telemetry data"""
    print(f"⏱️  Generating real-time data for {duration_seconds} seconds...")
    
    end_time = time.time() + duration_seconds
    count = 0
    
    while time.time() < end_time:
        for vehicle in vehicles:
            reading = generate_telemetry_reading(vehicle)
            result = send_telemetry_reading(reading)
            
            if result:
                count += 1
                print(f"✅ Sent reading #{count} for {vehicle['make']} {vehicle['model']}")
        
        time.sleep(interval_seconds)
    
    return count

def main():
    """Main function to generate sample telemetry data"""
    print("📊 Vehicle Telemetry Data Generator")
    print(f"API URL: {TELEMETRY_URL}")
    print("=" * 50)
    
    # Get vehicles
    vehicles = get_vehicles()
    if not vehicles:
        print("❌ No vehicles found. Please create some vehicles first.")
        print("Run: python examples/create_sample_vehicle.py")
        return
    
    print(f"🚗 Found {len(vehicles)} vehicles:")
    for vehicle in vehicles:
        print(f"   - {vehicle['make']} {vehicle['model']} (ID: {vehicle['id']})")
    
    print("\n" + "=" * 50)
    
    # Generate historical data
    hist_success, hist_failed = generate_historical_data(vehicles, hours_back=12, readings_per_hour=4)
    
    print(f"\n📈 Historical data generation complete:")
    print(f"   Successful: {hist_success}")
    print(f"   Failed: {hist_failed}")
    
    # Generate some real-time data
    print("\n" + "=" * 50)
    realtime_count = generate_realtime_data(vehicles, duration_seconds=30, interval_seconds=3)
    
    print(f"\n⏱️  Real-time data generation complete:")
    print(f"   Total readings sent: {realtime_count}")
    
    print("\n" + "=" * 50)
    print(f"🎉 Data generation complete!")
    print(f"📊 View telemetry stats: {API_BASE_URL}/api/telemetry/stats")
    print(f"🔍 View vehicle telemetry: {API_BASE_URL}/api/telemetry/vehicle/{{vehicle_id}}")
    print(f"📖 API documentation: {API_BASE_URL}/docs")

if __name__ == "__main__":
    main()