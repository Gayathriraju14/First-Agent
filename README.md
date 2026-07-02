# First-Agent
# Medical AI Receptionist Backend

A FastAPI-based backend for an AI receptionist system for medical clinics.

## Features
- Patient registration
- Appointment requests
- FAQ management
- Automated FAQ response (AI-ready)
- **Strict Policy:** No medical advice provided.

## Tech Stack
- **Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy (Async)
- **Validation:** Pydantic

## Getting Started

### Prerequisites
- Python 3.9+
- PostgreSQL

### Installation
1. Clone the repository.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the App
```bash
uvicorn app.main:app --reload
```
The API will be available at `http://localhost:8000`.
API documentation: `http://localhost:8000/docs`.

### Environment Variables
Create a `.env` file in the root directory:
```env
POSTGRES_SERVER=localhost
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=medical_receptionist
```
