from chunking import chunk_text
from embeddings import get_embedding
from vector_store import is_ingested, store_chunks


async def ingest_material_if_needed(doc_id: int, course_id: int, text: str):

    if is_ingested(doc_id):
        return

    chunks = chunk_text(text)

    embeddings = []
    for chunk in chunks:
        embedding = await get_embedding(chunk)
        embeddings.append(embedding)

    store_chunks(doc_id, course_id, chunks, embeddings)