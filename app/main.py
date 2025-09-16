
from fastapi import FastAPI
from app.config import settings
from app.routers import auth, admin, mock_business

app = FastAPI(title=settings.app_name)

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(mock_business.router)

@app.get("/health")
async def health():
    return {"status": "ok"}
