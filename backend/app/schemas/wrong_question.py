import uuid
from datetime import datetime
from pydantic import BaseModel


class WrongQuestionResponse(BaseModel):
    id: uuid.UUID
    category: str
    question_text: str
    question_type: str
    correct_answer: str
    last_user_answer: str | None
    consecutive_correct: int
    review_count: int
    mastered: bool
    created_at: datetime
    last_reviewed_at: datetime | None


class WrongQuestionStats(BaseModel):
    total: int
    mastered: int
    pending: int
    by_category: dict[str, int]


class ReviewAnswerRequest(BaseModel):
    answer: str


class ReviewQuestionResponse(BaseModel):
    wrong_question_id: uuid.UUID
    question_text: str
    question_type: str
    is_rephrased: bool = True
