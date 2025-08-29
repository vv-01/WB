from fastapi import FastAPI
from app.db import init_db
from app.routers import chekins, journals, dashboard, questionnaires

from dotenv import load_dotenv
load_dotenv()

def create_app():
    app = FastAPI(title="Wellbeing PoC (SQLite + Ollama)")
    init_db()

    app.include_router(chekins.router)
    app.include_router(journals.router)
    app.include_router(dashboard.router)
    app.include_router(questionnaires.router)

    return app


app = create_app()
