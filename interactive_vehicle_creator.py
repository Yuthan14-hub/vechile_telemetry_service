#!/usr/bin/env python3
"""
Interactive Vehicle Creation Tool
Run this script to create vehicles with your custom inputs.
"""

import requests
import json

API_BASE_URL = "http://localhost:8000"

def get_user_input():
    """Get vehicle information from user input"""
    print("🚗 Vehicle Creation Tool")
    print("=" * 40)
    
    # Basic vehicle info
    vin = input("Enter VIN (17 characters): ").upper()
    make = input("Enter vehicle make (e.g., Toyota, Tesla, Ford): ")
    model = input("Enter vehicle model (e.g., Camry, Model 3): ")
    year = int(input("Enter year (e.g., 2023): "))
    license_plate = input("Enter license plate (optional): ") or None
    
    # Owner info (optional)
    print("\n👤 Owner Information (optional - press Enter to skip)")
    owner_name = input("Owner name: ") or None
    owner_email = input("Owner email: ") or None  
    owner_phone = input("Owner phone: ") or None
    
    # Vehicle specifications (optional)
    print("\n⚙️  Vehicle Specifications (optional - press Enter to skip)")
    fuel_type = input("Fuel type (gasoline/diesel/electric/hybrid/hydrogen): ") or None
    transmission = input("Transmission (manual/automatic/cvt): ") or None
    color = input("Color: ") or None
    weight = input("Weight (kg): ")
    max_speed = input("Max speed (km/h): ")
    
    # Build vehicle data
    vehicle_data = {
        "vin": vin,
        "make": make, 
        "model": model,
        "year": year
    }
    
    if license_plate:
        vehicle_data["license_plate"] = license_plate
    
    # Add owner info if provided
    if any([owner_name, owner_email, owner_phone]):
        owner = {}
        if owner_name: owner["name"] = owner_name
        if owner_email: owner["email"] = owner_email
        if owner_phone: owner["phone"] = owner_phone
        vehicle_data["owner"] = owner
    
    # Add specifications if provided
    specs = {}
    if fuel_type: specs["fuel_type"] = fuel_type
    if transmission: specs["transmission"] = transmission  
    if color: specs["color"] = color
    if weight: specs["weight"] = float(weight)
    if max_speed: specs["max_speed"] = float(max_speed)
    
    if specs:
        vehicle_data["specifications"] = specs
    
    return vehicle_data

def create_vehicle(vehicle_data):
    """Create vehicle via API"""
    try:
        print("\n🚀 Creating vehicle...")
        response = requests.post(
            f"{API_BASE_URL}/api/vehicles/",
            json=vehicle_data
        )
        response.raise_for_status()
        
        vehicle = response.json()
        print("✅ Vehicle created successfully!")
        print(f"   ID: {vehicle['id']}")
        print(f"   VIN: {vehicle['vin']}")
        print(f"   Vehicle: {vehicle['make']} {vehicle['model']} ({vehicle['year']})")
        
        return vehicle
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to create vehicle: {e}")
        if hasattr(e, 'response') and e.response:
            try:
                error_detail = e.response.json()
                print(f"   Error details: {error_detail}")
            except:
                print(f"   Error text: {e.response.text}")
        return None

def main():
    """Main interactive loop"""
    while True:
        try:
            vehicle_data = get_user_input()
            
            print(f"\n📋 Review your input:")
            print(json.dumps(vehicle_data, indent=2))
            
            confirm = input("\n✅ Create this vehicle? (y/n): ").lower()
            if confirm == 'y':
                vehicle = create_vehicle(vehicle_data)
                if vehicle:
                    print(f"\n🔍 View at: {API_BASE_URL}/api/vehicles/{vehicle['id']}")
            
            another = input("\n🔄 Create another vehicle? (y/n): ").lower()
            if another != 'y':
                break
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue
    
    # Show all vehicles
    try:
        response = requests.get(f"{API_BASE_URL}/api/vehicles/")
        vehicles = response.json()
        
        print(f"\n📊 Total vehicles in system: {len(vehicles)}")
        for v in vehicles:
            print(f"   - {v['make']} {v['model']} ({v['vin']})")
            
        print(f"\n🌐 View all vehicles: {API_BASE_URL}/api/vehicles/")
        print(f"📖 API documentation: {API_BASE_URL}/docs")
        
    except Exception as e:
        print(f"Error fetching vehicles: {e}")

if __name__ == "__main__":
    main()