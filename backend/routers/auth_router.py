"""
Authentication Router for IndustrialVerse AI
Provides JWT-based registration, login, demo-login, and profile retrieval.
"""
import logging
from typing import Optional, Dict, Any
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from db.database import get_db, User, Machine
from services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication & Access Control"])


# ─── Request & Response Models ───────────────────────────────────────────────
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    password: str = Field(..., min_length=4, max_length=128, description="Password")
    email: Optional[str] = Field(None, description="Optional user email")
    full_name: Optional[str] = Field(None, description="User full display name")


class LoginRequest(BaseModel):
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    created_at: Optional[str] = None


class AuthResponse(BaseModel):
    message: str
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


def _serialize_user(user: User) -> Dict[str, Any]:
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name or user.username,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }


# ─── Endpoints ───────────────────────────────────────────────────────────────
@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new plant engineer account with isolated machine tenancy.
    Returns JWT authentication token and user profile immediately.
    """
    clean_username = req.username.strip()
    if len(clean_username) < 3:
        raise HTTPException(400, "Username must be at least 3 characters long.")

    # Check if username already exists
    existing = db.query(User).filter(User.username.ilike(clean_username)).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Username '{clean_username}' is already taken. Please choose another username or sign in."
        )

    # Check email uniqueness if provided
    clean_email = req.email.strip() if req.email else None
    if clean_email:
        existing_email = db.query(User).filter(User.email.ilike(clean_email)).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Email '{clean_email}' is already registered."
            )

    # Hash password with bcrypt
    hashed = hash_password(req.password)

    new_user = User(
        username=clean_username,
        email=clean_email,
        full_name=req.full_name.strip() if req.full_name else clean_username,
        hashed_password=hashed,
        is_active=1
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    logger.info(f"Registered new operator: {new_user.username} (ID: {new_user.id})")

    # Generate JWT token
    token = create_access_token({
        "sub": str(new_user.id),
        "username": new_user.username,
        "email": new_user.email
    })

    return {
        "message": "Account created successfully.",
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(new_user)
    }


@router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate plant operator via username and password.
    Returns signed cryptographic JWT access token.
    """
    clean_username = req.username.strip()
    user = db.query(User).filter(User.username.ilike(clean_username)).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been deactivated. Contact the plant administrator.",
        )

    token = create_access_token({
        "sub": str(user.id),
        "username": user.username,
        "email": user.email
    })

    logger.info(f"Operator logged in: {user.username} (ID: {user.id})")

    return {
        "message": "Login successful.",
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(user)
    }


@router.post("/demo-login", response_model=AuthResponse)
async def demo_login(db: Session = Depends(get_db)):
    """
    Instant 1-click authentication for 'demouser'.
    Pre-configured with 4 standard industrial assets (Conveyor, Turbine, Pump, Motor).
    """
    user = db.query(User).filter(User.username == "demouser").first()
    if not user:
        # Create demouser if not present
        hashed = hash_password("demouser123")
        user = User(
            username="demouser",
            email="demouser@industrialverse.ai",
            full_name="Demo Operator",
            hashed_password=hashed,
            is_active=1
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    token = create_access_token({
        "sub": str(user.id),
        "username": user.username,
        "email": user.email
    })

    logger.info("Demo operator signed in via 1-click access.")

    return {
        "message": "Signed in as demo operator.",
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(user)
    }


@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: User = Depends(get_current_user)):
    """Get the currently authenticated user's profile."""
    return _serialize_user(current_user)
