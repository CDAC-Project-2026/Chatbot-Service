import httpx
import os
from google import genai
from dotenv import load_dotenv


load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
EMBEDDING_MODEL = "gemini-embedding-001"

TASK_TYPE_MAP = {
    "search_document": "RETRIEVAL_DOCUMENT",
    "search_query": "RETRIEVAL_QUERY",
}

async def get_embedding(text: str, task: str = "search_document") -> list[float]:

    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config={"task_type": TASK_TYPE_MAP[task]},
    )
    return result.embeddings[0].values