import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.progress import LearningProgress
from backend.app.models.interview import InterviewSession
from backend.app.schemas.interview import CATEGORIES


class ProgressService:
    async def get_all_progress(self, user_id: uuid.UUID, db: AsyncSession) -> list[dict]:
        result = await db.execute(
            select(LearningProgress).where(LearningProgress.user_id == user_id)
        )
        progress_list = result.scalars().all()

        progress_map = {p.category: p for p in progress_list}

        all_progress = []
        for category in CATEGORIES:
            p = progress_map.get(category)
            if p:
                all_progress.append({
                    "category": p.category,
                    "total_answered": p.total_answered,
                    "total_correct": p.total_correct,
                    "wrong_count": p.wrong_count,
                    "mastered_count": p.mastered_count,
                    "accuracy_rate": round(p.accuracy_rate, 2),
                    "updated_at": p.updated_at.isoformat() if p.updated_at else None,
                })
            else:
                all_progress.append({
                    "category": category,
                    "total_answered": 0,
                    "total_correct": 0,
                    "wrong_count": 0,
                    "mastered_count": 0,
                    "accuracy_rate": 0,
                    "updated_at": None,
                })

        return all_progress

    async def get_category_progress(self, user_id: uuid.UUID, category: str, db: AsyncSession) -> dict | None:
        result = await db.execute(
            select(LearningProgress).where(
                LearningProgress.user_id == user_id,
                LearningProgress.category == category,
            )
        )
        p = result.scalar_one_or_none()
        if not p:
            return None

        return {
            "category": p.category,
            "total_answered": p.total_answered,
            "total_correct": p.total_correct,
            "wrong_count": p.wrong_count,
            "mastered_count": p.mastered_count,
            "accuracy_rate": round(p.accuracy_rate, 2),
            "updated_at": p.updated_at.isoformat() if p.updated_at else None,
        }

    async def get_dashboard(self, user_id: uuid.UUID, db: AsyncSession) -> dict:
        all_progress = await self.get_all_progress(user_id, db)

        total_answered = sum(p["total_answered"] for p in all_progress)
        total_correct = sum(p["total_correct"] for p in all_progress)
        overall_accuracy = total_correct / total_answered if total_answered > 0 else 0

        total_pending = sum(p["wrong_count"] for p in all_progress)

        recent_result = await db.execute(
            select(InterviewSession)
            .where(InterviewSession.user_id == user_id)
            .order_by(InterviewSession.started_at.desc())
            .limit(5)
        )
        recent_sessions = [
            {
                "id": str(s.id),
                "category": s.category,
                "score": round(s.score, 1),
                "status": s.status,
                "started_at": s.started_at.isoformat() if s.started_at else None,
            }
            for s in recent_result.scalars().all()
        ]

        return {
            "categories": all_progress,
            "total_pending_reviews": total_pending,
            "recent_sessions": recent_sessions,
            "overall_accuracy": round(overall_accuracy, 2),
        }


progress_service = ProgressService()
