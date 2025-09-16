
from __future__ import annotations
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Literal
from app.deps import get_db, get_current_user
from app.models import User, BusinessElement, Role, AccessRoleRule, UserRole

Action = Literal["read", "read_all", "create", "update", "update_all", "delete", "delete_all"]

async def check_access(
    element_code: str,
    action: Action,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> User:
    # fetch roles
    role_ids = [r.id for r in user.roles]
    if not role_ids:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No role assigned")

    q_el = await db.execute(select(BusinessElement).where(BusinessElement.code == element_code))
    el = q_el.scalar_one_or_none()
    if not el:
        raise HTTPException(status_code=403, detail="Unknown element")

    q = await db.execute(select(AccessRoleRule).where(AccessRoleRule.role_id.in_(role_ids), AccessRoleRule.element_id == el.id))
    rules = q.scalars().all()

    allowed = False
    for r in rules:
        if action == "read" and r.read_permission:
            allowed = True
        elif action == "read_all" and r.read_all_permission:
            allowed = True
        elif action == "create" and r.create_permission:
            allowed = True
        elif action == "update" and r.update_permission:
            allowed = True
        elif action == "update_all" and r.update_all_permission:
            allowed = True
        elif action == "delete" and r.delete_permission:
            allowed = True
        elif action == "delete_all" and r.delete_all_permission:
            allowed = True
        if allowed:
            break
    if not allowed:
        raise HTTPException(status_code=403, detail="Forbidden")
    return user
