from app.core import ollama_client

async def generate_ai_summary(subject_results, answers):
    prompt = f"""
    Analyze these results:
    Subject Results: {subject_results}
    Answers: {answers}

    Provide a psychological insight summary with strengths, improvement areas, and reframing suggestions.
    """
    response = await ollama_client.call_ollama(prompt)
    return response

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