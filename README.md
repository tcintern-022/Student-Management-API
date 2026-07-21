# Student Management API

A REST API built with **FastAPI** for managing student records, using an in-memory store and Pydantic models for validation.

_Part 2 update: models moved into `models.py`, added a `/students/search` endpoint._

## Project Structure

```
student-management-api/
├── main.py            # FastAPI app and all routes
├── models.py           # Pydantic models & enums
├── requirements.txt    # Python dependencies
└── README.md
```

## Endpoints

| Method | Path                          | Description                                     |
|--------|-------------------------------|--------------------------------------------------|
| GET    | `/students`                   | List all students (filter by `major`, `grade`)   |
| GET    | `/students/search`            | Search students by keyword (name/major/email)     |
| GET    | `/students/count/total`       | Get the total number of registered students      |
| GET    | `/students/{student_id}`      | Get one student by ID                             |
| POST   | `/students`                   | Register a new student                            |
| PUT    | `/students/{student_id}`      | Update one or more fields of a student            |
| DELETE | `/students/{student_id}`      | Remove a student                                  |

## Data model

Each student has:
- `full_name` (string, 2–60 chars)
- `age` (int, 15–100)
- `email` (validated email format)
- `major` (string)
- `grade` (one of: `freshman`, `sophomore`, `junior`, `senior`)

## Setup

```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

- Base URL: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Example requests

**Register a student**
```bash
curl -X POST http://127.0.0.1:8000/students \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Ayesha Khan", "age": 21, "email": "ayesha@example.com", "major": "Computer Science", "grade": "senior"}'
```

**List all students**
```bash
curl http://127.0.0.1:8000/students
```

**Filter students**
```bash
curl "http://127.0.0.1:8000/students?major=Computer Science&grade=senior"
```

**Search students**
```bash
curl "http://127.0.0.1:8000/students/search?keyword=comp"
```

**Get one student**
```bash
curl http://127.0.0.1:8000/students/1
```

**Update a student**
```bash
curl -X PUT http://127.0.0.1:8000/students/1 \
  -H "Content-Type: application/json" \
  -d '{"age": 22}'
```

**Delete a student**
```bash
curl -X DELETE http://127.0.0.1:8000/students/1
```

## Error handling

Requesting a student ID that doesn't exist (GET, PUT, or DELETE) raises an `HTTPException` with a `404 Not Found` and a clear message, e.g.:
```json
{"detail": "No student with id 999"}
```

## Status codes used

| Code | Meaning                        |
|------|----------------------------------|
| 200  | Successful GET / PUT              |
| 201  | Student created (POST)            |
| 204  | Student deleted, no content returned |
| 404  | Student ID not found               |
| 422  | Validation error (bad input, e.g. invalid email or out-of-range age) |

## Notes

- Data lives in memory and resets whenever the server restarts. A production version would use a real database instead (coming in a future session).
