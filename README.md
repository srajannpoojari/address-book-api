# Address Book API

A production-quality FastAPI REST API for an Address Book application using SQLite, SQLAlchemy ORM, and Pydantic validation.

## Features

- ✅ FastAPI with automatic OpenAPI/Swagger documentation
- ✅ SQLite database with SQLAlchemy ORM
- ✅ Pydantic request/response validation
- ✅ CRUD operations for addresses
- ✅ Haversine formula for distance-based queries
- ✅ Request logging middleware
- ✅ Automatic database initialization
- ✅ Proper error handling and HTTP status codes
- ✅ Type hints throughout

## Project Structure

```
address-book-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app entrypoint, logging, middleware
│   ├── database.py      # SQLAlchemy setup, session factory
│   ├── models.py        # Address SQLAlchemy model
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── crud.py          # CRUD operations, haversine logic
│   ├── routers.py       # API endpoints
│   └── utils.py         # Haversine formula utility
│
├── logs/
│   └── app.log          # Application logs
│
├── requirements.txt     # Python dependencies
├── README.md            # This file
└── .gitignore           # Git ignore patterns
```

## Installation

1. Create and activate a virtual environment:

```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

Start the development server:

```bash
cd address-book-api
python -m uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs` (Swagger UI)

Alternative docs: `http://127.0.0.1:8000/redoc` (ReDoc)

## API Endpoints

### Create Address
**POST** `/addresses/`

Request body:
```json
{
  "name": "John Doe",
  "street": "123 Main St",
  "city": "Springfield",
  "state": "IL",
  "country": "USA",
  "pincode": "62704",
  "latitude": 39.7817,
  "longitude": -89.6501
}
```

Response: `201 Created`

### Get All Addresses
**GET** `/addresses/?skip=0&limit=100`

Response: `200 OK` - List of all addresses

### Get Address by ID
**GET** `/addresses/{id}`

Response: `200 OK` - Single address

### Update Address
**PUT** `/addresses/{id}`

Request body (all fields optional):
```json
{
  "name": "Jane Doe",
  "city": "Chicago"
}
```

Response: `200 OK` - Updated address

### Delete Address
**DELETE** `/addresses/{id}`

Response: `204 No Content`

### Find Nearby Addresses (Haversine Formula)
**GET** `/addresses/nearby?latitude=39.7817&longitude=-89.6501&distance_in_km=10`

Query parameters:
- `latitude` (float, required) - Center latitude
- `longitude` (float, required) - Center longitude
- `distance_in_km` (float, required) - Search radius in kilometers

Response: `200 OK` - List of addresses within distance, sorted by distance ascending

Example response:
```json
[
  {
    "id": 1,
    "name": "John Doe",
    "street": "123 Main St",
    "city": "Springfield",
    "state": "IL",
    "country": "USA",
    "pincode": "62704",
    "latitude": 39.7817,
    "longitude": -89.6501,
    "created_at": "2026-06-27T18:30:00",
    "distance_km": 0.0
  }
]
```

### Health Check
**GET** `/health`

Response: `200 OK` - `{"status": "ok"}`

## Example Requests

### Create an address
```bash
curl -X POST "http://127.0.0.1:8000/addresses/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Smith",
    "street": "10 Downing Street",
    "city": "London",
    "country": "UK",
    "pincode": "SW1A 2AA",
    "latitude": 51.5034,
    "longitude": -0.1276
  }'
```

### List all addresses
```bash
curl "http://127.0.0.1:8000/addresses/"
```

### Get address by ID
```bash
curl "http://127.0.0.1:8000/addresses/1"
```

### Find nearby addresses
```bash
curl "http://127.0.0.1:8000/addresses/nearby?latitude=51.5034&longitude=-0.1276&distance_in_km=5"
```

### Update address
```bash
curl -X PUT "http://127.0.0.1:8000/addresses/1" \
  -H "Content-Type: application/json" \
  -d '{"city": "Westminster"}'
```

### Delete address
```bash
curl -X DELETE "http://127.0.0.1:8000/addresses/1"
```

## Database

- **Database**: SQLite (`addresses.db`)
- **Location**: Project root
- **ORM**: SQLAlchemy
- **Auto-initialization**: Tables created automatically on first run

## Logging

- **Logs location**: `logs/app.log`
- **Log rotation**: 5MB per file, 5 backups kept
- **Console logging**: Enabled
- **Request logging**: All requests logged with method, path, duration, and status

## API Documentation

The API includes auto-generated OpenAPI documentation available at:

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

## Notes

- The Haversine formula is used to calculate distances between coordinates
- For large datasets, consider using PostGIS with PostgreSQL for spatial indexing
- All responses include proper HTTP status codes and error messages
- Input validation via Pydantic ensures data integrity
- Type hints throughout the codebase for better IDE support and maintainability
