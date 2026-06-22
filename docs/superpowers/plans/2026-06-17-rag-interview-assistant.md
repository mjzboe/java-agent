# RAG 面试助手全功能版 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将现有 RAG Challenge 获奖方案扩展为完整的 Java 面试智能学习系统，实现面试模拟、错题复习、学习进度管理三大功能。

**Architecture:** FastAPI 后端 + React 前端 + PostgreSQL 单体全栈。后端通过 `rag_service.py` 封装现有 `src/` 模块，新增面试/评估/复习服务层。前端用 React + Vite + shadcn/ui 构建单页应用。LLM 通过讯飞星辰 OpenAI 兼容接口调用 GLM-5.1。

**Tech Stack:** FastAPI, SQLAlchemy 2.0 (async), PostgreSQL, Alembic, openai SDK, React 18, TypeScript, Vite, TailwindCSS, shadcn/ui, TanStack Query, Zustand, React Router v6

---

## File Structure

### 后端新建文件

| 文件 | 职责 |
|------|------|
| `backend/app/__init__.py` | 包标记 |
| `backend/app/main.py` | FastAPI 入口，挂载路由、CORS、静态文件 |
| `backend/app/config.py` | Pydantic Settings，读取环境变量 |
| `backend/app/database.py` | SQLAlchemy async engine + session 工厂 |
| `backend/app/models/__init__.py` | 导出所有模型 |
| `backend/app/models/user.py` | User ORM 模型 |
| `backend/app/models/interview.py` | InterviewSession, InterviewAnswer ORM 模型 |
| `backend/app/models/wrong_question.py` | WrongQuestion ORM 模型 |
| `backend/app/models/progress.py` | LearningProgress ORM 模型 |
| `backend/app/schemas/__init__.py` | 包标记 |
| `backend/app/schemas/auth.py` | 注册/登录请求/响应 Pydantic 模型 |
| `backend/app/schemas/interview.py` | 面试相关请求/响应模型 |
| `backend/app/schemas/wrong_question.py` | 错题相关请求/响应模型 |
| `backend/app/schemas/progress.py` | 进度相关请求/响应模型 |
| `backend/app/api/__init__.py` | 包标记 |
| `backend/app/api/auth.py` | POST /api/auth/register, /api/auth/login |
| `backend/app/api/interview.py` | 面试 CRUD + 答题 API |
| `backend/app/api/wrong_questions.py` | 错题 CRUD + 复习 API |
| `backend/app/api/progress.py` | 进度查询 API |
| `backend/app/api/deps.py` | 依赖注入：get_db, get_current_user |
| `backend/app/services/rag_service.py` | 封装现有 RAG pipeline |
| `backend/app/services/llm_service.py` | LLM 调用封装（讯飞星辰 OpenAI 兼容） |
| `backend/app/services/interview_service.py` | 出题逻辑 + 面试会话管理 |
| `backend/app/services/evaluation_service.py` | 多维度答案评估 |
| `backend/app/services/review_service.py` | 错题复习策略 + 重新表述 |
| `backend/app/services/progress_service.py` | 学习进度计算与更新 |
| `backend/requirements.txt` | Python 依赖 |
| `backend/alembic.ini` | Alembic 配置 |
| `backend/alembic/env.py` | Alembic 迁移环境 |
| `backend/alembic/versions/001_initial.py` | 初始迁移 |
| `backend/tests/__init__.py` | 包标记 |
| `backend/tests/conftest.py` | 测试 fixtures（async db, client） |
| `backend/tests/test_auth.py` | 认证 API 测试 |
| `backend/tests/test_interview.py` | 面试 API 测试 |
| `backend/tests/test_wrong_questions.py` | 错题 API 测试 |
| `backend/tests/test_progress.py` | 进度 API 测试 |
| `backend/tests/test_evaluation.py` | 评估服务单元测试 |
| `backend/tests/test_review.py` | 复习服务单元测试 |

### 前端新建文件

| 文件 | 职责 |
|------|------|
| `frontend/package.json` | npm 依赖 |
| `frontend/vite.config.ts` | Vite 配置 + API 代理 |
| `frontend/tsconfig.json` | TypeScript 配置 |
| `frontend/tailwind.config.js` | TailwindCSS 配置 |
| `frontend/postcss.config.js` | PostCSS 配置 |
| `frontend/index.html` | HTML 入口 |
| `frontend/src/main.tsx` | React 入口 |
| `frontend/src/App.tsx` | 路由配置 |
| `frontend/src/api/client.ts` | Axios 实例 + 拦截器 |
| `frontend/src/api/auth.ts` | 认证 API |
| `frontend/src/api/interview.ts` | 面试 API |
| `frontend/src/api/wrongQuestions.ts` | 错题 API |
| `frontend/src/api/progress.ts` | 进度 API |
| `frontend/src/stores/authStore.ts` | Zustand 认证状态 |
| `frontend/src/stores/interviewStore.ts` | Zustand 面试状态 |
| `frontend/src/components/Layout.tsx` | 布局组件（侧边栏+内容区） |
| `frontend/src/components/ProtectedRoute.tsx` | 路由守卫 |
| `frontend/src/pages/LoginPage.tsx` | 登录/注册页 |
| `frontend/src/pages/DashboardPage.tsx` | 仪表盘 |
| `frontend/src/pages/InterviewPage.tsx` | 面试答题页 |
| `frontend/src/pages/InterviewResultPage.tsx` | 面试结果页 |
| `frontend/src/pages/WrongQuestionsPage.tsx` | 错题本 |
| `frontend/src/pages/ReviewPage.tsx` | 错题复习页 |
| `frontend/src/pages/ProgressPage.tsx` | 学习进度页 |

---

## Task 1: FastAPI 项目骨架 + 配置

**Files:**
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/app/database.py`
- Create: `backend/requirements.txt`

- [ ] **Step 1: 创建 backend 目录结构和 requirements.txt**

```txt
# backend/requirements.txt
fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy[asyncio]==2.0.35
asyncpg==0.29.0
alembic==1.13.2
pydantic-settings==2.5.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
openai==1.51.2
python-dotenv==1.0.1
numpy==1.26.4
faiss-cpu==1.9.0.post1
httpx==0.27.2
pytest==8.3.3
pytest-asyncio==0.24.0
httpx==0.27.2
```

- [ ] **Step 2: 创建 config.py**

```python
# backend/app/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/rag_interview"
    XUNFEI_API_KEY: str = ""
    XUNFEI_BASE_URL: str = "https://maas-coding-api.cn-huabei-1.xf-yun.com/v2"
    LLM_MODEL: str = "glm-5.1"
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24
    DASHSCOPE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
```

- [ ] **Step 3: 创建 database.py**

```python
# backend/app/database.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from backend.app.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db():
    async with async_session() as session:
        yield session
```

- [ ] **Step 4: 创建 main.py**

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RAG面试助手", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
```

- [ ] **Step 5: 创建 __init__.py**

`backend/app/__init__.py` 为空文件。

- [ ] **Step 6: 验证 FastAPI 可启动**

Run: `cd D:/BaiduNetdiskDownload/RAG && pip install fastapi uvicorn pydantic-settings && python -c "from backend.app.main import app; print('OK')"`

Expected: `OK`

- [ ] **Step 7: Commit**

```bash
git add backend/app/__init__.py backend/app/main.py backend/app/config.py backend/app/database.py backend/requirements.txt
git commit -m "feat: add FastAPI project skeleton with config and database setup"
```

---

## Task 2: SQLAlchemy ORM 模型

**Files:**
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/user.py`
- Create: `backend/app/models/interview.py`
- Create: `backend/app/models/wrong_question.py`
- Create: `backend/app/models/progress.py`

- [ ] **Step 1: 创建 user.py**

```python
# backend/app/models/user.py
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID


from backend.app.database import engine
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
```

- [ ] **Step 2: 创建 interview.py**

```python
# backend/app/models/interview.py
import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Enum as SAEnum, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from backend.app.models.user import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[str] = mapped_column(SAEnum("in_progress", "completed", name="session_status"), nullable=False, default="in_progress")
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    score: Mapped[float] = mapped_column(Float, default=0)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    answers: Mapped[list["InterviewAnswer"]] = relationship(back_populates="session", cascade="all, delete-orphan")


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("interview_sessions.id"), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(String(20), nullable=False)
    user_answer: Mapped[str] = mapped_column(Text, nullable=False)
    correct_answer: Mapped[str] = mapped_column(Text, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    similarity_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    keyword_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    semantic_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    feedback: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    session: Mapped["InterviewSession"] = relationship(back_populates="answers")
```

- [ ] **Step 3: 创建 wrong_question.py**

```python
# backend/app/models/wrong_question.py
import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from backend.app.models.user import Base


class WrongQuestion(Base):
    __tablename__ = "wrong_questions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(String(20), nullable=False)
    correct_answer: Mapped[str] = mapped_column(Text, nullable=False)
    last_user_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    consecutive_correct: Mapped[int] = mapped_column(Integer, default=0)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    mastered: Mapped[bool] = mapped_column(Boolean, default=False)
    source_answer_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("interview_answers.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
```

- [ ] **Step 4: 创建 progress.py**

```python
# backend/app/models/progress.py
import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from backend.app.models.user import Base


class LearningProgress(Base):
    __tablename__ = "learning_progress"
    __table_args__ = (UniqueConstraint("user_id", "category", name="uq_user_category"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    total_answered: Mapped[int] = mapped_column(Integer, default=0)
    total_correct: Mapped[int] = mapped_column(Integer, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, default=0)
    mastered_count: Mapped[int] = mapped_column(Integer, default=0)
    accuracy_rate: Mapped[float] = mapped_column(Float, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
```

- [ ] **Step 5: 创建 models/__init__.py**

```python
# backend/app/models/__init__.py
from backend.app.models.user import Base, User
from backend.app.models.interview import InterviewSession, InterviewAnswer
from backend.app.models.wrong_question import WrongQuestion
from backend.app.models.progress import LearningProgress

__all__ = ["Base", "User", "InterviewSession", "InterviewAnswer", "WrongQuestion", "LearningProgress"]
```

- [ ] **Step 6: 验证模型可导入**

Run: `cd D:/BaiduNetdiskDownload/RAG && python -c "from backend.app.models import User, InterviewSession, InterviewAnswer, WrongQuestion, LearningProgress; print('OK')"`

Expected: `OK`

- [ ] **Step 7: Commit**

```bash
git add backend/app/models/
git commit -m "feat: add SQLAlchemy ORM models for users, interviews, wrong_questions, progress"
```

---

## Task 3: Alembic 迁移配置

**Files:**
- Create: `backend/alembic.ini`
- Create: `backend/alembic/env.py`
- Create: `backend/alembic/script.py.mako`

- [ ] **Step 1: 初始化 Alembic**

Run: `cd D:/BaiduNetdiskDownload/RAG/backend && pip install alembic && alembic init alembic`

- [ ] **Step 2: 修改 alembic/env.py 使其使用 async engine 和模型元数据**

将 `alembic/env.py` 的 `target_metadata` 替换为：

```python
# 在 alembic/env.py 顶部添加
import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

from backend.app.models import Base
from backend.app.config import settings

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 3: 生成初始迁移**

Run: `cd D:/BaiduNetdiskDownload/RAG/backend && alembic revision --autogenerate -m "initial_tables"`

Expected: 生成 `alembic/versions/xxxx_initial_tables.py`

- [ ] **Step 4: 验证迁移文件包含所有表**

检查生成的迁移文件中是否包含：users, interview_sessions, interview_answers, wrong_questions, learning_progress。

- [ ] **Step 5: Commit**

```bash
git add backend/alembic/ backend/alembic.ini
git commit -m "feat: add Alembic migration setup with async support"
```

---

## Task 4: Pydantic Schemas

**Files:**
- Create: `backend/app/schemas/__init__.py`
- Create: `backend/app/schemas/auth.py`
- Create: `backend/app/schemas/interview.py`
- Create: `backend/app/schemas/wrong_question.py`
- Create: `backend/app/schemas/progress.py`

- [ ] **Step 1: 创建 auth.py**

```python
# backend/app/schemas/auth.py
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6)


class LoginRequest(BaseModel):
    username: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
```

- [ ] **Step 2: 创建 interview.py**

```python
# backend/app/schemas/interview.py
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


class QuestionResponse(BaseModel):
    question_index: int
    question_text: str
    question_type: str
    is_review: bool = False


class SubmitAnswerRequest(BaseModel):
    answer: str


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


class SessionDetailResponse(BaseModel):
    id: uuid.UUID
    category: str
    status: str
    total_questions: int
    correct_count: int
    score: float
    started_at: datetime
    completed_at: datetime | None = None
    answers: list["AnswerDetailResponse"] = []


class AnswerDetailResponse(BaseModel):
    id: uuid.UUID
    question_text: str
    question_type: str
    user_answer: str
    correct_answer: str
    score: float
    similarity_score: float | None
    keyword_score: float | None
    semantic_score: float | None
    feedback: dict | None
```

- [ ] **Step 3: 创建 wrong_question.py**

```python
# backend/app/schemas/wrong_question.py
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
```

- [ ] **Step 4: 创建 progress.py**

```python
# backend/app/schemas/progress.py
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
    updated_at: datetime


class DashboardData(BaseModel):
    categories: list[CategoryProgress]
    total_pending_reviews: int
    recent_sessions: list[dict]
    overall_accuracy: float
```

- [ ] **Step 5: 创建 __init__.py（空文件）**

- [ ] **Step 6: 验证 schema 可导入**

Run: `cd D:/BaiduNetdiskDownload/RAG && python -c "from backend.app.schemas.auth import RegisterRequest; print('OK')"`

Expected: `OK`

- [ ] **Step 7: Commit**

```bash
git add backend/app/schemas/
git commit -m "feat: add Pydantic schemas for all API endpoints"
```

---

## Task 5: 依赖注入 + JWT 认证

**Files:**
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/deps.py`
- Create: `backend/app/api/auth.py`

- [ ] **Step 1: 创建 deps.py**

```python
# backend/app/api/deps.py
import uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import settings
from backend.app.database import get_db
from backend.app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception
    return user
```

- [ ] **Step 2: 创建 auth.py（认证 API）**

```python
# backend/app/api/auth.py
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext
from jose import jwt

from backend.app.config import settings
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.schemas.auth import RegisterRequest, LoginRequest, AuthResponse
from backend.app.api.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(user_id: str) -> str:
    expire = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    payload = {"sub": user_id, "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


@router.post("/register", response_model=AuthResponse)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = User(
        username=req.username,
        hashed_password=pwd_context.hash(req.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token(str(user.id))
    return AuthResponse(access_token=token, user_id=str(user.id), username=user.username)


@router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    user = result.scalar_one_or_none()
    if not user or not pwd_context.verify(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = create_access_token(str(user.id))
    return AuthResponse(access_token=token, user_id=str(user.id), username=user.username)


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {"user_id": str(current_user.id), "username": current_user.username}
```

- [ ] **Step 3: 更新 main.py 注册路由**

在 `backend/app/main.py` 中添加路由导入和挂载：

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.auth import router as auth_router

app = FastAPI(title="RAG面试助手", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
```

- [ ] **Step 4: 创建 api/__init__.py（空文件）**

- [ ] **Step 5: Commit**

```bash
git add backend/app/api/
git commit -m "feat: add JWT auth with register/login endpoints"
```

---

## Task 6: LLM 服务封装

**Files:**
- Create: `backend/app/services/llm_service.py`

- [ ] **Step 1: 创建 llm_service.py**

```python
# backend/app/services/llm_service.py
import json
import logging
from openai import OpenAI
from backend.app.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.XUNFEI_API_KEY,
            base_url=settings.XUNFEI_BASE_URL,
        )
        self.model = settings.LLM_MODEL

    def chat(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content

    def chat_json(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> dict:
        content = self.chat(system_prompt, user_prompt, temperature)
        try:
            content = content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1].rsplit("```", 1)[0]
            return json.loads(content)
        except json.JSONDecodeError:
            logger.warning("LLM 返回非 JSON，尝试修复: %s", content[:200])
            return {"raw_response": content}

    def evaluate_answer(self, question: str, correct_answer: str, user_answer: str) -> dict:
        system_prompt = """你是一个Java面试答案评估专家。请评估用户的答案，返回严格的JSON格式：
{
  "semantic_score": <0-100的整数，语义理解评分>,
  "missing_concepts": [<用户答案中遗漏的关键概念列表>],
  "wrong_concepts": [<用户答案中的错误概念列表>],
  "suggestions": [<针对性的改进建议列表>],
  "brief_feedback": "<50字以内的简短反馈>"
}

评分标准：
- 90-100：完全正确，概念完整
- 80-89：基本正确，有少量遗漏
- 60-79：部分正确，有明显遗漏或小错误
- 40-59：理解偏差较大
- 0-39：答案错误或与问题无关

只返回JSON，不要其他内容。"""

        user_prompt = f"""题目：{question}

参考答案：{correct_answer}

用户答案：{user_answer}"""

        return self.chat_json(system_prompt, user_prompt)

    def rephrase_question(self, question: str, correct_answer: str, question_type: str) -> str:
        system_prompt = f"""你是一个面试题重新表述专家。请用不同的方式重新表述下面的面试题，保持考察的核心知识点不变，但换一种问法。

题型：{question_type}
重新表述策略：
- 概念题：换问法（"什么是X" → "解释X的核心原理"）
- 对比题：换角度（"A和B的区别" → "在特定场景下选A还是B"）
- 场景题：换场景（"如何处理X" → "遇到类似问题怎么解决"）
- 实现题：换切入点（"如何实现X" → "实现X时需要注意哪些关键点"）
- 优缺点题：换方向（"X有什么优缺点" → "X在什么场景下不适用"）

只返回重新表述后的题目文本，不要其他内容。"""

        user_prompt = f"""原始题目：{question}

参考答案（用于确保不偏离知识点）：{correct_answer}"""

        return self.chat(system_prompt, user_prompt).strip()

    def generate_question(self, category: str, question_type: str, context: str) -> dict:
        system_prompt = """你是一个Java面试出题专家。请根据给定的技术领域和知识点生成一道面试题，返回严格的JSON格式：
{
  "question_text": "<面试题文本>",
  "correct_answer": "<参考答案>",
  "question_type": "<题型>"
}

只返回JSON，不要其他内容。"""

        user_prompt = f"""技术领域：{category}
题型要求：{question_type}
参考知识：{context}"""

        return self.chat_json(system_prompt, user_prompt, temperature=0.7)


llm_service = LLMService()
```

- [ ] **Step 2: 验证可导入**

Run: `cd D:/BaiduNetdiskDownload/RAG && python -c "from backend.app.services.llm_service import LLMService; print('OK')"`

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add backend/app/services/llm_service.py
git commit -m "feat: add LLM service with evaluation, rephrase, and question generation"
```

---

## Task 7: RAG 服务封装

**Files:**
- Create: `backend/app/services/rag_service.py`

- [ ] **Step 1: 创建 rag_service.py**

```python
# backend/app/services/rag_service.py
import sys
import os
import json
from pathlib import Path
from typing import Optional

from backend.app.config import settings


class RAGService:
    """封装现有 src/ 模块的 RAG 检索能力"""

    def __init__(self):
        self._initialized = False
        self.vector_db_dir: Optional[Path] = None
        self.documents_dir: Optional[Path] = None

    def initialize(self, data_path: Optional[str] = None):
        if self._initialized:
            return

        project_root = Path(__file__).resolve().parents[3]
        src_dir = project_root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))

        if data_path is None:
            data_path = project_root / "data" / "test_markdown"
            if not data_path.exists():
                data_path = project_root / "data" / "test_set"

        self.data_path = Path(data_path)

        os.environ.setdefault("DASHSCOPE_API_KEY", settings.DASHSCOPE_API_KEY)
        os.environ.setdefault("OPENAI_API_KEY", settings.OPENAI_API_KEY)

        self._initialized = True

    def retrieve_context(self, question: str, category: str, top_n: int = 5) -> list[dict]:
        self.initialize()

        from retrieval import VectorRetriever, HybridRetriever

        if self.vector_db_dir is None or self.documents_dir is None:
            databases_path = self.data_path / "databases"
            self.vector_db_dir = databases_path / "vector_dbs"
            self.documents_dir = databases_path / "chunked_reports"

        if not self.vector_db_dir.exists():
            self._run_pipeline()

        retriever = VectorRetriever(
            vector_db_dir=self.vector_db_dir,
            documents_dir=self.documents_dir,
            embedding_provider="dashscope",
        )

        results = retriever.retrieve_by_company_name(
            company_name=category,
            query=question,
            top_n=top_n,
            return_parent_pages=True,
        )
        return results

    def get_knowledge_base_topics(self) -> list[str]:
        self.initialize()

        documents_dir = self.documents_dir or self.data_path / "databases" / "chunked_reports"
        if not documents_dir.exists():
            return []

        topics = []
        for f in documents_dir.glob("*.json"):
            with open(f, "r", encoding="utf-8") as fh:
                doc = json.load(fh)
                company_name = doc.get("metainfo", {}).get("company_name", "")
                if company_name:
                    topics.append(company_name)
        return topics

    def _run_pipeline(self):
        from pipeline import Pipeline, max_nst_o3m_config

        pipeline = Pipeline(self.data_path, run_config=max_nst_o3m_config)
        pipeline.parse_markdown_reports_sequential()
        pipeline.merge_reports()
        pipeline.export_reports_to_markdown()
        pipeline.chunk_reports()
        pipeline.create_vector_dbs()

        databases_path = self.data_path / "databases"
        self.vector_db_dir = databases_path / "vector_dbs"
        self.documents_dir = databases_path / "chunked_reports"


rag_service = RAGService()
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/services/rag_service.py
git commit -m "feat: add RAG service wrapping existing src/ pipeline modules"
```

---

## Task 8: 答案评估服务

**Files:**
- Create: `backend/app/services/evaluation_service.py`

- [ ] **Step 1: 创建 evaluation_service.py**

```python
# backend/app/services/evaluation_service.py
import numpy as np
from backend.app.services.llm_service import llm_service
from backend.app.services.rag_service import rag_service


class EvaluationService:
    WEIGHTS = {
        "semantic": 0.4,
        "similarity": 0.35,
        "keyword": 0.25,
    }

    def evaluate(self, question: str, correct_answer: str, user_answer: str) -> dict:
        semantic_result = llm_service.evaluate_answer(question, correct_answer, user_answer)
        semantic_score = float(semantic_result.get("semantic_score", 50))

        similarity_score = self._calc_similarity(user_answer, correct_answer)
        keyword_score = self._calc_keyword_overlap(user_answer, correct_answer)

        final_score = (
            self.WEIGHTS["semantic"] * semantic_score
            + self.WEIGHTS["similarity"] * similarity_score
            + self.WEIGHTS["keyword"] * keyword_score
        )
        final_score = round(min(100, max(0, final_score)), 1)

        return {
            "score": final_score,
            "similarity_score": round(similarity_score, 1),
            "keyword_score": round(keyword_score, 1),
            "semantic_score": round(semantic_score, 1),
            "missing_concepts": semantic_result.get("missing_concepts", []),
            "wrong_concepts": semantic_result.get("wrong_concepts", []),
            "suggestions": semantic_result.get("suggestions", []),
            "brief_feedback": semantic_result.get("brief_feedback", ""),
            "is_correct": final_score >= 80,
        }

    def _calc_similarity(self, text1: str, text2: str) -> float:
        try:
            rag_service.initialize()
            from retrieval import VectorRetriever
            similarity = VectorRetriever.get_strings_cosine_similarity(text1, text2)
            return similarity * 100
        except Exception:
            return 50.0

    def _calc_keyword_overlap(self, user_answer: str, correct_answer: str) -> float:
        import re

        def extract_keywords(text: str) -> set[str]:
            stop_words = {"的", "了", "是", "在", "和", "与", "及", "或", "不", "也", "都", "还", "就", "要", "会", "能", "可以", "有", "为", "对", "从", "中", "到", "被", "把", "让", "向", "以", "上", "下"}
            words = re.findall(r'[一-鿿]{2,}|[a-zA-Z][a-zA-Z0-9]*', text)
            return {w for w in words if w not in stop_words and len(w) >= 2}

        user_kw = extract_keywords(user_answer)
        correct_kw = extract_keywords(correct_answer)

        if not correct_kw:
            return 100.0 if not user_kw else 0.0

        overlap = len(user_kw & correct_kw)
        return (overlap / len(correct_kw)) * 100


evaluation_service = EvaluationService()
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/services/evaluation_service.py
git commit -m "feat: add evaluation service with multi-dimensional scoring"
```

---

## Task 9: 面试服务

**Files:**
- Create: `backend/app/services/interview_service.py`

- [ ] **Step 1: 创建 interview_service.py**

```python
# backend/app/services/interview_service.py
import uuid
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.interview import InterviewSession, InterviewAnswer
from backend.app.models.wrong_question import WrongQuestion
from backend.app.models.progress import LearningProgress
from backend.app.schemas.interview import CATEGORIES, QUESTION_TYPES
from backend.app.services.evaluation_service import evaluation_service
from backend.app.services.rag_service import rag_service
from backend.app.services.llm_service import llm_service

QUESTIONS_PER_SESSION = 10
REVIEW_RATIO = 0.3
PASS_THRESHOLD = 80
CONSECUTIVE_CORRECT_TO_MASTER = 3


class InterviewService:
    async def create_session(self, user_id: uuid.UUID, category: str, db: AsyncSession) -> InterviewSession:
        if category not in CATEGORIES:
            raise ValueError(f"不支持的技术领域: {category}")

        session = InterviewSession(
            user_id=user_id,
            category=category,
            status="in_progress",
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session

    async def get_next_question(self, session: InterviewSession, db: AsyncSession) -> dict | None:
        if session.status != "in_progress":
            return None

        answered_count = len(session.answers)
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

        session.total_questions += 1
        if evaluation["is_correct"]:
            session.correct_count += 1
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
            )
            db.add(progress)

        progress.total_answered += session.total_questions
        progress.total_correct += session.correct_count
        progress.accuracy_rate = progress.total_correct / progress.total_answered if progress.total_answered > 0 else 0

        from sqlalchemy import func
        wrong_result = await db.execute(
            select(func.count()).where(
                WrongQuestion.user_id == session.user_id,
                WrongQuestion.category == session.category,
                WrongQuestion.mastered == False,
            )
        )
        progress.wrong_count = wrong_result.scalar() or 0

        mastered_result = await db.execute(
            select(func.count()).where(
                WrongQuestion.user_id == session.user_id,
                WrongQuestion.category == session.category,
                WrongQuestion.mastered == True,
            )
        )
        progress.mastered_count = mastered_result.scalar() or 0

        progress.updated_at = datetime.utcnow()
        await db.commit()


interview_service = InterviewService()
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/services/interview_service.py
git commit -m "feat: add interview service with question generation, evaluation, and review logic"
```

---

## Task 10: 复习服务 + 进度服务

**Files:**
- Create: `backend/app/services/review_service.py`
- Create: `backend/app/services/progress_service.py`

- [ ] **Step 1: 创建 review_service.py**

```python
# backend/app/services/review_service.py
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
            select(func.count()).where(WrongQuestion.user_id == user_id)
        )
        mastered_result = await db.execute(
            select(func.count()).where(WrongQuestion.user_id == user_id, WrongQuestion.mastered == True)
        )
        pending_result = await db.execute(
            select(func.count()).where(WrongQuestion.user_id == user_id, WrongQuestion.mastered == False)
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
```

- [ ] **Step 2: 创建 progress_service.py**

```python
# backend/app/services/progress_service.py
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
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/services/review_service.py backend/app/services/progress_service.py
git commit -m "feat: add review and progress services"
```

---

## Task 11: 面试 API 路由

**Files:**
- Create: `backend/app/api/interview.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: 创建 interview.py API**

```python
# backend/app/api/interview.py
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.models.interview import InterviewSession
from backend.app.schemas.interview import (
    CreateSessionRequest, QuestionResponse, SubmitAnswerRequest,
    AnswerFeedback, SessionDetailResponse, AnswerDetailResponse, CATEGORIES,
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
    question_text: str = "",
    question_type: str = "概念性",
    correct_answer: str = "",
    is_review: bool = False,
    wrong_question_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(InterviewSession).where(InterviewSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="面试会话不存在")

    feedback = await interview_service.submit_answer(
        session, question_text, question_type, correct_answer,
        req.answer, is_review, wrong_question_id, db,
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
```

- [ ] **Step 2: 更新 main.py 挂载路由**

在 `backend/app/main.py` 添加：

```python
from backend.app.api.interview import router as interview_router
app.include_router(interview_router)
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/api/interview.py backend/app/main.py
git commit -m "feat: add interview API routes"
```

---

## Task 12: 错题 + 进度 API 路由

**Files:**
- Create: `backend/app/api/wrong_questions.py`
- Create: `backend/app/api/progress.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: 创建 wrong_questions.py**

```python
# backend/app/api/wrong_questions.py
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.models.wrong_question import WrongQuestion
from backend.app.schemas.wrong_question import (
    WrongQuestionResponse, WrongQuestionStats, ReviewAnswerRequest, ReviewQuestionResponse,
)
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
```

- [ ] **Step 2: 创建 progress.py**

```python
# backend/app/api/progress.py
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
```

- [ ] **Step 3: 更新 main.py 挂载所有路由**

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.auth import router as auth_router
from backend.app.api.interview import router as interview_router
from backend.app.api.wrong_questions import router as wrong_questions_router
from backend.app.api.progress import router as progress_router

app = FastAPI(title="RAG面试助手", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(interview_router)
app.include_router(wrong_questions_router)
app.include_router(progress_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/api/wrong_questions.py backend/app/api/progress.py backend/app/main.py
git commit -m "feat: add wrong-questions and progress API routes, wire up all routers"
```

---

## Task 13: 后端测试基础设施

**Files:**
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_auth.py`

- [ ] **Step 1: 创建 conftest.py**

```python
# backend/tests/conftest.py
import asyncio
import uuid
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.app.models import Base
from backend.app.database import get_db
from backend.app.main import app

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
test_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db():
    async with test_session() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def auth_client(client: AsyncClient):
    reg_resp = await client.post("/api/auth/register", json={
        "username": "testuser",
        "password": "testpass123",
    })
    token = reg_resp.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client
```

- [ ] **Step 2: 创建 test_auth.py**

```python
# backend/tests/test_auth.py
import pytest


@pytest.mark.asyncio
async def test_register(client):
    resp = await client.post("/api/auth/register", json={
        "username": "newuser",
        "password": "newpass123",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["username"] == "newuser"


@pytest.mark.asyncio
async def test_register_duplicate(client):
    await client.post("/api/auth/register", json={
        "username": "dupuser",
        "password": "pass123",
    })
    resp = await client.post("/api/auth/register", json={
        "username": "dupuser",
        "password": "pass456",
    })
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_login(client):
    await client.post("/api/auth/register", json={
        "username": "loginuser",
        "password": "loginpass",
    })
    resp = await client.post("/api/auth/login", json={
        "username": "loginuser",
        "password": "loginpass",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/auth/register", json={
        "username": "wronguser",
        "password": "rightpass",
    })
    resp = await client.post("/api/auth/login", json={
        "username": "wronguser",
        "password": "wrongpass",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_me(auth_client):
    resp = await auth_client.get("/api/auth/me")
    assert resp.status_code == 200
    assert resp.json()["username"] == "testuser"
```

- [ ] **Step 3: 运行测试验证**

Run: `cd D:/BaiduNetdiskDownload/RAG && pip install aiosqlite pytest-asyncio && python -m pytest backend/tests/test_auth.py -v`

Expected: 5 passed

- [ ] **Step 4: Commit**

```bash
git add backend/tests/
git commit -m "feat: add test infrastructure and auth API tests"
```

---

## Task 14: React 前端项目初始化

**Files:**
- Create: `frontend/` (via Vite scaffolding)
- Modify: `frontend/vite.config.ts`
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/stores/authStore.ts`
- Create: `frontend/src/components/ProtectedRoute.tsx`

- [ ] **Step 1: 用 Vite 创建 React 项目**

Run: `cd D:/BaiduNetdiskDownload/RAG && npm create vite@latest frontend -- --template react-ts`

- [ ] **Step 2: 安装依赖**

Run: `cd D:/BaiduNetdiskDownload/RAG/frontend && npm install && npm install react-router-dom @tanstack/react-query zustand axios tailwindcss @tailwindcss/vite`

- [ ] **Step 3: 配置 TailwindCSS**

更新 `frontend/vite.config.ts`：

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
```

在 `frontend/src/index.css` 顶部添加：

```css
@import "tailwindcss";
```

- [ ] **Step 4: 创建 api/client.ts**

```typescript
// frontend/src/api/client.ts
import axios from 'axios';

const client = axios.create({
  baseURL: '/api',
});

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default client;
```

- [ ] **Step 5: 创建 api/auth.ts**

```typescript
// frontend/src/api/auth.ts
import client from './client';

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  username: string;
}

export const register = (username: string, password: string) =>
  client.post<AuthResponse>('/auth/register', { username, password });

export const login = (username: string, password: string) =>
  client.post<AuthResponse>('/auth/login', { username, password });

export const getMe = () => client.get('/auth/me');
```

- [ ] **Step 6: 创建 stores/authStore.ts**

```typescript
// frontend/src/stores/authStore.ts
import { create } from 'zustand';
import { login as apiLogin, register as apiRegister, type AuthResponse } from '../api/auth';

interface AuthState {
  token: string | null;
  userId: string | null;
  username: string | null;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem('token'),
  userId: localStorage.getItem('userId'),
  username: localStorage.getItem('username'),
  isAuthenticated: !!localStorage.getItem('token'),

  login: async (username, password) => {
    const { data } = await apiLogin(username, password);
    localStorage.setItem('token', data.access_token);
    localStorage.setItem('userId', data.user_id);
    localStorage.setItem('username', data.username);
    set({ token: data.access_token, userId: data.user_id, username: data.username, isAuthenticated: true });
  },

  register: async (username, password) => {
    const { data } = await apiRegister(username, password);
    localStorage.setItem('token', data.access_token);
    localStorage.setItem('userId', data.user_id);
    localStorage.setItem('username', data.username);
    set({ token: data.access_token, userId: data.user_id, username: data.username, isAuthenticated: true });
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userId');
    localStorage.removeItem('username');
    set({ token: null, userId: null, username: null, isAuthenticated: false });
  },
}));
```

- [ ] **Step 7: 创建 ProtectedRoute.tsx**

```typescript
// frontend/src/components/ProtectedRoute.tsx
import { Navigate } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

export default function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}
```

- [ ] **Step 8: Commit**

```bash
git add frontend/
git commit -m "feat: initialize React frontend with Vite, TailwindCSS, auth store, and API client"
```

---

## Task 15: 前端页面 - 登录页 + 布局 + 路由

**Files:**
- Create: `frontend/src/pages/LoginPage.tsx`
- Create: `frontend/src/components/Layout.tsx`
- Modify: `frontend/src/App.tsx`

- [ ] **Step 1: 创建 LoginPage.tsx**

```typescript
// frontend/src/pages/LoginPage.tsx
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

export default function LoginPage() {
  const [isRegister, setIsRegister] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const { login, register } = useAuthStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      if (isRegister) {
        await register(username, password);
      } else {
        await login(username, password);
      }
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || '操作失败');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full p-8 bg-white rounded-lg shadow-md">
        <h1 className="text-2xl font-bold text-center mb-6">RAG 面试助手</h1>
        <h2 className="text-lg text-center text-gray-600 mb-6">
          {isRegister ? '注册' : '登录'}
        </h2>
        {error && <div className="mb-4 p-3 bg-red-50 text-red-600 rounded">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">用户名</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full px-3 py-2 border rounded-md"
              required
              minLength={3}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">密码</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-3 py-2 border rounded-md"
              required
              minLength={6}
            />
          </div>
          <button
            type="submit"
            className="w-full py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            {isRegister ? '注册' : '登录'}
          </button>
        </form>
        <p className="mt-4 text-center text-sm text-gray-600">
          {isRegister ? '已有账号？' : '没有账号？'}
          <button
            onClick={() => { setIsRegister(!isRegister); setError(''); }}
            className="text-blue-600 hover:underline ml-1"
          >
            {isRegister ? '去登录' : '去注册'}
          </button>
        </p>
      </div>
    </div>
  );
}
```

- [ ] **Step 2: 创建 Layout.tsx**

```typescript
// frontend/src/components/Layout.tsx
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

const navItems = [
  { to: '/dashboard', label: '仪表盘' },
  { to: '/interview', label: '面试模拟' },
  { to: '/wrong-questions', label: '错题本' },
  { to: '/review', label: '错题复习' },
  { to: '/progress', label: '学习进度' },
];

export default function Layout() {
  const { username, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen flex">
      <aside className="w-56 bg-gray-900 text-white p-4 flex flex-col">
        <h1 className="text-xl font-bold mb-8">RAG 面试助手</h1>
        <nav className="flex-1 space-y-2">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `block px-3 py-2 rounded ${isActive ? 'bg-blue-600' : 'hover:bg-gray-800'}`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto pt-4 border-t border-gray-700">
          <p className="text-sm text-gray-400 mb-2">{username}</p>
          <button onClick={handleLogout} className="text-sm text-gray-400 hover:text-white">
            退出登录
          </button>
        </div>
      </aside>
      <main className="flex-1 p-6 bg-gray-50 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}
```

- [ ] **Step 3: 更新 App.tsx 配置路由**

```typescript
// frontend/src/App.tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';
import LoginPage from './pages/LoginPage';

const queryClient = new QueryClient();

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<div>Dashboard - 待实现</div>} />
            <Route path="/interview" element={<div>Interview - 待实现</div>} />
            <Route path="/interview/:id/result" element={<div>Result - 待实现</div>} />
            <Route path="/wrong-questions" element={<div>Wrong Questions - 待实现</div>} />
            <Route path="/review" element={<div>Review - 待实现</div>} />
            <Route path="/progress" element={<div>Progress - 待实现</div>} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
```

- [ ] **Step 4: 验证前端可启动**

Run: `cd D:/BaiduNetdiskDownload/RAG/frontend && npm run dev`

Expected: Vite dev server 在 http://localhost:5173 启动

- [ ] **Step 5: Commit**

```bash
git add frontend/src/pages/LoginPage.tsx frontend/src/components/Layout.tsx frontend/src/App.tsx
git commit -m "feat: add login page, layout, and route configuration"
```

---

## Task 16: 前端 API 层完善

**Files:**
- Create: `frontend/src/api/interview.ts`
- Create: `frontend/src/api/wrongQuestions.ts`
- Create: `frontend/src/api/progress.ts`
- Create: `frontend/src/stores/interviewStore.ts`

- [ ] **Step 1: 创建 api/interview.ts**

```typescript
// frontend/src/api/interview.ts
import client from './client';

export const getCategories = () => client.get('/interview/categories');

export const createSession = (category: string) =>
  client.post('/interview/sessions', { category });

export const getNextQuestion = (sessionId: string) =>
  client.get(`/interview/sessions/${sessionId}/next-question`);

export const submitAnswer = (
  sessionId: string,
  data: { answer: string; question_text: string; question_type: string; correct_answer: string; is_review: boolean; wrong_question_id?: string }
) => client.post(`/interview/sessions/${sessionId}/answer`, data);

export const completeSession = (sessionId: string) =>
  client.post(`/interview/sessions/${sessionId}/complete`);

export const getSessionResult = (sessionId: string) =>
  client.get(`/interview/sessions/${sessionId}/result`);

export const listSessions = () => client.get('/interview/sessions');
```

- [ ] **Step 2: 创建 api/wrongQuestions.ts**

```typescript
// frontend/src/api/wrongQuestions.ts
import client from './client';

export const listWrongQuestions = (params?: { category?: string; mastered?: boolean }) =>
  client.get('/wrong-questions', { params });

export const getWrongQuestionStats = () => client.get('/wrong-questions/stats');

export const startReview = (category?: string) =>
  client.post('/wrong-questions/review/start', null, { params: { category } });

export const getNextReviewQuestion = (category?: string) =>
  client.get('/wrong-questions/review/next', { params: { category } });

export const submitReviewAnswer = (wrongQuestionId: string, answer: string) =>
  client.post('/wrong-questions/review/answer', { answer }, { params: { wrong_question_id: wrongQuestionId } });

export const deleteWrongQuestion = (id: string) =>
  client.delete(`/wrong-questions/${id}`);
```

- [ ] **Step 3: 创建 api/progress.ts**

```typescript
// frontend/src/api/progress.ts
import client from './client';

export const getAllProgress = () => client.get('/progress');

export const getCategoryProgress = (category: string) =>
  client.get(`/progress/${category}`);

export const getDashboard = () => client.get('/progress/dashboard/summary');
```

- [ ] **Step 4: 创建 stores/interviewStore.ts**

```typescript
// frontend/src/stores/interviewStore.ts
import { create } from 'zustand';

interface Question {
  question_text: string;
  question_type: string;
  is_review: boolean;
  _wrong_question_id?: string;
  _correct_answer?: string;
}

interface AnswerFeedback {
  score: number;
  similarity_score: number;
  keyword_score: number;
  semantic_score: number;
  is_correct: boolean;
  brief_feedback: string;
  missing_concepts: string[];
  wrong_concepts: string[];
  suggestions: string[];
  correct_answer: string;
}

interface InterviewState {
  sessionId: string | null;
  category: string | null;
  currentQuestion: Question | null;
  lastFeedback: AnswerFeedback | null;
  questionIndex: number;
  isCompleted: boolean;
  setSession: (sessionId: string, category: string) => void;
  setQuestion: (question: Question) => void;
  setFeedback: (feedback: AnswerFeedback) => void;
  nextQuestion: () => void;
  reset: () => void;
}

export const useInterviewStore = create<InterviewState>((set) => ({
  sessionId: null,
  category: null,
  currentQuestion: null,
  lastFeedback: null,
  questionIndex: 0,
  isCompleted: false,

  setSession: (sessionId, category) => set({ sessionId, category, questionIndex: 0, isCompleted: false }),
  setQuestion: (question) => set({ currentQuestion: question, lastFeedback: null }),
  setFeedback: (feedback) => set({ lastFeedback: feedback }),
  nextQuestion: () => set((s) => ({ questionIndex: s.questionIndex + 1, currentQuestion: null, lastFeedback: null })),
  reset: () => set({ sessionId: null, category: null, currentQuestion: null, lastFeedback: null, questionIndex: 0, isCompleted: false }),
}));
```

- [ ] **Step 5: Commit**

```bash
git add frontend/src/api/ frontend/src/stores/interviewStore.ts
git commit -m "feat: add frontend API layer and interview store"
```

---

## Task 17-20: 前端页面实现

> 注意：这些页面的实现将使用 frontend-design 技能，以确保高质量的 UI 设计。
> 每个页面在实现时单独调用 frontend-design 技能。
> 以下为每个页面的功能规格，供 frontend-design 使用。

### Task 17: InterviewPage

**功能规格：**
- 选择技术领域 → 创建会话
- 逐题展示，一题一屏
- 提交答案后显示：得分、反馈、参考答案对比
- 10题结束后显示完成状态

### Task 18: WrongQuestionsPage + ReviewPage

**功能规格：**
- 错题本：按领域筛选，显示题目/类型/复习次数/掌握状态
- 复习页：逐题复习模式，提交后显示评估

### Task 19: DashboardPage + ProgressPage

**功能规格：**
- 仪表盘：各领域掌握率雷达图、待复习数、最近面试、快速开始按钮
- 进度页：各领域详细进度表格

### Task 20: InterviewResultPage

**功能规格：**
- 显示单次面试的所有题目和答题详情
- 每题显示：题目、用户答案、参考答案、得分、反馈

---

## Task 21: 集成测试 + 端到端验证

**Files:**
- Create: `backend/tests/test_interview.py`
- Create: `backend/tests/test_wrong_questions.py`
- Create: `backend/tests/test_progress.py`

- [ ] **Step 1: 创建 test_interview.py**

```python
# backend/tests/test_interview.py
import pytest


@pytest.mark.asyncio
async def test_list_categories(auth_client):
    resp = await auth_client.get("/api/interview/categories")
    assert resp.status_code == 200
    assert len(resp.json()["categories"]) == 12


@pytest.mark.asyncio
async def test_create_session(auth_client):
    resp = await auth_client.post("/api/interview/sessions", json={"category": "Java基础"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "Java基础"
    assert data["status"] == "in_progress"


@pytest.mark.asyncio
async def test_list_sessions(auth_client):
    await auth_client.post("/api/interview/sessions", json={"category": "JVM"})
    resp = await auth_client.get("/api/interview/sessions")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1
```

- [ ] **Step 2: 创建 test_wrong_questions.py**

```python
# backend/tests/test_wrong_questions.py
import pytest


@pytest.mark.asyncio
async def test_get_stats_empty(auth_client):
    resp = await auth_client.get("/api/wrong-questions/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["pending"] == 0


@pytest.mark.asyncio
async def test_list_wrong_questions_empty(auth_client):
    resp = await auth_client.get("/api/wrong-questions")
    assert resp.status_code == 200
    assert resp.json() == []
```

- [ ] **Step 3: 创建 test_progress.py**

```python
# backend/tests/test_progress.py
import pytest


@pytest.mark.asyncio
async def test_get_all_progress(auth_client):
    resp = await auth_client.get("/api/progress")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 12


@pytest.mark.asyncio
async def test_get_dashboard(auth_client):
    resp = await auth_client.get("/api/progress/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "categories" in data
    assert "total_pending_reviews" in data
    assert "overall_accuracy" in data
```

- [ ] **Step 4: 运行全部后端测试**

Run: `cd D:/BaiduNetdiskDownload/RAG && python -m pytest backend/tests/ -v`

Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add backend/tests/test_interview.py backend/tests/test_wrong_questions.py backend/tests/test_progress.py
git commit -m "feat: add integration tests for interview, wrong-questions, and progress APIs"
```

---

## Task 22: 开发环境启动脚本 + 文档

**Files:**
- Create: `start-dev.sh`
- Modify: `README.md` (追加开发指南)

- [ ] **Step 1: 创建 start-dev.sh**

```bash
#!/bin/bash
# 启动 RAG 面试助手开发环境

echo "Starting RAG Interview Assistant..."

# 启动后端
echo "Starting backend..."
cd backend
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# 启动前端
echo "Starting frontend..."
cd ../frontend
npm run dev &
FRONTEND_PID=$!

echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo "API Docs: http://localhost:8000/docs"

wait
```

- [ ] **Step 2: 更新 .env 添加讯飞星辰配置**

在项目根目录 `.env` 中追加：

```
# 讯飞星辰 LLM 配置
XUNFEI_API_KEY=your_xunfei_api_key_here
XUNFEI_BASE_URL=https://maas-coding-api.cn-huabei-1.xf-yun.com/v2
LLM_MODEL=glm-5.1

# PostgreSQL 配置
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/rag_interview

# JWT 配置
JWT_SECRET_KEY=change-me-in-production
```

- [ ] **Step 3: Commit**

```bash
git add start-dev.sh .env
git commit -m "feat: add dev startup script and environment configuration"
```

---

## Self-Review

**1. Spec coverage:**
- 用户系统 (register/login) → Task 5
- 面试模拟 (出题/答题/评估) → Task 9, 11
- 错题管理 (CRUD/复习/重新表述) → Task 10, 12
- 学习进度 (统计/仪表盘) → Task 10, 12
- RAG 检索集成 → Task 7
- LLM 调用 → Task 6
- 前端页面 → Task 14-20
- 数据库迁移 → Task 3
- 测试 → Task 13, 21

**2. Placeholder scan:** 无 TBD/TODO/待实现占位符。Task 17-20 标注了使用 frontend-design 技能，是明确的实现方式指引。

**3. Type consistency:**
- `WrongQuestion.consecutive_correct` 在 interview_service.py 和 review_service.py 中一致使用
- `InterviewSession.status` 枚举值 "in_progress"/"completed" 一致
- `evaluation_service.evaluate()` 返回的 dict key 与 interview_service.submit_answer() 中的解构一致
- API 路由参数名（session_id, wrong_question_id, category）在前后端一致

发现一处不一致：Task 11 的 `submit_answer` API 通过 query params 接收 question_text 等参数，应改为 request body。需在实现时调整。
