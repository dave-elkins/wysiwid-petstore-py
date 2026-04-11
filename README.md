# Pet Store API

A FastAPI-based Pet Store application built in Python 3.12 using the MVC pattern. Planned refactor to Concept Design / WYSIWID after MVP is functional.

## Prerequisites

- [uv](https://github.com/astral-sh/uv) - Python package and version manager

## Setup

1. Clone the repository and navigate to the project directory:

```bash
cd wysiwid-petstore-py
```

2. Install dependencies and create virtual environment:

```bash
uv sync
```

3. Seed the database with sample data:

```bash
uv run python scripts/seed_db.py
```

## Running the App

### Development (auto-reload):

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

### Production:

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Documentation

Once the server is running, visit:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/pets` | List all pets |
| GET | `/pets/{pet_id}` | Get a specific pet |
| POST | `/pets` | Create a new pet |
| PUT | `/pets/{pet_id}` | Update a pet |
| DELETE | `/pets/{pet_id}` | Delete a pet |
| POST | `/pets/{pet_id}/adopt` | Process an adoption |

## Development Commands

```bash
# Format code
ruff format .

# Lint code
ruff check .

# Type checking
uv run mypy .
```

## Testing

Run the test suite:

```bash
uv run pytest
```

### Seeding the Database

Load sample data:

```bash
uv run python scripts/seed_db.py
```

Clear existing data and reseed:

```bash
uv run python scripts/seed_db.py --clear
```

Run with verbose output:

```bash
uv run pytest -v
```

Test structure:

```
tests/
├── conftest.py              # Shared fixtures
├── routers/
│   └── test_pets.py         # API endpoint tests
└── services/
    ├── test_adoption_service.py
    └── test_inventory_service.py
```

## Architecture

### Current (MVP Phase)

The application uses the classic MVC pattern:

- **Model**: SQLAlchemy models in `app/models.py`
- **View**: FastAPI routes in `app/routers/pets.py`
- **Controller**: Service classes in `app/services/`

### Planned (Refactor Phase)

After the MVP is functional, the application will be refactored to follow the **Concept Design** pattern:

- **Concept**: The core business domain model (Pet, Adoption)
- **Design**: The UI/API surface that expresses the concept
- **WYSIWID**: What You See Is What It Does - the interface is the implementation

This refactor will eliminate the MVC abstraction layering and make the code more direct and expressive.

## License

MIT