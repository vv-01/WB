import json
import httpx
import os
from langchain_ollama import ChatOllama
import requests
from app.core.config import settings

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/api/generate")

async def call_ollama(prompt, model="llama3.1"):
    timeout = httpx.Timeout(60.0)
    payload = {"model": model, "prompt": prompt, "stream": True}
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream("POST", OLLAMA_BASE_URL, json=payload) as response:
            response.raise_for_status()
            full_text = ""
            async for line in response.aiter_lines():
                try:
                    data = json.loads(line)
                    if "response" in data:
                        full_text += data["response"]
                except json.JSONDecodeError as e:
                    print("Streaming JSON decode error:", e)
            return full_text

async def chat_ollama(prompt, model="llama3.1"):
    llm = ChatOllama(model=model)
    response = await llm.ainvoke(prompt)
    return response.content

async def call_ollama_streaming(prompt, model="llama3.1"):
    llm = ChatOllama(model=model, stream=True)

    async for chunk in llm.astream(prompt):
        print(chunk.content, end="")  # Or yield/save as needed
