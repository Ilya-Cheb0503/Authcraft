
from __future__ import annotations
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

class UserCreate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    middle_name: Optional[str] = None
    email: EmailStr
    password: str
    password_repeat: str

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    middle_name: Optional[str] = None

class UserOut(BaseModel):
    id: int
    first_name: Optional[str]
    last_name: Optional[str]
    middle_name: Optional[str]
    email: EmailStr
    is_active: bool
    class Config:
        from_attributes = True

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class RoleIn(BaseModel):
    name: str
    description: Optional[str] = None

class RoleOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    class Config:
        from_attributes = True

class BusinessElementIn(BaseModel):
    code: str
    description: Optional[str] = None

class BusinessElementOut(BaseModel):
    id: int
    code: str
    description: Optional[str] = None
    class Config:
        from_attributes = True

class AccessRuleIn(BaseModel):
    role_id: int
    element_id: int
    read_permission: bool = False
    read_all_permission: bool = False
    create_permission: bool = False
    update_permission: bool = False
    update_all_permission: bool = False
    delete_permission: bool = False
    delete_all_permission: bool = False

class AccessRuleOut(AccessRuleIn):
    id: int
    class Config:
        from_attributes = True
