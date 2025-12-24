from fastapi import APIRouter

from .analysis import router as analysis_router
from .auth import router as auth_router
from .files import router as files_router
from .visualization import router as visualization_router
from src.config import settings

router = APIRouter(prefix=settings.api.v1.prefix)

router.include_router(auth_router)
router.include_router(files_router)
router.include_router(analysis_router)
router.include_router(visualization_router)
