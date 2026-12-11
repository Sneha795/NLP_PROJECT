from fastapi import APIRouter, Depends

from services.analysis_service import get_admin_statistics
from utils.auth import get_admin_user

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
async def admin_stats(_: dict = Depends(get_admin_user)):
    return get_admin_statistics()
