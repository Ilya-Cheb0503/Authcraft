
from fastapi import Depends, Request, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import SessionLocal
from app.models import User, Session as SessionModel
from app.utils import decode_token
from sqlalchemy import select
from datetime import datetime

async def get_db():
    async with SessionLocal() as session:
        yield session

async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")
    token = auth.split(" ", 1)[1]
    try:
        data = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    jti = data.get("jti")
    user_id = int(data.get("sub"))
    # check active session
    q = await db.execute(select(SessionModel).where(SessionModel.jti == jti, SessionModel.user_id == user_id))
    sess = q.scalar_one_or_none()
    if not sess or sess.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Session expired")
    user = await db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Inactive user")
    request.state.user = user
    request.state.jti = jti
    return user
