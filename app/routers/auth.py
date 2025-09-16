
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from datetime import datetime, timedelta
from app.schemas import UserCreate, LoginIn, TokenPair, UserOut, UserUpdate
from app.db import SessionLocal
from app.models import User, Session as SessionModel, Role, UserRole
from app.utils import hash_password, verify_password, make_token, decode_token
from app.deps import get_db, get_current_user
from app.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    if payload.password != payload.password_repeat:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    q = await db.execute(select(User).where(User.email == payload.email))
    if q.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already in use")
    user = User(
        first_name=payload.first_name,
        last_name=payload.last_name,
        middle_name=payload.middle_name,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    await db.flush()
    # by default every user gets "user" role if exists
    role = (await db.execute(select(Role).where(Role.name == "user"))).scalar_one_or_none()
    if role:
        db.add(UserRole(user_id=user.id, role_id=role.id))
    await db.commit()
    await db.refresh(user)
    return user

@router.post("/login", response_model=TokenPair)
async def login(payload: LoginIn, request: Request, db: AsyncSession = Depends(get_db)):
    q = await db.execute(select(User).where(User.email == payload.email))
    user = q.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Inactive user")

    access, jti = make_token(str(user.id), settings.access_token_expire_minutes)
    refresh, rjti = make_token(str(user.id), settings.refresh_token_expire_days * 24 * 60)

    sess = SessionModel(
        user_id=user.id,
        jti=jti,
        refresh_jti=rjti,
        user_agent=request.headers.get("User-Agent"),
        ip=request.client.host if request.client else None,
        expires_at=datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days),
    )
    db.add(sess)
    await db.commit()
    return TokenPair(access_token=access, refresh_token=refresh)

@router.post("/refresh", response_model=TokenPair)
async def refresh_token(token_pair: TokenPair, db: AsyncSession = Depends(get_db)):
    try:
        data = decode_token(token_pair.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user_id = int(data["sub"])
    rjti = data["jti"]
    q = await db.execute(select(SessionModel).where(SessionModel.refresh_jti == rjti, SessionModel.user_id == user_id))
    sess = q.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=401, detail="Unknown session")
    access, jti = make_token(str(user_id), settings.access_token_expire_minutes)
    sess.jti = jti
    await db.commit()
    return TokenPair(access_token=access, refresh_token=token_pair.refresh_token)

@router.post("/logout")
async def logout(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # delete all sessions for user (single-session policy) or could delete by current jti
    await db.execute(delete(SessionModel).where(SessionModel.user_id == user.id))
    await db.commit()
    return {"detail": "logged out"}

@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user

@router.patch("/me", response_model=UserOut)
async def update_me(payload: UserUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
    return user

@router.delete("/me")
async def delete_me(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user.is_active = False
    await db.commit()
    return {"detail": "account deactivated"}
