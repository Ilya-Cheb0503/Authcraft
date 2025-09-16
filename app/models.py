
from __future__ import annotations
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint, func
from typing import List, Optional
from app.db import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    middle_name: Mapped[Optional[str]] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped = mapped_column(DateTime, server_default=func.now(), nullable=False)

    roles: Mapped[List["Role"]] = relationship(secondary="user_roles", back_populates="users")

class Role(Base):
    __tablename__ = "roles"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255))

    users: Mapped[List[User]] = relationship(secondary="user_roles", back_populates="roles")
    rules: Mapped[List["AccessRoleRule"]] = relationship(back_populates="role", cascade="all, delete")

class UserRole(Base):
    __tablename__ = "user_roles"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)

class BusinessElement(Base):
    __tablename__ = "business_elements"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255))

class AccessRoleRule(Base):
    __tablename__ = "access_roles_rules"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id", ondelete="CASCADE"), nullable=False)
    element_id: Mapped[int] = mapped_column(ForeignKey("business_elements.id", ondelete="CASCADE"), nullable=False)

    read_permission: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    read_all_permission: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    create_permission: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    update_permission: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    update_all_permission: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    delete_permission: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    delete_all_permission: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    __table_args__ = (UniqueConstraint("role_id", "element_id", name="uq_role_element"),)

    role: Mapped["Role"] = relationship(back_populates="rules")
    element: Mapped["BusinessElement"] = relationship()

class Session(Base):
    __tablename__ = "sessions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    jti: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    refresh_jti: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    user_agent: Mapped[Optional[str]] = mapped_column(String(255))
    ip: Mapped[Optional[str]] = mapped_column(String(64))
    expires_at: Mapped = mapped_column(DateTime, nullable=False)
    created_at: Mapped = mapped_column(DateTime, server_default=func.now(), nullable=False)
