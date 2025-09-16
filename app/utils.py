
from __future__ import annotations
from passlib.context import CryptContext
from typing import Optional
import jwt, uuid, datetime as dt
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)

def make_token(sub: str, minutes: int) -> tuple[str, str]:
    jti = uuid.uuid4().hex
    payload = {
        "sub": sub,
        "jti": jti,
        "exp": dt.datetime.utcnow() + dt.timedelta(minutes=minutes),
        "iat": dt.datetime.utcnow(),
    }
    token = jwt.encode(payload, settings.secret_key, algorithm="HS256")
    return token, jti

def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.secret_key, algorithms=["HS256"])
