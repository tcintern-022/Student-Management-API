"""
Student Management API
Built with FastAPI — demonstrates routing, path/query parameters,
Pydantic validation, and standard REST status codes.
"""

from enum import Enum
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="Student Management API",
    description="A CRUD API for managing student records.",
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Enums & Models
# ---------------------------------------------------------------------------

class Grade(str, Enum):
    freshman = "freshman"
    sophomore = "sophomore"
    junior = "junior"
    senior = "senior"


class StudentIn(BaseModel):
    """Fields required to register a new student."""
    full_name: str = Field(..., min_length=2, max_length=60)
    age: int = Field(..., ge=15, le=100)
    email: EmailStr
    major: str = Field(..., min_length=2, max_length=60)
    grade: Grade


class StudentPatch(BaseModel):
    """Fields a client may update. Everything optional -> partial updates."""
    full_name: Optional[str] = Field(None, min_length=2, max_length=60)
    age: Optional[int] = Field(None, ge=15, le=100)
    email: Optional[EmailStr] = None
    major: Optional[str] = Field(None, min_length=2, max_length=60)
    grade: Optional[Grade] = None


class StudentOut(StudentIn):
    """Full record returned to the client."""
    student_id: int

    class Config:
        use_enum_values = True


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


@app.get("/students/count/total", tags=["Students"])
def count_students():
    """Small extra endpoint: return how many students are currently registered."""
    return {"total_students": len(roster)}
