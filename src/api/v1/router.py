from fastapi import APIRouter

from .endpoints import api

router = APIRouter(prefix="/v1")
router.include_router(api)
