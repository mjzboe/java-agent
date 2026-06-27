from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.api.deps import get_current_user
from backend.app.services.progress_service import progress_service

router = APIRouter(prefix="/api/progress", tags=["progress"])


@router.get("")
async def get_all_progress(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await progress_service.get_all_progress(current_user.id, db)


@router.get("/{category}")
async def get_category_progress(
    category: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await progress_service.get_category_progress(current_user.id, category, db)
    if not result:
        return {"category": category, "total_answered": 0, "total_correct": 0, "wrong_count": 0, "mastered_count": 0, "accuracy_rate": 0}
    return result


@router.get("/dashboard/summary")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await progress_service.get_dashboard(current_user.id, db)
