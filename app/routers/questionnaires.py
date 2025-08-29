from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.db import get_session
from app.models import Analysis, Questionnaire, Question, Answer
from app.schemas import BulkAnswerIn, QuestionnaireIn, QuestionnaireOut, AnswerIn, AnswerOut
from app.ai import sentiment, summarise

router = APIRouter(prefix="/questionnaires", tags=["Questionnaires"])


@router.post("/", response_model=QuestionnaireOut)
def create_questionnaire(data: QuestionnaireIn, session: Session = Depends(get_session)):
    questionnaire = Questionnaire(title=data.title, description=data.description)
    session.add(questionnaire)
    session.commit()
    session.refresh(questionnaire)

    for q in data.questions:
        question = Question(questionnaire_id=questionnaire.id, text=q.text, type=q.type)
        session.add(question)
    session.commit()
    session.refresh(questionnaire)
    return questionnaire


@router.get("/", response_model=list[QuestionnaireOut])
def list_questionnaires(session: Session = Depends(get_session)):
    return session.exec(select(Questionnaire)).all()


@router.post("/answers/", response_model=AnswerOut)
def submit_answer(data: AnswerIn, session: Session = Depends(get_session)):
    # Create base answer
    answer = Answer(**data.dict())

    # AI Analysis (only for text or scale responses)
    if data.response and len(data.response) > 1:
        try:
            sent = sentiment.analyze_sentiment(data.response)
            answer.sentiment_label = sent["label"]
            answer.sentiment_score = sent["score"]
        except Exception as e:
            print(f"Sentiment failed: {e}")

        try:
            answer.summary = summarise.summarize_text(data.response)
        except Exception as e:
            print(f"Summarize failed: {e}")

    session.add(answer)
    session.commit()
    session.refresh(answer)
    return answer

# @router.post("/answers/bulk/", response_model=list[AnswerOut])
# def submit_bulk_answers(data: BulkAnswerIn, session: Session = Depends(get_session)):
#     saved_answers = []

#     for ans in data.answers:
#         answer = Answer(
#             user_id=data.user_id,
#             question_id=ans.question_id,
#             response=ans.response
#         )

#         # ---------- NUMERIC ANALYSIS ----------
#         try:
#             if ans.question_id == 1:  # Stress scale (1–10)
#                 score = int(ans.response)
#                 if score <= 3:
#                     answer.sentiment_label = "LOW_STRESS"
#                     answer.summary = (
#                         f"The user reported a stress level of {score}/10, "
#                         f"which indicates low stress and relatively calm state."
#                     )
#                 elif score <= 6:
#                     answer.sentiment_label = "MEDIUM_STRESS"
#                     answer.summary = (
#                         f"The user reported a stress level of {score}/10, "
#                         f"suggesting a moderate stress level that may need monitoring."
#                     )
#                 else:
#                     answer.sentiment_label = "HIGH_STRESS"
#                     answer.summary = (
#                         f"The user reported a stress level of {score}/10, "
#                         f"indicating high stress which could negatively affect wellbeing."
#                     )
#                 answer.sentiment_score = float(score) / 10.0

#             elif ans.question_id == 2:  # Sleep hours
#                 hours = int(ans.response)
#                 if hours < 5:
#                     answer.sentiment_label = "POOR_SLEEP"
#                     answer.summary = (
#                         f"The user slept {hours} hours, which is below the healthy threshold. "
#                         f"This may lead to fatigue, reduced focus, and mood instability."
#                     )
#                 elif hours <= 7:
#                     answer.sentiment_label = "ADEQUATE_SLEEP"
#                     answer.summary = (
#                         f"The user slept {hours} hours, which is within the acceptable range. "
#                         f"Sleep quality appears sufficient but could still be optimized."
#                     )
#                 else:
#                     answer.sentiment_label = "EXCELLENT_SLEEP"
#                     answer.summary = (
#                         f"The user slept {hours} hours, which is optimal. "
#                         f"This level of rest supports energy, recovery, and positive mood."
#                     )
#                 answer.sentiment_score = float(hours) / 10.0

#         except ValueError:
#             # If not numeric, skip numeric categorization
#             pass

#         # ---------- TEXT ANALYSIS ----------
#         if ans.response and not ans.response.strip().isdigit():
#             try:
#                 sent = sentiment.analyze_sentiment(ans.response)
#                 answer.sentiment_label = sent["label"]
#                 answer.sentiment_score = sent["score"]
#             except Exception as e:
#                 print(f"[AI] Sentiment failed: {e}")

#             try:
#                 answer.summary = summarise.summarize_text(ans.response)
#             except Exception as e:
#                 print(f"[AI] Summarize failed: {e}")

#             try:
#                 print(f"[AI] Reframing answer for question {ans.response}")
#                 answer.reframe = summarise.reframe_text(ans.response)
#             except Exception as e:
#                 print(f"[AI] Reframe failed: {e}")


#         session.add(answer)
#         session.commit()
#         session.refresh(answer)
#         saved_answers.append(answer)

#     return saved_answers

@router.post("/answers/bulk/", response_model=list[AnswerOut])
def submit_bulk_answers(data: BulkAnswerIn, session: Session = Depends(get_session)):
    saved_answers = []

    for ans in data.answers:
        answer = Answer(
            user_id=data.user_id,
            question_id=ans.question_id,
            response=ans.response
        )

        summary = None
        sentiment_label = None
        sentiment_score = None
        reframe = None

        # ---------- NUMERIC ANALYSIS ----------
        try:
            if ans.question_id == 1:  # Stress scale (1–10)
                score = int(ans.response)
                if score <= 3:
                    sentiment_label = "LOW_STRESS"
                    summary = f"The user reported a stress level of {score}/10, which indicates low stress and relatively calm state."
                elif score <= 6:
                    sentiment_label = "MEDIUM_STRESS"
                    summary = f"The user reported a stress level of {score}/10, suggesting a moderate stress level that may need monitoring."
                else:
                    sentiment_label = "HIGH_STRESS"
                    summary = f"The user reported a stress level of {score}/10, indicating high stress which could negatively affect wellbeing."
                sentiment_score = float(score) / 10.0

            elif ans.question_id == 2:  # Sleep hours
                hours = int(ans.response)
                if hours < 5:
                    sentiment_label = "POOR_SLEEP"
                    summary = f"The user slept {hours} hours, which is below the healthy threshold. This may lead to fatigue, reduced focus, and mood instability."
                elif hours <= 7:
                    sentiment_label = "ADEQUATE_SLEEP"
                    summary = f"The user slept {hours} hours, which is within the acceptable range. Sleep quality appears sufficient but could still be optimized."
                else:
                    sentiment_label = "EXCELLENT_SLEEP"
                    summary = f"The user slept {hours} hours, which is optimal. This level of rest supports energy, recovery, and positive mood."
                sentiment_score = float(hours) / 10.0

        except ValueError:
            pass

        # ---------- TEXT ANALYSIS ----------
        if ans.response and not ans.response.strip().isdigit():
            try:
                sent = sentiment.analyze_sentiment(ans.response)
                sentiment_label = sent["label"]
                sentiment_score = sent["score"]
            except Exception as e:
                print(f"[AI] Sentiment failed: {e}")

            try:
                summary = summarise.summarize_text(ans.response)
            except Exception as e:
                print(f"[AI] Summarize failed: {e}")

            try:
                print(f"[AI] Reframing answer for question {ans.response}")
                reframe = summarise.reframe_text(ans.response)
            except Exception as e:
                print(f"[AI] Reframe failed: {e}")

        # Assign to Answer (if you want to also store this in the Answer table)
        answer.sentiment_label = sentiment_label
        answer.sentiment_score = sentiment_score
        answer.summary = summary

        # Save Answer
        session.add(answer)
        session.commit()
        session.refresh(answer)

        saved_answers.append(answer)

    return saved_answers
