import json
import os
from typing import List
from fastapi import UploadFile
from sqlalchemy.orm import Session
from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionUpdate
import chromadb
from pypdf import PdfReader
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain_community.llms import Ollama
UPLOAD_DIR = "uploads"
CHROMA_DB_DIR = "db"
COLLECTION_NAME = "pdf_collection"

def get_questions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Question).offset(skip).limit(limit).all()

def get_question(db: Session, question_id: int):
    return db.query(Question).filter(Question.question_id == question_id).first()

def create_question(db: Session, question: QuestionCreate):
    db_q = Question(**question.dict())
    db.add(db_q)
    db.commit()
    db.refresh(db_q)
    return db_q

# def create_questions(db: Session, questions: List[QuestionCreate]):
#     db_qs = [Question(**q.dict()) for q in questions]
#     db.add_all(db_qs)
#     db.commit()
#     for q in db_qs:
#         db.refresh(q)  # refresh each object to get auto-generated fields like ID
#     return db_qs

def create_questions(db: Session, questions: List[dict]):
    db_qs = [Question(**q) for q in questions]
    db.add_all(db_qs)
    db.commit()
    for q in db_qs:
        db.refresh(q)
    return db_qs

def update_question(db: Session, question_id: int, question_update: QuestionUpdate):
    db_q = get_question(db, question_id)
    if not db_q:
        return None
    update_data = question_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_q, key, value)
    db.commit()
    db.refresh(db_q)
    return db_q

def delete_question(db: Session, question_id: int):
    db_q = get_question(db, question_id)
    if not db_q:
        return None
    db.delete(db_q)
    db.commit()
    return db_q

def load_pdf_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def split_text(text):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    return splitter.split_text(text)

def add_pdf_to_vectorstore(chunks, source_name):
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    
    metadatas = [{"source": source_name} for _ in chunks]

    persist_directory = os.path.join(CHROMA_DB_DIR, source_name)
    os.makedirs(persist_directory, exist_ok=True)

    vectordb = None
    if os.path.exists(CHROMA_DB_DIR):
        vectordb = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings,
            collection_name=COLLECTION_NAME
        )
        vectordb.add_texts(texts=chunks, metadatas=metadatas)
    else:
        vectordb = Chroma.from_texts(
            texts=chunks,
            embedding=embeddings,
            persist_directory=persist_directory,
            collection_name=COLLECTION_NAME,
            metadatas=metadatas
        )

    vectordb.persist()
    return vectordb


async def save_uploaded_file(file: UploadFile) -> str:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    pdf_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(pdf_path, "wb") as f:
        f.write(await file.read())
    return file.filename

def load_vectorstore(source_name):
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

    persist_directory = os.path.join(CHROMA_DB_DIR, source_name)

    if not os.path.exists(os.path.join(persist_directory, "chroma.sqlite3")):
        # raise FileNotFoundError(f"No vector store found for '{source_name}'.")
        print("No vector store found.")
        return ""

    vectordb = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME
    )
    return vectordb
def build_qa_chain(vectordb):
    retriever = vectordb.as_retriever()
    llm = Ollama(model="llama3.1")  # you can change to llama3 if preferred
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=False
    )
    return qa_chain

async def process_pdf_chunks(filename: str):
    pdf_path = os.path.join(UPLOAD_DIR, filename)
    text = load_pdf_text(pdf_path)
    chunks = split_text(text)
    add_pdf_to_vectorstore(chunks, source_name=filename)

async def generate_questions_from_file(filename: str, subject_id: int, subject_name: str, number_of_questions: int):
    vectordb = load_vectorstore(source_name=filename)
    if not vectordb:
        raise Exception("No vectorstore found for file")

    qa_chain = build_qa_chain(vectordb)
    prompt = build_question_generation_prompt(subject_name, number_of_questions)

    response = qa_chain.run(prompt)

    try:
        json_start = response.find("[")
        json_end = response.rfind("]") + 1
        parsed = json.loads(response[json_start:json_end])
    except Exception as e:
        raise Exception("Model response was not valid JSON") from e

    # Convert to your DB format
    formatted_questions = [
        {
            "subject_id": subject_id,
            "text": q["question"],
            "weight": 1,
            "scale_min": 1,
            "scale_max": 5,
            "is_active": True
        }
        for q in parsed
    ]

    return formatted_questions
def build_question_generation_prompt(subject_name: str, number_of_questions: int) -> str:
    return f"""
You are an expert in {subject_name}. Based on the textbook content provided (PDF), generate {number_of_questions} analytical questions that user can answer in the scale of 1 to 5.

IMPORTANT:
- Only return a valid JSON array starting with `[` and ending with `]`.
- Format: 
[
  {{
    "question": "What is comprehensive analysis?",
  }}
]
""".strip()
