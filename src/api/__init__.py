from fastapi import APIRouter
from src.api.api_v1 import router as router_api_v1

main_router = APIRouter()

main_router.include_router(router_api_v1)
