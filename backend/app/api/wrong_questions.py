import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.models.wrong_question import WrongQuestion
from backend.app.schemas.wrong_question import ReviewAnswerRequest
from backend.app.api.deps import get_current_user
from backend.app.services.review_service import review_service

router = APIRouter(prefix="/api/wrong-questions", tags=["wrong-questions"])


@router.get("")
async def list_wrong_questions(
    category: str | None = Query(None),
    mastered: bool | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(WrongQuestion).where(WrongQuestion.user_id == current_user.id)
    if category:
        query = query.where(WrongQuestion.category == category)
    if mastered is not None:
        query = query.where(WrongQuestion.mastered == mastered)
    query = query.order_by(WrongQuestion.created_at.desc())

    result = await db.execute(query)
    questions = result.scalars().all()

    return [
        {
            "id": str(q.id),
            "category": q.category,
            "question_text": q.question_text,
            "question_type": q.question_type,
            "correct_answer": q.correct_answer,
            "last_user_answer": q.last_user_answer,
            "consecutive_correct": q.consecutive_correct,
            "review_count": q.review_count,
            "mastered": q.mastered,
            "created_at": q.created_at.isoformat() if q.created_at else None,
            "last_reviewed_at": q.last_reviewed_at.isoformat() if q.last_reviewed_at else None,
        }
        for q in questions
    ]


@router.get("/stats")
async def get_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await review_service.get_stats(current_user.id, db)


@router.post("/review/start")
async def start_review(
    category: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await review_service.start_review(current_user.id, category, db)


@router.get("/review/next")
async def get_next_review(
    category: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    question = await review_service.get_next_review_question(current_user.id, category, db)
    if not question:
        return {"completed": True}
    return question


@router.post("/review/answer")
async def submit_review_answer(
    wrong_question_id: uuid.UUID,
    req: ReviewAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await review_service.submit_review_answer(wrong_question_id, req.answer, db)


@router.delete("/{wrong_question_id}")
async def delete_wrong_question(
    wrong_question_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(WrongQuestion).where(
            WrongQuestion.id == wrong_question_id,
            WrongQuestion.user_id == current_user.id,
        )
    )
    wrong_q = result.scalar_one_or_none()
    if not wrong_q:
        raise HTTPException(status_code=404, detail="错题不存在")

    await db.delete(wrong_q)
    await db.commit()
    return {"deleted": True}
