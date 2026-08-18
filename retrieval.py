from embeddings import get_embedding
from vector_store import query_chunks


async def retrieve_relevant_chunks(doc_id: int, question: str, top_k: int = 4) -> list[str]:

    question_embedding = await get_embedding(question, task="search_query")
    chunks = query_chunks(doc_id, question_embedding, top_k)

    return chunks