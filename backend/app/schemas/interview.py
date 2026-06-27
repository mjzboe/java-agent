import uuid
from datetime import datetime
from pydantic import BaseModel, Field


CATEGORIES = [
    "Java基础", "JVM", "Spring", "MySQL", "Redis",
    "并发编程", "MyBatis", "计算机网络", "操作系统", "分布式",
    "异常处理", "集合框架"
]

QUESTION_TYPES = ["概念性", "实现性", "对比性", "场景性", "优缺点"]


class CreateSessionRequest(BaseModel):
    category: str = Field(description="技术领域")


class SubmitAnswerRequest(BaseModel):
    answer: str
    question_text: str = ""
    question_type: str = "概念性"
    correct_answer: str = ""
    is_review: bool = False
    wrong_question_id: str | None = None


class QuestionResponse(BaseModel):
    question_index: int = -1
    question_text: str
    question_type: str
    is_review: bool = False


class AnswerFeedback(BaseModel):
    score: float
    similarity_score: float | None = None
    keyword_score: float | None = None
    semantic_score: float | None = None
    missing_concepts: list[str] = []
    wrong_concepts: list[str] = []
    suggestions: list[str] = []
    brief_feedback: str = ""
    is_correct: bool
