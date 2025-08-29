from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.schemas import JournalIn, JournalOut, AnalysisOut
from app.db import get_session
from app.models import Journal, Analysis, User
from app.ai import sentiment, summarise, embeddings

router = APIRouter(prefix="/journals", tags=["journals"])


@router.post("/", response_model=JournalOut)
def create_journal(payload: JournalIn, session: Session = Depends(get_session)):
    # Validate user
    user = session.get(User, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Create journal entry
    journal = Journal(user_id=payload.user_id, content=payload.content)
    session.add(journal)
    session.commit()
    session.refresh(journal)

    # Generate embedding (optional, quick)
    try:
        emb = embeddings.embed_text(payload.content)
        journal.embedding = emb
        session.add(journal)
        session.commit()
        session.refresh(journal)
    except Exception:
        # Embedding failures shouldn't block PoC - keep moving
        pass

    # Run sentiment analysis
    try:
        sent_label, sent_score = sentiment.analyze(payload.content)
    except Exception as e:
        sent_label, sent_score = None, None

    # Run summarization and reframe via Ollama
    try:
        summary = summarise.summarize_text(payload.content)
    except Exception as e:
        summary = f"Error summarizing: {e}"

    try:
        reframe = summarise.reframe_text(payload.content)
    except Exception as e:
        reframe = f"Error reframing: {e}"

    # Save analysis
    analysis = Analysis(
        journal_id=journal.id,
        sentiment=sent_label,
        sentiment_score=sent_score,
        summary=summary,
        reframe=reframe,
    )
    session.add(analysis)
    session.commit()
    session.refresh(analysis)

    # Prepare response
    out = JournalOut(
        id=journal.id,
        user_id=journal.user_id,
        content=journal.content,
        created_at=journal.created_at,
        analysis=AnalysisOut(
            sentiment=analysis.sentiment,
            sentiment_score=analysis.sentiment_score,
            summary=analysis.summary,
            reframe=analysis.reframe,
        ),
    )
    return out
