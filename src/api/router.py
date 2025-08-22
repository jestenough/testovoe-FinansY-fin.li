from fastapi import APIRouter

from .redirects import redirect_api
from .v1.router import router as v1


router = APIRouter()
router.include_router(v1, prefix="/api")
router.include_router(redirect_api)
