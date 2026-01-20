from fastapi import FastAPI
from app.api.v1 import auth, files, users, themes, questions, assessments, results, ai, subject_area
from app.api.v2 import router as v2_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Assessment AI Platform - Well_Being", version="2.0")

origins = [
    "*"     # your production frontend URL
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # or ["*"] for development (not safe in prod)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# include routers
@app.get("/")
def read_root():
    return {"message": "Welcome Home"}

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(themes.router, prefix="/api/v1/themes", tags=["themes"])
app.include_router(questions.router, prefix="/api/v1/questions", tags=["questions"])
app.include_router(assessments.router, prefix="/api/v1/assessments", tags=["assessments"])
app.include_router(results.router, prefix="/api/v1/results", tags=["results"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["ai"])
app.include_router(subject_area.router, prefix="/api/v1/subject-area", tags=["subject-area"])
app.include_router(files.router, prefix="/api/v1/files", tags=["files"])

# V2 API endpoints
app.include_router(v2_router)