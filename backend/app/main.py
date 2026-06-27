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
