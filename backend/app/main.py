import socket
from datetime import timedelta
from typing import List
from fastapi import FastAPI, Depends, HTTPException, status, Response, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.config import settings
from app.database import engine, get_db, Base
from app.models import User, StudentRecord
from app.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    PasswordChangeRequest,
    UserOut,
    StudentRecordCreate,
    StudentRecordOut,
    HealthCheckOut
)
from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    encrypt_sensitive_field,
    decrypt_sensitive_field
)
from app.dependencies import get_current_user, require_admin, get_real_lab_ip

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Root check
@app.get("/")
def root():
    return {"message": "Secure Backend API Running. Access versioned endpoints at /api/v1/..."}

# -------------------------------------------------------------
# 1. Health Check Endpoint (/api/v1/health)
# -------------------------------------------------------------
@app.get("/api/v1/health", response_model=HealthCheckOut)
def health_check(db: Session = Depends(get_db)):
    """
    Returns backend hostname, real lab IP address, and database connectivity.
    Essential for verifying multi-tier routing through Nginx.
    """
    hostname = socket.gethostname()
    ip_addr = get_real_lab_ip()
    db_connected = False
    
    try:
        # Parameterized connectivity check
        db.execute(text("SELECT 1"))
        db_connected = True
    except Exception:
        db_connected = False

    return HealthCheckOut(
        hostname=hostname,
        ip_address=ip_addr,
        database_connected=db_connected,
        status="healthy" if db_connected else "degraded"
    )

# -------------------------------------------------------------
# 2. Authentication Endpoints (/api/v1/auth)
# -------------------------------------------------------------
@app.post("/api/v1/auth/register", status_code=status.HTTP_201_CREATED)
def register(req: UserRegisterRequest, db: Session = Depends(get_db)):
    # Validate unique username and email
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    
    # Store with bcrypt hashed password
    hashed_pwd = hash_password(req.password)
    new_user = User(
        username=req.username,
        email=req.email,
        hashed_password=hashed_pwd,
        role=req.role if req.role in ["user", "admin"] else "user"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"status": "success", "message": "User registered successfully", "username": new_user.username}

@app.post("/api/v1/auth/login")
def login(req: UserLoginRequest, response: Response, db: Session = Depends(get_db)):
    """
    POST /api/v1/auth/login
    Subject to Nginx rate limiting (5 requests/min with burst=3).
    Returns JWT strictly via HttpOnly, Secure, SameSite Cookie.
    """
    user = db.query(User).filter(User.username == req.username).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = create_access_token(
        data={"sub": user.username, "role": user.role, "id": user.id},
        expires_delta=token_expires
    )
    
    # Deliver JWT in Secure, HttpOnly, SameSite Cookie
    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=token,
        httponly=settings.COOKIE_HTTPONLY,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/"
    )
    
    return {
        "status": "success",
        "message": "Login successful",
        "user": {
            "username": user.username,
            "role": user.role,
            "email": user.email
        }
    }

@app.post("/api/v1/auth/logout")
def logout(response: Response):
    """Clear session cookie."""
    response.delete_cookie(
        key=settings.COOKIE_NAME,
        path="/"
    )
    return {"status": "success", "message": "Logged out successfully"}

@app.get("/api/v1/auth/me", response_model=UserOut)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Since JavaScript cannot read HttpOnly cookie, frontend gets identity and role here.
    """
    return current_user

@app.post("/api/v1/auth/change-password")
def change_password(
    req: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not verify_password(req.old_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password incorrect")
    
    current_user.hashed_password = hash_password(req.new_password)
    db.commit()
    return {"status": "success", "message": "Password changed successfully"}

# -------------------------------------------------------------
# 3. Student Registration / Secure Records (/api/v1/records)
# -------------------------------------------------------------
@app.post("/api/v1/records", response_model=StudentRecordOut, status_code=status.HTTP_201_CREATED)
def create_student_record(
    req: StudentRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Creates record with AES-256-GCM encryption at rest on CNIC and Phone.
    """
    enc_cnic = encrypt_sensitive_field(req.cnic)
    enc_phone = encrypt_sensitive_field(req.phone)
    
    record = StudentRecord(
        student_id=req.student_id,
        full_name=req.full_name,
        encrypted_cnic=enc_cnic,
        encrypted_phone=enc_phone,
        department=req.department,
        submitted_by=current_user.username
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    
    return StudentRecordOut(
        id=record.id,
        student_id=record.student_id,
        full_name=record.full_name,
        cnic=req.cnic, # return plaintext in response
        phone=req.phone,
        department=record.department,
        submitted_by=record.submitted_by,
        created_at=record.created_at
    )

@app.get("/api/v1/records", response_model=List[StudentRecordOut])
def list_student_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Fetches records, decrypting AES-256-GCM authenticated cipher before transmission.
    """
    records = db.query(StudentRecord).all()
    out = []
    for r in records:
        dec_cnic = decrypt_sensitive_field(r.encrypted_cnic)
        dec_phone = decrypt_sensitive_field(r.encrypted_phone)
        out.append(
            StudentRecordOut(
                id=r.id,
                student_id=r.student_id,
                full_name=r.full_name,
                cnic=dec_cnic,
                phone=dec_phone,
                department=r.department,
                submitted_by=r.submitted_by,
                created_at=r.created_at
            )
        )
    return out

# -------------------------------------------------------------
# 4. Role Authorization: Admin-Only Route (/api/v1/admin/records/raw)
# -------------------------------------------------------------
@app.get("/api/v1/admin/records/raw")
def get_raw_encrypted_database_records(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin-only route:
    Returns the exact encrypted strings as stored in the database rows.
    Shows the AES-256-GCM ciphertext + tag and password hashes.
    Useful for laboratory audit and proof of encryption at rest!
    Returns 403 Forbidden for normal users.
    """
    records = db.query(StudentRecord).all()
    users = db.query(User).all()
    
    return {
        "status": "success",
        "accessed_by_admin": admin_user.username,
        "database_storage_audit": [
            {
                "id": r.id,
                "student_id": r.student_id,
                "full_name": r.full_name,
                "encrypted_cnic_in_db": r.encrypted_cnic,
                "encrypted_phone_in_db": r.encrypted_phone,
                "department": r.department,
                "submitted_by": r.submitted_by
            }
            for r in records
        ],
        "users_credential_storage_audit": [
            {
                "username": u.username,
                "bcrypt_hash_in_db": u.hashed_password,
                "role": u.role
            }
            for u in users
        ]
    }

@app.delete("/api/v1/admin/records/{record_id}")
def delete_record_admin(
    record_id: int,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin-only deletion endpoint."""
    record = db.query(StudentRecord).filter(StudentRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    db.delete(record)
    db.commit()
    return {"status": "success", "message": f"Record {record_id} permanently deleted by admin"}
