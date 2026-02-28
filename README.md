# Vehicle Telemetry Service

A comprehensive backend service for collecting and storing vehicle operational data such as speed, temperature, and energy-related metrics. The system handles structured inputs and allows retrieval of recent telemetry information for individual vehicles.

## Features

- **Vehicle Management**: Create, read, update, and delete vehicle records
- **Telemetry Data Collection**: Store real-time vehicle operational metrics
- **Data Retrieval**: Query recent telemetry data with flexible filtering
- **Statistics & Analytics**: Get insights from telemetry data
- **Batch Processing**: Handle multiple telemetry readings efficiently
- **Data Retention**: Automatic cleanup of old telemetry data
- **RESTful API**: Well-documented API endpoints with FastAPI

## Supported Telemetry Metrics

The service supports the following vehicle operational metrics:

- `speed` - Vehicle speed in km/h
- `engine_temperature` - Engine temperature in Celsius
- `battery_level` - Battery charge level (0-100%)
- `fuel_level` - Fuel level (0-100%)
- `tire_pressure` - Tire pressure in PSI
- `rpm` - Engine RPM
- `odometer` - Total distance traveled
- `gps_latitude` - GPS latitude coordinate
- `gps_longitude` - GPS longitude coordinate
- `acceleration` - Vehicle acceleration
- `brake_pressure` - Brake system pressure
- `coolant_temperature` - Coolant temperature
- `oil_pressure` - Engine oil pressure
- `voltage` - Electrical system voltage
- `current` - Electrical current

## Technology Stack

- **Python 3.8+**
- **FastAPI** - Modern, fast web framework
- **Pydantic** - Data validation and serialization
- **Uvicorn** - ASGI server
- **In-Memory Storage** - For demo purposes (easily extensible to databases)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd vehicle-telemetry-service
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment (optional):**
   ```bash
   cp .env.example .env
   # Edit .env file with your settings
   ```

## Running the Service

1. **Start the server:**
   ```bash
   python main.py
   ```
   
   Or using uvicorn directly:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Access the API:**
   - API Documentation: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc
   - Health check: http://localhost:8000/health

## Interactive Testing Tools

The project includes several interactive command-line tools for easy testing and development:

### Quick Setup & Test
```bash
# Run complete system test with sample data
python quick_test.py
```

### Interactive Vehicle Creation
```bash
# Create vehicles interactively with guided prompts
python interactive_vehicle_creator.py
```

### Interactive Telemetry Data Entry
```bash
# Add telemetry readings with step-by-step guidance
python interactive_telemetry_sender.py
```

### Interactive Data Viewer
```bash
# Browse and analyze stored data interactively
python interactive_data_viewer.py
```

### Quick Testing Workflow
```bash
# 1. Start with creating vehicles
python interactive_vehicle_creator.py

# 2. Add telemetry data
python interactive_telemetry_sender.py

# 3. View and analyze data
python interactive_data_viewer.py

# Or use the web interface:
# http://localhost:8000/docs
```

## API Endpoints

### Vehicle Management

- `POST /api/vehicles/` - Create a new vehicle
- `GET /api/vehicles/` - Get all vehicles with filtering
- `GET /api/vehicles/{vehicle_id}` - Get vehicle by ID
- `GET /api/vehicles/vin/{vin}` - Get vehicle by VIN
- `PUT /api/vehicles/{vehicle_id}` - Update vehicle
- `DELETE /api/vehicles/{vehicle_id}` - Delete vehicle (soft delete)
- `GET /api/vehicles/stats` - Get vehicle statistics

### Telemetry Data

- `POST /api/telemetry/` - Store single telemetry reading
- `POST /api/telemetry/batch` - Store multiple readings
- `GET /api/telemetry/vehicle/{vehicle_id}` - Get vehicle telemetry data
- `GET /api/telemetry/vehicle/{vehicle_id}/latest` - Get latest reading
- `GET /api/telemetry/vehicle/{vehicle_id}/stats` - Get telemetry statistics
- `GET /api/telemetry/stats` - Get aggregate statistics
- `DELETE /api/telemetry/cleanup` - Clean up old data

## Usage Examples

### Create a Vehicle

```bash
curl -X POST "http://localhost:8000/api/vehicles/" \
     -H "Content-Type: application/json" \
     -d '{
       "vin": "1HGBH41JXMN109186",
       "make": "Toyota",
       "model": "Camry",
       "year": 2023,
       "license_plate": "ABC123",
       "specifications": {
         "fuel_type": "gasoline",
         "transmission": "automatic",
         "color": "blue"
       }
     }'
```

### Store Telemetry Data

```bash
curl -X POST "http://localhost:8000/api/telemetry/" \
     -H "Content-Type: application/json" \
     -d '{
       "vehicle_id": "vehicle-uuid-here",
       "metrics": {
         "speed": 65.5,
         "engine_temperature": 95.2,
         "battery_level": 78.0,
         "fuel_level": 45.8,
         "gps_latitude": 40.7128,
         "gps_longitude": -74.0060
       },
       "location": {
         "latitude": 40.7128,
         "longitude": -74.0060
       },
       "device_id": "device-001"
     }'
```

### Get Recent Telemetry

```bash
curl "http://localhost:8000/api/telemetry/vehicle/{vehicle_id}?limit=50&metrics=speed,engine_temperature"
```

## Data Models

### Vehicle
```python
{
  "id": "uuid",
  "vin": "17-character VIN",
  "make": "Vehicle manufacturer",
  "model": "Vehicle model",
  "year": 2023,
  "license_plate": "License plate number",
  "owner": {
    "name": "Owner name",
    "email": "owner@example.com",
    "phone": "+1-555-0123"
  },
  "specifications": {
    "fuel_type": "gasoline|diesel|electric|hybrid|hydrogen",
    "transmission": "manual|automatic|cvt",
    "color": "Vehicle color",
    "weight": 1500.5,
    "max_speed": 180.0
  },
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "is_active": true
}
```

### Telemetry Reading
```python
{
  "id": "uuid",
  "vehicle_id": "vehicle-uuid",
  "timestamp": "2023-01-01T12:00:00Z",
  "location": {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "altitude": 10.5,
    "accuracy": 5.0
  },
  "metrics": {
    "speed": 65.5,
    "engine_temperature": 95.2,
    "battery_level": 78.0
  },
  "device_id": "telematics-device-001",
  "created_at": "2023-01-01T12:00:00Z"
}
```

## Configuration

The service can be configured via environment variables:

- `PORT` - Server port (default: 8000)
- `DEBUG` - Enable debug mode (default: true)
- `MAX_RECORDS_PER_VEHICLE` - Max telemetry records per vehicle (default: 1000)
- `DATA_RETENTION_DAYS` - Days to retain telemetry data (default: 7)

## Data Storage

Currently, the service uses in-memory storage for demonstration purposes. In a production environment, you would typically integrate with:

- **PostgreSQL** - For structured vehicle and telemetry data
- **InfluxDB** - For time-series telemetry data
- **MongoDB** - For flexible document storage
- **Redis** - For caching and real-time data

## Future Enhancements

- [ ] Database integration (PostgreSQL, MongoDB)
- [ ] Real-time data streaming (WebSockets)
- [ ] Authentication and authorization
- [ ] Rate limiting and throttling
- [ ] Data visualization dashboard
- [ ] Advanced analytics and machine learning
- [ ] Alert system for anomalies
- [ ] Data export functionality
- [ ] Docker containerization
- [ ] Kubernetes deployment

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.