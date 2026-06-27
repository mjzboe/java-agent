import uuid
from datetime import datetime
from pydantic import BaseModel


class CategoryProgress(BaseModel):
    category: str
    total_answered: int
    total_correct: int
    wrong_count: int
    mastered_count: int
    accuracy_rate: float
    updated_at: datetime | None


class DashboardData(BaseModel):
    categories: list[CategoryProgress]
    total_pending_reviews: int
    recent_sessions: list[dict]
    overall_accuracy: float
