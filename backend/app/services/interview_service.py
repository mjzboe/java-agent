import uuid
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.models.interview import InterviewSession, InterviewAnswer
from backend.app.models.wrong_question import WrongQuestion
from backend.app.models.progress import LearningProgress
from backend.app.schemas.interview import CATEGORIES, QUESTION_TYPES
from backend.app.services.evaluation_service import evaluation_service
from backend.app.services.rag_service import rag_service
from backend.app.services.llm_service import llm_service

QUESTIONS_PER_SESSION = 10
REVIEW_RATIO = 0.3
CONSECUTIVE_CORRECT_TO_MASTER = 3


class InterviewService:
    async def create_session(self, user_id: uuid.UUID, category: str, db: AsyncSession) -> InterviewSession:
        if category not in CATEGORIES:
            raise ValueError(f"不支持的技术领域: {category}")

        session = InterviewSession(
            user_id=user_id,
            category=category,
            status="in_progress",
            total_questions=0,
            correct_count=0,
            score=0,
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session

    async def get_next_question(self, session: InterviewSession, db: AsyncSession) -> dict | None:
        if session.status != "in_progress":
            return None

        result = await db.execute(
            select(func.count()).select_from(InterviewAnswer).where(InterviewAnswer.session_id == session.id)
        )
        answered_count = result.scalar() or 0
        if answered_count >= QUESTIONS_PER_SESSION:
            return None

        review_slots = int(QUESTIONS_PER_SESSION * REVIEW_RATIO)
        is_review_slot = answered_count < review_slots

        if is_review_slot:
            question = await self._get_review_question(session.user_id, session.category, db)
            if question:
                return question

        return await self._get_new_question(session.category, db)

    async def _get_review_question(self, user_id: uuid.UUID, category: str, db: AsyncSession) -> dict | None:
        result = await db.execute(
            select(WrongQuestion)
            .where(
                WrongQuestion.user_id == user_id,
                WrongQuestion.category == category,
                WrongQuestion.mastered == False,
            )
            .order_by(WrongQuestion.last_reviewed_at.asc().nullsfirst())
            .limit(1)
        )
        wrong_q = result.scalar_one_or_none()
        if not wrong_q:
            return None

        rephrased = llm_service.rephrase_question(
            wrong_q.question_text, wrong_q.correct_answer, wrong_q.question_type
        )
        return {
            "question_index": -1,
            "question_text": rephrased,
            "question_type": wrong_q.question_type,
            "is_review": True,
            "_wrong_question_id": str(wrong_q.id),
            "_correct_answer": wrong_q.correct_answer,
        }

    async def _get_new_question(self, category: str, db: AsyncSession) -> dict | None:
        try:
            context = rag_service.retrieve_context(
                question=f"关于{category}的核心知识点",
                category=category,
                top_n=3,
            )
            context_text = "\n".join([r.get("text", "") for r in context])
        except Exception:
            context_text = f"{category}相关的Java知识"

        import random
        question_type = random.choices(QUESTION_TYPES, weights=[30, 20, 20, 20, 10])[0]

        generated = llm_service.generate_question(category, question_type, context_text)

        return {
            "question_index": -1,
            "question_text": generated.get("question_text", f"请解释{category}的核心概念"),
            "question_type": generated.get("question_type", question_type),
            "is_review": False,
            "_correct_answer": generated.get("correct_answer", ""),
        }

    async def submit_answer(
        self, session: InterviewSession, question_text: str, question_type: str,
        correct_answer: str, user_answer: str, is_review: bool,
        wrong_question_id: str | None, db: AsyncSession,
    ) -> dict:
        evaluation = evaluation_service.evaluate(question_text, correct_answer, user_answer)

        answer = InterviewAnswer(
            session_id=session.id,
            question_text=question_text,
            question_type=question_type,
            user_answer=user_answer,
            correct_answer=correct_answer,
            score=evaluation["score"],
            similarity_score=evaluation["similarity_score"],
            keyword_score=evaluation["keyword_score"],
            semantic_score=evaluation["semantic_score"],
            feedback={
                "missing_concepts": evaluation["missing_concepts"],
                "wrong_concepts": evaluation["wrong_concepts"],
                "suggestions": evaluation["suggestions"],
                "brief_feedback": evaluation["brief_feedback"],
            },
        )
        db.add(answer)

        session.total_questions = (session.total_questions or 0) + 1
        if evaluation["is_correct"]:
            session.correct_count = (session.correct_count or 0) + 1
        session.score = (session.correct_count / session.total_questions) * 100

        if not evaluation["is_correct"]:
            await self._save_wrong_question(
                session.user_id, session.category, question_text, question_type,
                correct_answer, user_answer, answer.id, db,
            )

        if is_review and wrong_question_id:
            await self._update_review_status(
                uuid.UUID(wrong_question_id), evaluation["is_correct"], db,
            )

        await db.commit()
        await db.refresh(answer)

        return {
            **evaluation,
            "answer_id": str(answer.id),
            "correct_answer": correct_answer,
        }

    async def _save_wrong_question(
        self, user_id: uuid.UUID, category: str, question_text: str,
        question_type: str, correct_answer: str, user_answer: str,
        source_answer_id: uuid.UUID, db: AsyncSession,
    ):
        result = await db.execute(
            select(WrongQuestion).where(
                WrongQuestion.user_id == user_id,
                WrongQuestion.question_text == question_text,
                WrongQuestion.mastered == False,
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.last_user_answer = user_answer
            existing.consecutive_correct = 0
            existing.review_count += 1
            existing.last_reviewed_at = datetime.utcnow()
        else:
            wrong_q = WrongQuestion(
                user_id=user_id,
                category=category,
                question_text=question_text,
                question_type=question_type,
                correct_answer=correct_answer,
                last_user_answer=user_answer,
                source_answer_id=source_answer_id,
            )
            db.add(wrong_q)

    async def _update_review_status(self, wrong_question_id: uuid.UUID, is_correct: bool, db: AsyncSession):
        result = await db.execute(select(WrongQuestion).where(WrongQuestion.id == wrong_question_id))
        wrong_q = result.scalar_one_or_none()
        if not wrong_q:
            return

        if is_correct:
            wrong_q.consecutive_correct += 1
            if wrong_q.consecutive_correct >= CONSECUTIVE_CORRECT_TO_MASTER:
                wrong_q.mastered = True
        else:
            wrong_q.consecutive_correct = 0
            wrong_q.review_count += 1
        wrong_q.last_reviewed_at = datetime.utcnow()

    async def complete_session(self, session: InterviewSession, db: AsyncSession) -> InterviewSession:
        session.status = "completed"
        session.completed_at = datetime.utcnow()
        await db.commit()
        await db.refresh(session)

        await self._update_progress(session, db)
        return session

    async def _update_progress(self, session: InterviewSession, db: AsyncSession):
        result = await db.execute(
            select(LearningProgress).where(
                LearningProgress.user_id == session.user_id,
                LearningProgress.category == session.category,
            )
        )
        progress = result.scalar_one_or_none()

        if not progress:
            progress = LearningProgress(
                user_id=session.user_id,
                category=session.category,
                total_answered=0,
                total_correct=0,
                wrong_count=0,
                mastered_count=0,
                accuracy_rate=0,
            )
            db.add(progress)

        progress.total_answered = (progress.total_answered or 0) + (session.total_questions or 0)
        progress.total_correct = (progress.total_correct or 0) + (session.correct_count or 0)
        progress.accuracy_rate = progress.total_correct / progress.total_answered if progress.total_answered > 0 else 0

        wrong_result = await db.execute(
            select(func.count()).select_from(WrongQuestion).where(
                WrongQuestion.user_id == session.user_id,
                WrongQuestion.category == session.category,
                WrongQuestion.mastered == False,
            )
        )
        progress.wrong_count = wrong_result.scalar() or 0

        mastered_result = await db.execute(
            select(func.count()).select_from(WrongQuestion).where(
                WrongQuestion.user_id == session.user_id,
                WrongQuestion.category == session.category,
                WrongQuestion.mastered == True,
            )
        )
        progress.mastered_count = mastered_result.scalar() or 0

        progress.updated_at = datetime.utcnow()
        await db.commit()

    async def get_session_with_answers(self, session_id: uuid.UUID, db: AsyncSession) -> InterviewSession | None:
        result = await db.execute(
            select(InterviewSession)
            .options(selectinload(InterviewSession.answers))
            .where(InterviewSession.id == session_id)
        )
        return result.scalar_one_or_none()


interview_service = InterviewService()
