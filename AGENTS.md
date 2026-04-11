# Agent Development Guide

This document provides guidance for AI agents working on the Pet Store project.

## Project Overview

- **Language**: Python 3.12
- **Framework**: FastAPI
- **Database**: SQLite (file-based)
- **Pattern**: MVC (MVP) → Concept Design / WYSIWID (planned refactor)

## Development Commands

```bash
# Install dependencies and create venv
uv sync

# Run development server with auto-reload
uv run dev

# Run production server
uv run start

# Format code
ruff format .

# Lint code
ruff check .

# Fix linting issues automatically
ruff check --fix .

# Type checking
uv run mypy .

## Testing

Run tests with:

```bash
uv run pytest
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
```

## Project Structure

```
wysiwid-petstore-py/
├── pyproject.toml          # Project configuration
├── .python-version       # Python 3.12
├── AGENTS.md            # This file
├── README.md            # User documentation
├── .gitignore
└── app/
    ├── __init__.py
    ├── main.py          # FastAPI app entry
    ├── database.py     # SQLAlchemy setup
    ├── models.py       # SQLAlchemy models
    ├── schemas.py      # Pydantic schemas
    ├── routers/       # API route handlers
    │   └── pets.py
    └── services/      # Business logic
        ├── adoption_service.py
        ├── inventory_service.py
        └── notification_service.py
```

## Coding Conventions

1. **No comments** in code except docstrings on public APIs
2. **Type hints required** on all function signatures
3. **Use Pydantic** for request/response validation (schemas.py)
4. **Use SQLAlchemy** for database models (models.py)
5. **Follow FastAPI** patterns for API routes
6. **Import organization**: stdlib → third-party → local

## Architecture Notes

### Current (MVC Pattern)

- **Model**: SQLAlchemy models in `models.py`
- **View**: FastAPI routes in `routers/pets.py`
- **Controller**: Service classes in `services/`

### Planned Refactor (Concept Design / WYSIWID)

After the MVP is working, the application will be refactored to follow the Concept Design pattern:

- **Concept**: The core business domain model (Pet, Adoption)
- **Design**: The UI/API surface that expresses the concept
- **WYSIWID**: What You See Is What It Does - the interface is the implementation

This refactor will eliminate the MVC abstraction layering and make the code more direct and expressive.

## Testing

Testing will be added in a future phase. Test structure will follow:

```
tests/
├── __init__.py
├── test_pets.py
└── test_adoption.py
```

Run tests with: `uv run pytest`