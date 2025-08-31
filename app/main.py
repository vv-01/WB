from fastapi import FastAPI
from app.api.v1 import auth, users, themes, questions, assessments, results, ai, subject_area

app = FastAPI(title="Assessment AI Platform", version="1.0")

# include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(themes.router, prefix="/api/v1/themes", tags=["themes"])
app.include_router(questions.router, prefix="/api/v1/questions", tags=["questions"])
app.include_router(assessments.router, prefix="/api/v1/assessments", tags=["assessments"])
app.include_router(results.router, prefix="/api/v1/results", tags=["results"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["ai"])
app.include_router(subject_area.router, prefix="/api/v1/subject-area", tags=["subject-area"])