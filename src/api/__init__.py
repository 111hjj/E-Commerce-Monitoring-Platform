from fastapi import APIRouter
from .routes.combined import router as combined_router

router = APIRouter()

# Include all combined routes
router.include_router(combined_router)
