import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)  # 'user' or 'admin'
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class StudentRecord(Base):
    __tablename__ = "student_records"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), nullable=False, index=True)
    full_name = Column(String(100), nullable=False)
    # Encrypted field at rest using AES-256-GCM (National ID / Phone / Sensitive Feedback)
    encrypted_cnic = Column(Text, nullable=False)
    # Encrypted feedback / disciplinary record
    encrypted_phone = Column(Text, nullable=False)
    department = Column(String(100), nullable=False)
    submitted_by = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
