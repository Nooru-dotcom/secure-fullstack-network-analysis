import logging
import socket
import threading
from datetime import timedelta
from typing import Any, Optional

from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import settings
from app.database import engine, get_db, Base, SessionLocal
from app.models import User, StudentRecord

from app.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    PasswordChangeRequest,
    RoleUpdateRequest,
    UserOut,
    StudentRecordCreate,
    StudentRecordUpdate,
    StudentRecordOut,
)

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    encrypt_sensitive_field,
    decrypt_sensitive_field
)

from app.dependencies import (
    get_current_user,
    require_admin,
    get_real_lab_ip
)

logger = logging.getLogger("app")

IS_DEV = settings.ENV != "production"

# Interactive docs expose the whole API surface, so they are off in production.
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/api/docs" if IS_DEV else None,
    redoc_url=None,
    openapi_url="/api/openapi.json" if IS_DEV else None
)


# --------------------------------------------------
# Consistent JSON envelope: {"status", "message", "data"}
# --------------------------------------------------

def envelope(
    data: Any = None,
    message: str = "",
    status_code: int = status.HTTP_200_OK,
    ok: bool = True
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "success" if ok else "error",
            "message": message,
            "data": jsonable_encoder(data)
        }
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    response = envelope(
        message=str(exc.detail),
        status_code=exc.status_code,
        ok=False
    )
    if exc.headers:
        response.headers.update(exc.headers)
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # The submitted value is deliberately not echoed back (it may be a password).
    errors = [
        {
            "field": ".".join(str(p) for p in err["loc"] if p != "body"),
            "message": err["msg"]
        }
        for err in exc.errors()
    ]
    summary = "; ".join(
        f"{e['field']}: {e['message']}" if e["field"] else e["message"]
        for e in errors
    )
    return envelope(
        data={"errors": errors},
        message=f"Validation failed: {summary}",
        status_code=status.HTTP_400_BAD_REQUEST,
        ok=False
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Details go to the server log only, never to the client.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return envelope(
        message="Internal server error",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        ok=False
    )


# --------------------------------------------------
# Database initialisation (tolerates the database being down at start-up)
# --------------------------------------------------

_db_ready = False
_db_init_lock = threading.Lock()


def bootstrap_admin(db: Session) -> None:
    """Create the first admin from ADMIN_* environment variables, if configured."""
    if not (settings.ADMIN_USERNAME and settings.ADMIN_PASSWORD):
        return

    user = db.query(User).filter(User.username == settings.ADMIN_USERNAME).first()

    if user is None:
        db.add(User(
            username=settings.ADMIN_USERNAME,
            email=settings.ADMIN_EMAIL or f"{settings.ADMIN_USERNAME}@lab.local",
            hashed_password=hash_password(settings.ADMIN_PASSWORD),
            role="admin"
        ))
        db.commit()
        logger.info("Bootstrap admin '%s' created.", settings.ADMIN_USERNAME)
    elif user.role != "admin":
        user.role = "admin"
        db.commit()


def init_db() -> bool:
    """Create tables and the bootstrap admin once the database is reachable."""
    global _db_ready
    if _db_ready:
        return True

    with _db_init_lock:
        if _db_ready:
            return True
        try:
            Base.metadata.create_all(bind=engine)
            db = SessionLocal()
            try:
                bootstrap_admin(db)
            finally:
                db.close()
            _db_ready = True
        except Exception as exc:
            # Keep serving: /api/v1/health must be able to report the outage.
            logger.error("Database initialisation failed: %s", exc.__class__.__name__)
    return _db_ready


@app.on_event("startup")
def on_startup():
    init_db()


def record_to_out(record: StudentRecord) -> StudentRecordOut:
    return StudentRecordOut(
        id=record.id,
        student_id=record.student_id,
        full_name=record.full_name,
        cnic=decrypt_sensitive_field(record.encrypted_cnic),
        phone=decrypt_sensitive_field(record.encrypted_phone),
        department=record.department,
        submitted_by=record.submitted_by,
        created_at=record.created_at
    )


def get_record_or_404(db: Session, record_id: int) -> StudentRecord:
    record = db.query(StudentRecord).filter(StudentRecord.id == record_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )
    return record


def require_owner_or_admin(record: StudentRecord, user: User) -> None:
    if user.role != "admin" and record.submitted_by != user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: you can only access your own records."
        )


def mask_hash(hashed: str) -> str:
    """Show the bcrypt scheme and cost only. Full hashes never leave the server."""
    return f"{hashed[:7]}{'*' * 8} ({len(hashed)} chars, redacted)"


# Verifying against a dummy hash keeps the login time the same whether or not
# the username exists (no user enumeration through timing).
_DUMMY_HASH = hash_password("dummy-password-for-timing-only")


# Root endpoint
@app.get("/")
def root():
    return envelope(
        message="Secure Backend API running. Versioned endpoints are under /api/v1/"
    )


# --------------------------------------------------
# 1. Health Check
# --------------------------------------------------

@app.get("/api/v1/health")
def health_check(db: Session = Depends(get_db)):

    db_connected = False

    try:
        db.execute(text("SELECT 1"))
        db_connected = True
    except Exception:
        db_connected = False

    if db_connected:
        init_db()

    return envelope(
        data={
            "hostname": socket.gethostname(),
            "ip_address": get_real_lab_ip(),
            "database_connected": db_connected,
            "version": "v1"
        },
        message="healthy" if db_connected else "degraded: database unreachable"
    )


# --------------------------------------------------
# 2. Authentication
# --------------------------------------------------

@app.post("/api/v1/auth/register")
def register(
    req: UserRegisterRequest,
    db: Session = Depends(get_db)
):

    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Public registration ALWAYS creates a normal user
    new_user = User(
        username=req.username,
        email=req.email,
        hashed_password=hash_password(req.password),
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return envelope(
        data={"username": new_user.username, "role": new_user.role},
        message="User registered successfully",
        status_code=status.HTTP_201_CREATED
    )


@app.post("/api/v1/auth/login")
def login(
    req: UserLoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.username == req.username
    ).first()

    password_ok = verify_password(
        req.password,
        user.hashed_password if user else _DUMMY_HASH
    )

    if not user or not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    token = create_access_token(
        data={
            "sub": user.username,
            "role": user.role,
            "id": user.id
        },
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    response = envelope(
        data={
            "username": user.username,
            "role": user.role,
            "email": user.email
        },
        message="Login successful"
    )

    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=token,
        httponly=settings.COOKIE_HTTPONLY,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/"
    )

    return response


@app.post("/api/v1/auth/logout")
def logout():

    response = envelope(message="Logged out successfully")

    response.delete_cookie(
        key=settings.COOKIE_NAME,
        path="/",
        secure=settings.COOKIE_SECURE,
        httponly=settings.COOKIE_HTTPONLY,
        samesite=settings.COOKIE_SAMESITE
    )

    return response


@app.get("/api/v1/auth/me")
def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):

    return envelope(data=UserOut.model_validate(current_user))


@app.put("/api/v1/auth/password")
def change_password(
    req: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if not verify_password(
        req.old_password,
        current_user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password incorrect"
        )

    if req.new_password == req.old_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must differ from the current password"
        )

    current_user.hashed_password = hash_password(
        req.new_password
    )

    db.commit()

    return envelope(message="Password changed successfully")


# --------------------------------------------------
# 3. Student Records
#    A user sees and edits only the records they submitted; an admin sees all.
# --------------------------------------------------

@app.post("/api/v1/records")
def create_student_record(
    req: StudentRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # Encrypt sensitive fields before database storage
    record = StudentRecord(
        student_id=req.student_id,
        full_name=req.full_name,
        encrypted_cnic=encrypt_sensitive_field(req.cnic),
        encrypted_phone=encrypt_sensitive_field(req.phone),
        department=req.department,
        submitted_by=current_user.username
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return envelope(
        data=record_to_out(record),
        message="Record created",
        status_code=status.HTTP_201_CREATED
    )


@app.get("/api/v1/records")
def list_student_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    query = db.query(StudentRecord)

    if current_user.role != "admin":
        query = query.filter(StudentRecord.submitted_by == current_user.username)

    records = query.order_by(StudentRecord.id).all()

    return envelope(data=[record_to_out(r) for r in records])


@app.get("/api/v1/records/{record_id}")
def get_student_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    record = get_record_or_404(db, record_id)
    require_owner_or_admin(record, current_user)

    return envelope(data=record_to_out(record))


@app.put("/api/v1/records/{record_id}")
def update_student_record(
    record_id: int,
    req: StudentRecordUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    record = get_record_or_404(db, record_id)
    require_owner_or_admin(record, current_user)

    record.student_id = req.student_id
    record.full_name = req.full_name
    record.encrypted_cnic = encrypt_sensitive_field(req.cnic)
    record.encrypted_phone = encrypt_sensitive_field(req.phone)
    record.department = req.department

    db.commit()
    db.refresh(record)

    return envelope(data=record_to_out(record), message="Record updated")


# --------------------------------------------------
# 4. Admin-Only Routes
# --------------------------------------------------

@app.get("/api/v1/admin/users")
def list_users_admin(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    users = db.query(User).order_by(User.id).all()

    return envelope(data=[UserOut.model_validate(u) for u in users])


@app.patch("/api/v1/admin/users/{user_id}/role")
def update_user_role_admin(
    user_id: int,
    req: RoleUpdateRequest,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if user.id == admin_user.id and req.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An admin cannot remove their own admin role"
        )

    user.role = req.role
    db.commit()
    db.refresh(user)

    return envelope(
        data=UserOut.model_validate(user),
        message=f"Role of '{user.username}' set to '{user.role}'"
    )


@app.get("/api/v1/admin/records/raw")
def get_raw_encrypted_database_records(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    records = db.query(StudentRecord).order_by(StudentRecord.id).all()
    users = db.query(User).order_by(User.id).all()

    return envelope(data={
        "accessed_by_admin": admin_user.username,

        "database_storage_audit": [
            {
                "id": record.id,
                "student_id": record.student_id,
                "full_name": record.full_name,
                "encrypted_cnic_in_db": record.encrypted_cnic,
                "encrypted_phone_in_db": record.encrypted_phone,
                "department": record.department,
                "submitted_by": record.submitted_by
            }
            for record in records
        ],

        "users_credential_storage_audit": [
            {
                "username": user.username,
                "bcrypt_hash_in_db": mask_hash(user.hashed_password),
                "role": user.role
            }
            for user in users
        ]
    })


@app.delete("/api/v1/admin/records/{record_id}")
def delete_record_admin(
    record_id: int,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    record = get_record_or_404(db, record_id)

    db.delete(record)
    db.commit()

    return envelope(
        data={"id": record_id},
        message=f"Record {record_id} permanently deleted by admin"
    )
