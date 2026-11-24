from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# Standard API Envelope
class ResponseEnvelope(BaseModel):
    status: str = "success"
    message: str = ""
    data: Optional[dict] = None

# User Schemas
class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: Optional[str] = "user"  # 'user' or 'admin'

class UserLoginRequest(BaseModel):
    username: str
    password: str

class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6)

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# Student Record Schemas
class StudentRecordCreate(BaseModel):
    student_id: str = Field(..., min_length=3, max_length=30)
    full_name: str = Field(..., min_length=2, max_length=100)
    cnic: str = Field(..., description="Sensitive National ID, encrypted at rest")
    phone: str = Field(..., description="Sensitive Phone Number, encrypted at rest")
    department: str = Field(..., min_length=2, max_length=100)

class StudentRecordOut(BaseModel):
    id: int
    student_id: str
    full_name: str
    cnic: str  # Decrypted for API consumers
    phone: str # Decrypted for API consumers
    department: str
    submitted_by: str
    created_at: datetime

    class Config:
        from_attributes = True

# Health Check Schema
class HealthCheckOut(BaseModel):
    hostname: str
    ip_address: str
    database_connected: bool
    status: str
    version: str = "v1"
