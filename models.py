"""
Pydantic models and enums for the Student Management API.
Kept separate from main.py so routing logic and data schemas
don't live in the same file (better code organization).
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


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
