import chromadb

client = chromadb.PersistentClient(path="./chroma_data")
collection = client.get_or_create_collection(name="study_materials",metadata={"hnsw:space":"cosine"})


def is_ingested(doc_id: int) -> bool:
    existing = collection.get(where={"doc_id": doc_id}, limit=1)
    return len(existing["ids"]) > 0


def store_chunks(doc_id: int, course_id: int, chunks: list[str], embeddings: list[list[float]]):

    ids = [f"{doc_id}-{i}" for i in range(len(chunks))]
    metadatas = [{"doc_id": doc_id, "course_id": course_id} for _ in chunks]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas
    )


def query_chunks(doc_id: int, query_embedding: list[float], top_k: int = 4, max_distance: float = 0.6) -> list[str]:

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"doc_id": doc_id}
    )

    documents = results["documents"][0]
    distances = results["distances"][0]

    print("Distances for this query:", distances)
    
    filtered = [(d, dist) for d, dist in zip(documents, distances) if dist <= max_distance]

    if not filtered:
        return [], []

    docs, dists = zip(*filtered)
    return list(docs), list(dists)