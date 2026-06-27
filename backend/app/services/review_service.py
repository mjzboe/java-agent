import uuid
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.wrong_question import WrongQuestion
from backend.app.services.llm_service import llm_service
from backend.app.services.evaluation_service import evaluation_service

CONSECUTIVE_CORRECT_TO_MASTER = 3


class ReviewService:
    async def start_review(self, user_id: uuid.UUID, category: str | None, db: AsyncSession) -> dict:
        query = select(WrongQuestion).where(
            WrongQuestion.user_id == user_id,
            WrongQuestion.mastered == False,
        )
        if category:
            query = query.where(WrongQuestion.category == category)

        result = await db.execute(query.order_by(WrongQuestion.last_reviewed_at.asc().nullsfirst()))
        questions = result.scalars().all()

        if not questions:
            return {"total": 0, "questions": []}

        return {
            "total": len(questions),
            "questions": [
                {"id": str(q.id), "category": q.category, "question_type": q.question_type}
                for q in questions
            ],
        }

    async def get_next_review_question(self, user_id: uuid.UUID, category: str | None, db: AsyncSession) -> dict | None:
        query = select(WrongQuestion).where(
            WrongQuestion.user_id == user_id,
            WrongQuestion.mastered == False,
        )
        if category:
            query = query.where(WrongQuestion.category == category)

        result = await db.execute(query.order_by(WrongQuestion.last_reviewed_at.asc().nullsfirst()).limit(1))
        wrong_q = result.scalar_one_or_none()

        if not wrong_q:
            return None

        rephrased = llm_service.rephrase_question(
            wrong_q.question_text, wrong_q.correct_answer, wrong_q.question_type
        )

        return {
            "wrong_question_id": str(wrong_q.id),
            "question_text": rephrased,
            "question_type": wrong_q.question_type,
            "is_rephrased": True,
            "_correct_answer": wrong_q.correct_answer,
        }

    async def submit_review_answer(
        self, wrong_question_id: uuid.UUID, answer: str, db: AsyncSession,
    ) -> dict:
        result = await db.execute(select(WrongQuestion).where(WrongQuestion.id == wrong_question_id))
        wrong_q = result.scalar_one_or_none()
        if not wrong_q:
            raise ValueError("错题不存在")

        evaluation = evaluation_service.evaluate(
            wrong_q.question_text, wrong_q.correct_answer, answer
        )

        wrong_q.last_user_answer = answer
        wrong_q.last_reviewed_at = datetime.utcnow()

        if evaluation["is_correct"]:
            wrong_q.consecutive_correct += 1
            if wrong_q.consecutive_correct >= CONSECUTIVE_CORRECT_TO_MASTER:
                wrong_q.mastered = True
        else:
            wrong_q.consecutive_correct = 0
            wrong_q.review_count += 1

        await db.commit()

        return {
            **evaluation,
            "correct_answer": wrong_q.correct_answer,
            "consecutive_correct": wrong_q.consecutive_correct,
            "mastered": wrong_q.mastered,
        }

    async def get_stats(self, user_id: uuid.UUID, db: AsyncSession) -> dict:
        total_result = await db.execute(
            select(func.count()).select_from(WrongQuestion).where(WrongQuestion.user_id == user_id)
        )
        mastered_result = await db.execute(
            select(func.count()).select_from(WrongQuestion).where(WrongQuestion.user_id == user_id, WrongQuestion.mastered == True)
        )
        pending_result = await db.execute(
            select(func.count()).select_from(WrongQuestion).where(WrongQuestion.user_id == user_id, WrongQuestion.mastered == False)
        )

        category_result = await db.execute(
            select(WrongQuestion.category, func.count())
            .where(WrongQuestion.user_id == user_id, WrongQuestion.mastered == False)
            .group_by(WrongQuestion.category)
        )

        by_category = {row[0]: row[1] for row in category_result.all()}

        return {
            "total": total_result.scalar() or 0,
            "mastered": mastered_result.scalar() or 0,
            "pending": pending_result.scalar() or 0,
            "by_category": by_category,
        }


review_service = ReviewService()
