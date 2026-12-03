from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# bcrypt only uses the first 72 bytes of a password, so longer input is rejected
# instead of being silently truncated.
PASSWORD_MIN = 8
PASSWORD_MAX = 72

USERNAME_PATTERN = r"^[A-Za-z0-9_.-]+$"
STUDENT_ID_PATTERN = r"^[A-Za-z0-9-]+$"
CNIC_PATTERN = r"^\d{5}-\d{7}-\d$"
PHONE_PATTERN = r"^\+?[0-9][0-9 -]{6,19}$"
TEXT_PATTERN = r"^[^<>\x00-\x1f]+$"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


# User Schemas
class UserRegisterRequest(StrictModel):
    username: str = Field(..., min_length=3, max_length=50, pattern=USERNAME_PATTERN)
    email: EmailStr = Field(..., max_length=100)
    password: str = Field(..., min_length=PASSWORD_MIN, max_length=PASSWORD_MAX)


class UserLoginRequest(StrictModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=PASSWORD_MAX)


class PasswordChangeRequest(StrictModel):
    old_password: str = Field(..., min_length=1, max_length=PASSWORD_MAX)
    new_password: str = Field(..., min_length=PASSWORD_MIN, max_length=PASSWORD_MAX)


class RoleUpdateRequest(StrictModel):
    role: Literal["user", "admin"]


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str
    created_at: datetime


# Student Record Schemas
class StudentRecordCreate(StrictModel):
    student_id: str = Field(..., min_length=3, max_length=30, pattern=STUDENT_ID_PATTERN)
    full_name: str = Field(..., min_length=2, max_length=100, pattern=TEXT_PATTERN)
    cnic: str = Field(
        ...,
        pattern=CNIC_PATTERN,
        description="Sensitive National ID (12345-1234567-1), encrypted at rest"
    )
    phone: str = Field(
        ...,
        pattern=PHONE_PATTERN,
        description="Sensitive phone number, encrypted at rest"
    )
    department: str = Field(..., min_length=2, max_length=100, pattern=TEXT_PATTERN)


class StudentRecordUpdate(StudentRecordCreate):
    """PUT replaces the whole record, so every field is required."""


class StudentRecordOut(BaseModel):
    id: int
    student_id: str
    full_name: str
    cnic: str
    phone: str
    department: str
    submitted_by: str
    created_at: datetime
