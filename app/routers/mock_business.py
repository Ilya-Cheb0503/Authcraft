
from fastapi import APIRouter, Depends
from app.rbac import check_access

router = APIRouter(prefix="/store", tags=["store"])

@router.get("/products")
async def list_products(user=Depends(lambda: check_access("products", "read"))):
    return [{"id": 1, "name": "Toy Car"}, {"id": 2, "name": "Puzzle"}]

@router.post("/products")
async def create_product(user=Depends(lambda: check_access("products", "create"))):
    return {"detail": "created (mock)"}

@router.delete("/products/{product_id}")
async def delete_product(product_id: int, user=Depends(lambda: check_access("products", "delete_all"))):
    return {"detail": f"deleted product {product_id} (mock)"}
