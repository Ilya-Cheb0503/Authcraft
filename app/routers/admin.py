
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.deps import get_db, get_current_user
from app.models import User, Role, BusinessElement, AccessRoleRule, UserRole
from app.schemas import RoleIn, RoleOut, BusinessElementIn, BusinessElementOut, AccessRuleIn, AccessRuleOut
from app.rbac import check_access

router = APIRouter(prefix="/admin", tags=["admin"])

async def ensure_admin(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> User:
    # simple admin check: has role named 'admin'
    if not any(r.name == "admin" for r in user.roles):
        raise HTTPException(status_code=403, detail="Admins only")
    return user

@router.post("/roles", response_model=RoleOut, dependencies=[Depends(ensure_admin)])
async def create_role(payload: RoleIn, db: AsyncSession = Depends(get_db)):
    role = Role(name=payload.name, description=payload.description)
    db.add(role)
    await db.commit()
    await db.refresh(role)
    return role

@router.get("/roles", response_model=list[RoleOut], dependencies=[Depends(ensure_admin)])
async def list_roles(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Role))
    return list(res.scalars())

@router.post("/elements", response_model=BusinessElementOut, dependencies=[Depends(ensure_admin)])
async def create_element(payload: BusinessElementIn, db: AsyncSession = Depends(get_db)):
    el = BusinessElement(code=payload.code, description=payload.description)
    db.add(el)
    await db.commit()
    await db.refresh(el)
    return el

@router.get("/elements", response_model=list[BusinessElementOut], dependencies=[Depends(ensure_admin)])
async def list_elements(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(BusinessElement))
    return list(res.scalars())

@router.post("/rules", response_model=AccessRuleOut, dependencies=[Depends(ensure_admin)])
async def create_rule(payload: AccessRuleIn, db: AsyncSession = Depends(get_db)):
    rule = AccessRoleRule(**payload.model_dump())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule

@router.get("/rules", response_model=list[AccessRuleOut], dependencies=[Depends(ensure_admin)])
async def list_rules(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(AccessRoleRule))
    return list(res.scalars())

@router.post("/assign-role/{user_id}/{role_id}", dependencies=[Depends(ensure_admin)])
async def assign_role(user_id: int, role_id: int, db: AsyncSession = Depends(get_db)):
    db.add(UserRole(user_id=user_id, role_id=role_id))
    await db.commit()
    return {"detail": "role assigned"}
