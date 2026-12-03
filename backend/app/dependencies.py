import socket
from fastapi import Request, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import User
from app.security import decode_access_token

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """
    Extracts JWT from HttpOnly cookie and verifies the user.
    Returns 401 Unauthorized if missing, expired, or invalid.
    """
    token = request.cookies.get(settings.COOKIE_NAME)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided. Missing session cookie."
        )
    
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session token is invalid or expired. Please log in again."
        )
    
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token claims."
        )
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User associated with token no longer exists."
        )
    return user

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Enforces RBAC: Only users with role='admin' are allowed.
    Returns 403 Forbidden if user is authenticated but not an administrator.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Administrator privileges required."
        )
    return current_user

def get_real_lab_ip() -> str:
    """
    Returns the IP this backend is reachable on (never 127.0.1.1):
    1. LAB_IP from the environment, if set;
    2. the IPv4 address of LAB_INTERFACE (VM2: the host-only adapter);
    3. the address of the default-route interface (Docker: the container's
       lab-net address). A UDP connect() sends no packet, it only asks the
       kernel which source address it would use;
    4. LAB_IP_FALLBACK.
    """
    if settings.LAB_IP:
        return settings.LAB_IP

    try:
        import psutil
        for addr in psutil.net_if_addrs().get(settings.LAB_INTERFACE, []):
            if addr.family == socket.AF_INET:
                return addr.address
    except Exception:
        pass

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("192.0.2.1", 9))
            ip = s.getsockname()[0]
        finally:
            s.close()
        if ip and not ip.startswith("127."):
            return ip
    except Exception:
        pass

    return settings.LAB_IP_FALLBACK
