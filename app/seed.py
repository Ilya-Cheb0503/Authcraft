
import asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from app.db import engine, SessionLocal
from app.models import Role, BusinessElement, AccessRoleRule, User, UserRole
from app.utils import hash_password
from app.config import settings

async def run():
    async with SessionLocal() as db:
        # roles
        admin = (await db.execute(select(Role).where(Role.name=="admin"))).scalar_one_or_none()
        user = (await db.execute(select(Role).where(Role.name=="user"))).scalar_one_or_none()
        if not admin:
            admin = Role(name="admin", description="System administrators")
            db.add(admin)
        if not user:
            user = Role(name="user", description="Regular user")
            db.add(user)
        # elements
        products = (await db.execute(select(BusinessElement).where(BusinessElement.code=="products"))).scalar_one_or_none()
        if not products:
            products = BusinessElement(code="products", description="Products catalog")
            db.add(products)
        await db.flush()
        # rules
        def ensure_rule(role, el, **perms):
            return AccessRoleRule(role_id=role.id, element_id=el.id, **perms)
        # admin full access
        exists = (await db.execute(select(AccessRoleRule).where(AccessRoleRule.role_id==admin.id, AccessRoleRule.element_id==products.id))).scalar_one_or_none()
        if not exists:
            db.add(ensure_rule(admin, products,
                read_permission=True, read_all_permission=True,
                create_permission=True, update_permission=True, update_all_permission=True,
                delete_permission=True, delete_all_permission=True
            ))
        # user limited access
        exists = (await db.execute(select(AccessRoleRule).where(AccessRoleRule.role_id==user.id, AccessRoleRule.element_id==products.id))).scalar_one_or_none()
        if not exists:
            db.add(ensure_rule(user, products, read_permission=True))

        # admin user
        admin_user = (await db.execute(select(User).where(User.email==settings.admin_email))).scalar_one_or_none()
        if not admin_user:
            admin_user = User(email=settings.admin_email, password_hash=hash_password(settings.admin_password), first_name="Admin")
            db.add(admin_user)
            await db.flush()
            db.add(UserRole(user_id=admin_user.id, role_id=admin.id))
        await db.commit()
        print("Seed done. Admin:", settings.admin_email)

if __name__ == "__main__":
    asyncio.run(run())
