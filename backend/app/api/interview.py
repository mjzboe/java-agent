import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.models.interview import InterviewSession
from backend.app.schemas.interview import (
    CreateSessionRequest, SubmitAnswerRequest, CATEGORIES,
)
from backend.app.api.deps import get_current_user
from backend.app.services.interview_service import interview_service

router = APIRouter(prefix="/api/interview", tags=["interview"])


@router.get("/categories")
async def list_categories():
    return {"categories": CATEGORIES}


@router.post("/sessions")
async def create_session(
    req: CreateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session = await interview_service.create_session(current_user.id, req.category, db)
    return {"id": str(session.id), "category": session.category, "status": session.status}


@router.get("/sessions")
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(InterviewSession)
        .where(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.started_at.desc())
    )
    sessions = result.scalars().all()
    return [
        {
            "id": str(s.id),
            "category": s.category,
            "status": s.status,
            "total_questions": s.total_questions,
            "correct_count": s.correct_count,
            "score": round(s.score, 1),
            "started_at": s.started_at.isoformat() if s.started_at else None,
        }
        for s in sessions
    ]


@router.get("/sessions/{session_id}/next-question")
async def get_next_question(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(InterviewSession).where(InterviewSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="面试会话不存在")

    question = await interview_service.get_next_question(session, db)
    if not question:
        return {"completed": True}

    return question


@router.post("/sessions/{session_id}/answer")
async def submit_answer(
    session_id: uuid.UUID,
    req: SubmitAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(InterviewSession).where(InterviewSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="面试会话不存在")

    feedback = await interview_service.submit_answer(
        session, req.question_text, req.question_type, req.correct_answer,
        req.answer, req.is_review, req.wrong_question_id, db,
    )
    return feedback


@router.post("/sessions/{session_id}/complete")
async def complete_session(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(InterviewSession).where(InterviewSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="面试会话不存在")

    session = await interview_service.complete_session(session, db)
    return {
        "id": str(session.id),
        "category": session.category,
        "status": session.status,
        "total_questions": session.total_questions,
        "correct_count": session.correct_count,
        "score": round(session.score, 1),
    }


@router.get("/sessions/{session_id}/result")
async def get_session_result(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(InterviewSession).where(InterviewSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="面试会话不存在")

    return {
        "id": str(session.id),
        "category": session.category,
        "status": session.status,
        "total_questions": session.total_questions,
        "correct_count": session.correct_count,
        "score": round(session.score, 1),
        "started_at": session.started_at.isoformat() if session.started_at else None,
        "completed_at": session.completed_at.isoformat() if session.completed_at else None,
        "answers": [
            {
                "id": str(a.id),
                "question_text": a.question_text,
                "question_type": a.question_type,
                "user_answer": a.user_answer,
                "correct_answer": a.correct_answer,
                "score": a.score,
                "similarity_score": a.similarity_score,
                "keyword_score": a.keyword_score,
                "semantic_score": a.semantic_score,
                "feedback": a.feedback,
            }
            for a in session.answers
        ],
    }
