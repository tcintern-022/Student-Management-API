"""
Student Management API
Built with FastAPI — demonstrates routing, path/query parameters,
Pydantic validation, HTTPException error handling, and proper status codes.

Part 2 update: Pydantic models moved to models.py, added a search endpoint.
"""

from typing import Optional

from fastapi import FastAPI, HTTPException, Query, status

from models import Grade, StudentIn, StudentOut, StudentPatch

app = FastAPI(
    title="Student Management API",
    description="A CRUD API for managing student records.",
    version="1.1.0",
)

# ---------------------------------------------------------------------------
# In-memory data store
# ---------------------------------------------------------------------------

roster: dict[int, StudentOut] = {}
_id_counter = 1


def _next_id() -> int:
    global _id_counter
    current = _id_counter
    _id_counter += 1
    return current


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", tags=["Root"])
def welcome():
    return {"message": "Student Management API is running. See /docs for interactive testing."}


@app.get("/students", response_model=list[StudentOut], tags=["Students"])
def list_students(
    major: Optional[str] = Query(None, description="Filter by major, e.g. Computer Science"),
    grade: Optional[Grade] = Query(None, description="Filter by grade level"),
):
    """
    Return all students. Optional query parameters narrow the results:
    - /students?major=Computer%20Science
    - /students?grade=senior
    """
    results = list(roster.values())

    if major is not None:
        results = [s for s in results if s.major.lower() == major.lower()]
    if grade is not None:
        results = [s for s in results if s.grade == grade]

    return results


@app.get("/students/search", response_model=list[StudentOut], tags=["Students"])
def search_students(
    keyword: str = Query(..., min_length=1, description="Text to search for in name, major, or email"),
):
    """
    Search students by a keyword that partially matches their name,
    major, or email (case-insensitive).
    Example: /students/search?keyword=comp
    """
    keyword_lower = keyword.lower()
    results = [
        s for s in roster.values()
        if keyword_lower in s.full_name.lower()
        or keyword_lower in s.major.lower()
        or keyword_lower in s.email.lower()
    ]
    return results


@app.get("/students/count/total", tags=["Students"])
def count_students():
    """Return how many students are currently registered."""
    return {"total_students": len(roster)}


@app.get("/students/{student_id}", response_model=StudentOut, tags=["Students"])
def get_student(student_id: int):
    """Fetch one student by their ID (path parameter)."""
    student = roster.get(student_id)
    if student is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No student with id {student_id}")
    return student


@app.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED, tags=["Students"])
def add_student(student: StudentIn):
    """Register a new student. Request body is validated against StudentIn."""
    new_id = _next_id()
    record = StudentOut(student_id=new_id, **student.model_dump())
    roster[new_id] = record
    return record


@app.put("/students/{student_id}", response_model=StudentOut, tags=["Students"])
def edit_student(student_id: int, changes: StudentPatch):
    """Update one or more fields for an existing student."""
    student = roster.get(student_id)
    if student is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No student with id {student_id}")

    updated_fields = changes.model_dump(exclude_unset=True)
    updated = student.model_copy(update=updated_fields)
    roster[student_id] = updated
    return updated


@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Students"])
def remove_student(student_id: int):
    """Remove a student from the roster."""
    if student_id not in roster:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No student with id {student_id}")
    del roster[student_id]
    return None
