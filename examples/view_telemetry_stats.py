#!/usr/bin/env python3
"""
Example script to view telemetry statistics and data from the Vehicle Telemetry API.

This script demonstrates how to:
1. View aggregate telemetry statistics
2. Get vehicle-specific telemetry statistics
3. Retrieve recent telemetry data
4. Display the information in a readable format
"""

import requests
import json
from datetime import datetime
from typing import List, Dict, Any

# API configuration
API_BASE_URL = "http://localhost:8000"
VEHICLES_URL = f"{API_BASE_URL}/api/vehicles/"
TELEMETRY_URL = f"{API_BASE_URL}/api/telemetry/"

def get_vehicles() -> List[Dict[str, Any]]:
    """Fetch all vehicles from the API"""
    try:
        response = requests.get(VEHICLES_URL)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to fetch vehicles: {e}")
        return []

def get_aggregate_stats() -> Dict[str, Any]:
    """Get aggregate telemetry statistics"""
    try:
        response = requests.get(f"{TELEMETRY_URL}stats")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to fetch aggregate stats: {e}")
        return {}

def get_vehicle_stats(vehicle_id: str, time_range: str = "24h") -> Dict[str, Any]:
    """Get telemetry statistics for a specific vehicle"""
    try:
        response = requests.get(
            f"{TELEMETRY_URL}vehicle/{vehicle_id}/stats",
            params={"time_range": time_range}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to fetch vehicle stats: {e}")
        return {}

def get_recent_telemetry(vehicle_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Get recent telemetry data for a vehicle"""
    try:
        response = requests.get(
            f"{TELEMETRY_URL}vehicle/{vehicle_id}",
            params={"limit": limit}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to fetch recent telemetry: {e}")
        return []

def get_latest_reading(vehicle_id: str) -> Dict[str, Any]:
    """Get the latest telemetry reading for a vehicle"""
    try:
        response = requests.get(f"{TELEMETRY_URL}vehicle/{vehicle_id}/latest")
        response.raise_for_status()
        return response.json() or {}
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to fetch latest reading: {e}")
        return {}

def format_datetime(dt_string: str) -> str:
    """Format datetime string for display"""
    if not dt_string:
        return "N/A"
    try:
        dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    except:
        return dt_string

def format_number(value, decimals: int = 2) -> str:
    """Format number for display"""
    if value is None:
        return "N/A"
    if isinstance(value, (int, float)):
        return f"{value:.{decimals}f}"
    return str(value)

def display_aggregate_stats(stats: Dict[str, Any]):
    """Display aggregate telemetry statistics"""
    print("📊 AGGREGATE TELEMETRY STATISTICS")
    print("=" * 50)
    print(f"Total Vehicles: {stats.get('total_vehicles', 0)}")
    print(f"Total Readings: {stats.get('total_readings', 0)}")
    print(f"Vehicles with Recent Data: {stats.get('vehicles_with_recent_data', 0)}")
    print(f"Oldest Reading: {format_datetime(stats.get('oldest_reading'))}")
    print(f"Newest Reading: {format_datetime(stats.get('newest_reading'))}")

def display_vehicle_stats(vehicle: Dict[str, Any], stats: Dict[str, Any], time_range: str):
    """Display statistics for a specific vehicle"""
    print(f"\n🚗 VEHICLE STATISTICS - {vehicle['make']} {vehicle['model']}")
    print(f"Vehicle ID: {vehicle['id']}")
    print(f"License Plate: {vehicle.get('license_plate', 'N/A')}")
    print(f"Time Range: {time_range}")
    print("-" * 50)
    
    if not stats:
        print("No telemetry data available for this vehicle in the specified time range.")
        return
    
    print(f"Total Readings: {stats.get('total_readings', 0)}")
    print(f"First Reading: {format_datetime(stats.get('first_reading'))}")
    print(f"Last Reading: {format_datetime(stats.get('last_reading'))}")
    
    metrics = stats.get('metrics', {})
    if metrics:
        print("\nMetric Statistics:")
        print(f"{'Metric':<20} {'Count':<8} {'Min':<10} {'Max':<10} {'Avg':<10} {'Latest':<10}")
        print("-" * 70)
        
        for metric_name, metric_stats in metrics.items():
            print(
                f"{metric_name:<20} "
                f"{metric_stats.get('count', 0):<8} "
                f"{format_number(metric_stats.get('min_value'), 1):<10} "
                f"{format_number(metric_stats.get('max_value'), 1):<10} "
                f"{format_number(metric_stats.get('avg_value'), 1):<10} "
                f"{format_number(metric_stats.get('latest_value'), 1):<10}"
            )

def display_recent_readings(vehicle: Dict[str, Any], readings: List[Dict[str, Any]], limit: int):
    """Display recent telemetry readings for a vehicle"""
    print(f"\n📈 RECENT TELEMETRY DATA - {vehicle['make']} {vehicle['model']} (Last {limit} readings)")
    print("-" * 70)
    
    if not readings:
        print("No recent telemetry data available.")
        return
    
    for i, reading in enumerate(readings, 1):
        print(f"\n#{i} - {format_datetime(reading.get('timestamp'))}")
        
        # Display location if available
        location = reading.get('location', {})
        if location.get('latitude') and location.get('longitude'):
            print(f"   Location: {location['latitude']:.4f}, {location['longitude']:.4f}")
        
        # Display metrics
        metrics = reading.get('metrics', {})
        if metrics:
            print("   Metrics:")
            for metric, value in sorted(metrics.items()):
                print(f"     {metric}: {format_number(value)}")
        
        if reading.get('device_id'):
            print(f"   Device: {reading['device_id']}")

def display_latest_reading(vehicle: Dict[str, Any], reading: Dict[str, Any]):
    """Display the latest telemetry reading for a vehicle"""
    print(f"\n🕐 LATEST READING - {vehicle['make']} {vehicle['model']}")
    print("-" * 50)
    
    if not reading:
        print("No telemetry data available.")
        return
    
    print(f"Timestamp: {format_datetime(reading.get('timestamp'))}")
    print(f"Reading ID: {reading.get('id')}")
    
    # Display location
    location = reading.get('location', {})
    if location.get('latitude') and location.get('longitude'):
        print(f"Location: {location['latitude']:.6f}, {location['longitude']:.6f}")
        if location.get('altitude'):
            print(f"Altitude: {format_number(location['altitude'])} meters")
    
    # Display metrics in a formatted way
    metrics = reading.get('metrics', {})
    if metrics:
        print("\nCurrent Metrics:")
        
        # Group related metrics
        speed_metrics = ['speed', 'acceleration', 'rpm']
        power_metrics = ['battery_level', 'fuel_level', 'voltage', 'current']
        temp_metrics = ['engine_temperature', 'coolant_temperature']
        pressure_metrics = ['tire_pressure', 'oil_pressure', 'brake_pressure']
        
        def display_metric_group(group_name: str, metric_names: List[str]):
            group_metrics = {k: v for k, v in metrics.items() if k in metric_names}
            if group_metrics:
                print(f"\n  {group_name}:")
                for metric, value in group_metrics.items():
                    unit = get_metric_unit(metric)
                    print(f"    {metric.replace('_', ' ').title()}: {format_number(value)}{unit}")
        
        display_metric_group("Speed & Motion", speed_metrics)
        display_metric_group("Power & Energy", power_metrics)
        display_metric_group("Temperature", temp_metrics)
        display_metric_group("Pressure", pressure_metrics)
        
        # Display other metrics
        displayed_metrics = set(speed_metrics + power_metrics + temp_metrics + pressure_metrics)
        other_metrics = {k: v for k, v in metrics.items() if k not in displayed_metrics}
        if other_metrics:
            print("\n  Other Metrics:")
            for metric, value in other_metrics.items():
                unit = get_metric_unit(metric)
                print(f"    {metric.replace('_', ' ').title()}: {format_number(value)}{unit}")

def get_metric_unit(metric: str) -> str:
    """Get the unit for a metric"""
    units = {
        'speed': ' km/h',
        'acceleration': ' m/s²',
        'rpm': ' RPM',
        'battery_level': '%',
        'fuel_level': '%',
        'voltage': 'V',
        'current': 'A',
        'engine_temperature': '°C',
        'coolant_temperature': '°C',
        'tire_pressure': ' PSI',
        'oil_pressure': ' PSI',
        'brake_pressure': ' PSI',
        'odometer': ' km',
        'gps_latitude': '°',
        'gps_longitude': '°'
    }
    return units.get(metric, '')

def main():
    """Main function to display telemetry statistics and data"""
    print("📊 Vehicle Telemetry Statistics Viewer")
    print(f"API URL: {API_BASE_URL}")
    print("=" * 70)
    
    # Get aggregate statistics
    aggregate_stats = get_aggregate_stats()
    if aggregate_stats:
        display_aggregate_stats(aggregate_stats)
    
    # Get vehicles
    vehicles = get_vehicles()
    if not vehicles:
        print("\n❌ No vehicles found.")
        return
    
    # Display statistics for each vehicle
    for vehicle in vehicles:
        # Get vehicle statistics for different time ranges
        for time_range in ["1h", "24h", "7d"]:
            stats = get_vehicle_stats(vehicle['id'], time_range)
            if stats:  # Only display if there's data
                display_vehicle_stats(vehicle, stats, time_range)
                break  # Show only the first time range with data
        
        # Get and display latest reading
        latest = get_latest_reading(vehicle['id'])
        if latest:
            display_latest_reading(vehicle, latest)
        
        # Get and display recent readings
        recent = get_recent_telemetry(vehicle['id'], limit=5)
        if recent:
            display_recent_readings(vehicle, recent, 5)
    
    print("\n" + "=" * 70)
    print(f"🎉 Statistics viewing complete!")
    print(f"📖 API documentation: {API_BASE_URL}/docs")
    print(f"🔍 Explore more at: {API_BASE_URL}/api/telemetry/stats")

if __name__ == "__main__":
    main()