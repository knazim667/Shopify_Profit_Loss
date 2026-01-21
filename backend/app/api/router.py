from fastapi import APIRouter

from app.api.routes.customers import router as customers_router
from app.api.routes.expenses import router as expenses_router
from app.api.routes.exports import router as exports_router
from app.api.routes.imports import router as imports_router
from app.api.routes.orders import router as orders_router
from app.api.routes.postex import router as postex_router
from app.api.routes.products import router as products_router
from app.api.routes.reports import router as reports_router

api_router = APIRouter()
api_router.include_router(products_router)
api_router.include_router(orders_router)
api_router.include_router(customers_router)
api_router.include_router(postex_router)
api_router.include_router(expenses_router)
api_router.include_router(imports_router)
api_router.include_router(reports_router)
api_router.include_router(exports_router)
