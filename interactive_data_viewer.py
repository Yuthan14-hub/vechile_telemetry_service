#!/usr/bin/env python3
"""
Interactive Data Viewer Tool
Run this script to query and view stored vehicle and telemetry data.
"""

import requests
import json
from datetime import datetime, timedelta

API_BASE_URL = "http://localhost:8000"

def show_menu():
    """Display main menu"""
    print("\n🔍 Vehicle Telemetry Data Viewer")
    print("=" * 40)
    print("1. View all vehicles")
    print("2. View vehicle details")
    print("3. View telemetry statistics") 
    print("4. View recent telemetry data")
    print("5. Search vehicles by filters")
    print("6. View aggregate statistics")
    print("7. Test API health")
    print("0. Exit")
    return input("\nSelect option (0-7): ")

def view_all_vehicles():
    """Display all vehicles"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/vehicles/")
        vehicles = response.json()
        
        print(f"\n🚗 All Vehicles ({len(vehicles)} total)")
        print("-" * 50)
        
        if not vehicles:
            print("No vehicles found.")
            return
            
        for vehicle in vehicles:
            owner = vehicle.get('owner', {})
            specs = vehicle.get('specifications', {})
            
            print(f"\n📋 {vehicle['make']} {vehicle['model']} ({vehicle['year']})")
            print(f"   ID: {vehicle['id']}")
            print(f"   VIN: {vehicle['vin']}")
            print(f"   License: {vehicle.get('license_plate', 'N/A')}")
            print(f"   Active: {'✅' if vehicle['is_active'] else '❌'}")
            
            if owner.get('name'):
                print(f"   Owner: {owner['name']}")
            if specs.get('fuel_type'):
                print(f"   Fuel Type: {specs['fuel_type']}")
            if specs.get('color'):
                print(f"   Color: {specs['color']}")
                
    except Exception as e:
        print(f"❌ Error fetching vehicles: {e}")

def view_vehicle_details():
    """View detailed vehicle information"""
    try:
        vehicles = requests.get(f"{API_BASE_URL}/api/vehicles/").json()
        if not vehicles:
            print("❌ No vehicles found.")
            return
            
        print("\n🚗 Select Vehicle:")
        for i, v in enumerate(vehicles, 1):
            print(f"   {i}. {v['make']} {v['model']} ({v['vin'][:8]}...)")
        
        choice = int(input(f"Enter choice (1-{len(vehicles)}): ")) - 1
        if not (0 <= choice < len(vehicles)):
            print("Invalid choice.")
            return
            
        vehicle = vehicles[choice]
        
        print(f"\n📋 Vehicle Details: {vehicle['make']} {vehicle['model']}")
        print("=" * 50)
        print(json.dumps(vehicle, indent=2))
        
        # Get latest telemetry
        response = requests.get(f"{API_BASE_URL}/api/telemetry/vehicle/{vehicle['id']}/latest")
        latest = response.json()
        
        if latest:
            print(f"\n📊 Latest Telemetry Reading:")
            print(f"   Timestamp: {latest['timestamp']}")
            print(f"   Metrics: {len(latest.get('metrics', {}))}")
            for metric, value in latest.get('metrics', {}).items():
                print(f"      {metric}: {value}")
        else:
            print("\n📊 No telemetry data available.")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def view_telemetry_stats():
    """View telemetry statistics for a vehicle"""
    try:
        vehicles = requests.get(f"{API_BASE_URL}/api/vehicles/").json()
        if not vehicles:
            print("❌ No vehicles found.")
            return
            
        print("\n🚗 Select Vehicle for Statistics:")
        for i, v in enumerate(vehicles, 1):
            print(f"   {i}. {v['make']} {v['model']}")
        
        choice = int(input(f"Enter choice (1-{len(vehicles)}): ")) - 1
        if not (0 <= choice < len(vehicles)):
            print("Invalid choice.")
            return
            
        vehicle = vehicles[choice]
        
        print("\n📅 Select Time Range:")
        print("   1. Last hour (1h)")
        print("   2. Last 24 hours (24h)")  
        print("   3. Last week (7d)")
        print("   4. Last month (30d)")
        
        time_ranges = {"1": "1h", "2": "24h", "3": "7d", "4": "30d"}
        time_choice = input("Enter choice (1-4): ")
        time_range = time_ranges.get(time_choice, "24h")
        
        response = requests.get(f"{API_BASE_URL}/api/telemetry/vehicle/{vehicle['id']}/stats?time_range={time_range}")
        stats = response.json()
        
        if not stats:
            print(f"\n❌ No telemetry data found for {time_range} period.")
            return
            
        print(f"\n📊 Telemetry Statistics - {vehicle['make']} {vehicle['model']} ({time_range})")
        print("=" * 60)
        print(f"Total Readings: {stats['total_readings']}")
        print(f"Time Range: {stats['first_reading']} to {stats['last_reading']}")
        
        print(f"\nMetric Statistics:")
        print(f"{'Metric':<20} {'Count':<8} {'Min':<10} {'Max':<10} {'Avg':<10}")
        print("-" * 60)
        
        for metric, data in stats.get('metrics', {}).items():
            print(f"{metric:<20} {data['count']:<8} {data['min_value']:<10.2f} {data['max_value']:<10.2f} {data['avg_value']:<10.2f}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def view_recent_telemetry():
    """View recent telemetry readings"""
    try:
        vehicles = requests.get(f"{API_BASE_URL}/api/vehicles/").json()
        if not vehicles:
            print("❌ No vehicles found.")
            return
            
        print("\n🚗 Select Vehicle:")
        for i, v in enumerate(vehicles, 1):
            print(f"   {i}. {v['make']} {v['model']}")
        
        choice = int(input(f"Enter choice (1-{len(vehicles)}): ")) - 1
        if not (0 <= choice < len(vehicles)):
            print("Invalid choice.")  
            return
            
        vehicle = vehicles[choice]
        
        limit = input("\nNumber of recent readings (default 10): ") or "10"
        
        response = requests.get(f"{API_BASE_URL}/api/telemetry/vehicle/{vehicle['id']}?limit={limit}")
        readings = response.json()
        
        if not readings:
            print("❌ No telemetry data found.")
            return
            
        print(f"\n📈 Recent Telemetry - {vehicle['make']} {vehicle['model']} (Last {len(readings)} readings)")
        print("=" * 70)
        
        for i, reading in enumerate(readings, 1):
            print(f"\n#{i} - {reading['timestamp']}")
            
            location = reading.get('location', {})
            if location.get('latitude'):
                print(f"   📍 Location: {location['latitude']:.4f}, {location['longitude']:.4f}")
            
            metrics = reading.get('metrics', {})
            if metrics:
                print("   📊 Metrics:")
                for metric, value in sorted(metrics.items()):
                    print(f"      {metric}: {value}")
            
            if reading.get('device_id'):
                print(f"   🔧 Device: {reading['device_id']}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

def search_vehicles():
    """Search vehicles with filters"""
    try:
        print("\n🔍 Vehicle Search Filters (press Enter to skip):")
        
        make = input("   Make (e.g., Toyota): ") or None
        model = input("   Model (e.g., Camry): ") or None  
        year = input("   Year (e.g., 2023): ") or None
        is_active = input("   Active only? (y/n): ").lower()
        
        params = {}
        if make: params["make"] = make
        if model: params["model"] = model
        if year: params["year"] = year
        if is_active == 'y': params["is_active"] = True
        elif is_active == 'n': params["is_active"] = False
        
        response = requests.get(f"{API_BASE_URL}/api/vehicles/", params=params)
        vehicles = response.json()
        
        print(f"\n🔍 Search Results ({len(vehicles)} vehicles found)")
        print("-" * 50)
        
        if not vehicles:
            print("No vehicles match your filters.")
            return
            
        for vehicle in vehicles:
            print(f"\n📋 {vehicle['make']} {vehicle['model']} ({vehicle['year']})")
            print(f"   VIN: {vehicle['vin']}")
            print(f"   Active: {'✅' if vehicle['is_active'] else '❌'}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def view_aggregate_stats():
    """View system-wide statistics"""
    try:
        # Vehicle stats
        response = requests.get(f"{API_BASE_URL}/api/vehicles/stats")
        vehicle_stats = response.json()
        
        # Telemetry stats  
        response = requests.get(f"{API_BASE_URL}/api/telemetry/stats")
        telemetry_stats = response.json()
        
        print(f"\n📊 System-Wide Statistics")
        print("=" * 40)
        
        print(f"\n🚗 Vehicle Statistics:")
        print(f"   Total Vehicles: {vehicle_stats['total']}")
        print(f"   Active Vehicles: {vehicle_stats['active']}")
        print(f"   Inactive Vehicles: {vehicle_stats['inactive']}")
        
        if vehicle_stats.get('by_make'):
            print(f"\n   By Make:")
            for make, count in vehicle_stats['by_make'].items():
                print(f"      {make}: {count}")
        
        print(f"\n📊 Telemetry Statistics:")
        print(f"   Total Readings: {telemetry_stats['total_readings']}")
        print(f"   Vehicles with Data: {telemetry_stats['total_vehicles']}")
        print(f"   Recent Activity: {telemetry_stats['vehicles_with_recent_data']} vehicles")
        
        if telemetry_stats.get('oldest_reading'):
            print(f"   Data Range: {telemetry_stats['oldest_reading']} to {telemetry_stats['newest_reading']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_api_health():
    """Test API health and connectivity"""
    try:
        print("\n🏥 Testing API Health...")
        
        # Health check
        response = requests.get(f"{API_BASE_URL}/health")
        health = response.json()
        
        print("✅ API Health Check:")
        print(f"   Status: {health['status']}")
        print(f"   Service: {health['service']}")
        print(f"   Version: {health['version']}")
        print(f"   Timestamp: {health['timestamp']}")
        
        # Test endpoints
        endpoints = [
            ("/api/vehicles/", "Vehicles"),
            ("/api/telemetry/stats", "Telemetry Stats"),
            ("/docs", "API Documentation")
        ]
        
        print(f"\n🔗 Testing Endpoints:")
        for endpoint, name in endpoints:
            try:
                resp = requests.get(f"{API_BASE_URL}{endpoint}")
                status = "✅" if resp.status_code == 200 else "❌"
                print(f"   {status} {name}: HTTP {resp.status_code}")
            except Exception as e:
                print(f"   ❌ {name}: {e}")
                
        print(f"\n🌐 Access URLs:")
        print(f"   API Docs: {API_BASE_URL}/docs")
        print(f"   Health: {API_BASE_URL}/health")
        
    except Exception as e:
        print(f"❌ Error testing API: {e}")

def main():
    """Main interactive loop"""
    while True:
        try:
            choice = show_menu()
            
            if choice == "1":
                view_all_vehicles()
            elif choice == "2":
                view_vehicle_details()
            elif choice == "3":
                view_telemetry_stats()
            elif choice == "4":
                view_recent_telemetry()
            elif choice == "5":
                search_vehicles()
            elif choice == "6":
                view_aggregate_stats()
            elif choice == "7":
                test_api_health()
            elif choice == "0":
                print("\n👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please try again.")
                
            input("\nPress Enter to continue...")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()