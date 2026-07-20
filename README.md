# Student Management API

A REST API built with **FastAPI** for managing student records, using an in-memory store and Pydantic models for validation.

## Endpoints

| Method | Path                          | Description                                   |
|--------|-------------------------------|------------------------------------------------|
| GET    | `/students`                   | List all students (filter by `major`, `grade`) |
| GET    | `/students/{student_id}`      | Get one student by ID                          |
| POST   | `/students`                   | Register a new student                         |
| PUT    | `/students/{student_id}`      | Update one or more fields of a student         |
| DELETE | `/students/{student_id}`      | Remove a student                               |
| GET    | `/students/count/total`       | Get the total number of registered students   |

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

## Notes

- Data lives in memory and resets whenever the server restarts. A production version would use a real database instead.
- Status codes used: `200` (success), `201` (created), `204` (deleted, no content), `404` (not found), `422` (validation error — try sending a bad email or an age of 200).
