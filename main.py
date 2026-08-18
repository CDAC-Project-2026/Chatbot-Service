from fastapi import FastAPI, Depends, Header
from dotenv import load_dotenv
import os
from embeddings import get_embedding
from extraction import fetch_and_extract
from ingestion import ingest_material_if_needed
from retrieval import retrieve_relevant_chunks
from vector_store import collection

#it's importtant that load_env() is written BEFORE import auth statement...
load_dotenv()

from auth import get_current_student_email
from materials import get_material

JAVA_BACKEND_URL = os.getenv("JAVA_BACKEND_URL")


app = FastAPI(title="Chatbot service")

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel
from generation import generate_answer

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    course_id: int
    doc_id: int
    question: str

@app.post("/chat")
async def chat(
    request: ChatRequest,
    authorization: str = Header(None),
    email: str = Depends(get_current_student_email),
):
    token = authorization[len("Bearer "):]
    material = await get_material(request.course_id, request.doc_id, token)
    text = await fetch_and_extract(material["docUrl"],material["docTitle"], JAVA_BACKEND_URL, token)

    await ingest_material_if_needed(request.doc_id, request.course_id, text)

    chunks, distances = await retrieve_relevant_chunks(request.doc_id, request.question)

    if not chunks:
        return {
            "question": request.question,
            "answer": "I don't have enough information in this material to answer that question.",
        }

    answer = generate_answer(request.question, chunks)

    return {
        "question": request.question,
        "answer": answer,
        "material": material["docTitle"],
    }


@app.get("/debug/collection-info")
def collection_info():
    return {
        "count": collection.count(),
        "metadata": collection.metadata,
    }


@app.get("/debug/extracted-text/{course_id}/{doc_id}")
async def debug_extracted_text(course_id: int, doc_id: int, authorization: str = Header(None), email: str = Depends(get_current_student_email)):
    token = authorization[len("Bearer "):]
    material = await get_material(course_id, doc_id, token)
    text = await fetch_and_extract(material["docUrl"],material["docTitle"], JAVA_BACKEND_URL, token)
    return {"length": len(text), "full_text": text}


@app.get("/debug/all-chunks/{doc_id}")
def debug_all_chunks(doc_id: int):
    results = collection.get(where={"doc_id": doc_id})
    return {
        "count": len(results["ids"]),
        "chunks": results["documents"]
    }


@app.delete("/debug/material/{doc_id}")
def debug_delete_material(doc_id: int):
    collection.delete(where={"doc_id": doc_id})
    return {"status": "deleted", "doc_id": doc_id}