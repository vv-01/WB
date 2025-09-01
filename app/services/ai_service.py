import json
import re

from requests import Session
from app.core import ollama_client
from app.crud import assessment as crud

def extract_json_block(text: str) -> str:
    """
    Extracts the JSON content from a markdown-wrapped code block like ```json ... ```.
    If no code block is found, returns the raw text.
    """
    match = re.search(r"```json\s*([\s\S]+?)```", text)
    if match:
        return match.group(1).strip()
    return text.strip()

async def generate_ai_summary(assessment_id: int, db: Session):
    context = await crud.get_assessment_context(db, assessment_id)

    prompt = f"""
    You are an expert educational psychologist.

    Analyze the student's psychological assessment across themes and modules. Provide:
    - A concise **summary** of their strengths and improvement areas.
    - 2-3 specific, actionable **recommendations**.

    Output valid raw JSON only. Do NOT use markdown formatting or explanations.

    Format:
    {{
      "summary": "...",
      "recommendations": [
        "Recommendation 1",
        "Recommendation 2"
      ]
    }}

    Assessment Data:
    {json.dumps(context)}
    """

    print("AI Prompt:", prompt)
    raw_response = await ollama_client.call_ollama(prompt)
    cleaned_response = extract_json_block(raw_response)
    return cleaned_response



# async def generate_ai_summary(answers, subject_results):
#     prompt = f"""
# You are an expert educational psychologist.

# Analyze the student's subject results and return a pure JSON response in this exact structure — no extra text, no markdown, no explanation:

# {{
#   "summary": "Summary goes here",
#   "recommendations": [
#     "Recommendation 1",
#     "Recommendation 2"
#   ]
# }}

# Data:
# Subject Results: {subject_results}

# Make sure the JSON is valid and directly parsable.
# """

#     print("AI Prompt:", prompt)
#     response = await ollama_client.call_ollama(prompt)
#     return response


async def generate_summary(assessment_id: int, subject_results):
    """
    Calls Ollama to generate a real summary from subject results.
    """
    prompt = f"Generate a concise well-being assessment summary for assessment {assessment_id}.\n\n"
    for r in subject_results:
        prompt += f"Subject {r.subject_id}: Raw Score={r.raw_score}, Normalized={r.normalized_score}\n"
    response = await ollama_client.call_ollama(prompt)
    return response
    # try:
    #     response = requests.post(
    #         settings.OLLAMA_BASE_URL,
    #         json={
    #             "model": "llama2",   # or whichever model you’ve pulled
    #             "prompt": prompt,
    #             "stream": False
    #         }
    #     )
    #     response.raise_for_status()
    #     data = response.json()
    #     return data.get("response", "No AI summary generated.")
    # except Exception as e:
    #     print(f"[AI ERROR] {e}")
    #     return "AI summary generation failed."

    # def generate_summary(assessment_id: int, subject_results):
#     """
#     Stub function — later connect to Ollama/OpenAI.
#     Currently just generates fake summary text.
#     """
#     text = "AI Summary for Assessment {}:\n".format(assessment_id)
#     for r in subject_results:
#         text += f"- Subject {r.subject_id}: normalized={r.normalized_score}\n"
#     return text