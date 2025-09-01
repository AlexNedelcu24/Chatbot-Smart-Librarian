import os
import json
import chromadb
from chromadb.config import Settings
from openai import OpenAI

print("OPENAI_API_KEY =", os.environ.get("OPENAI_API_KEY"))

OPENAI_MODEL = "text-embedding-3-small"

def embed_texts(texts, client):
    resp = client.embeddings.create(model=OPENAI_MODEL, input=texts)
    return [d.embedding for d in resp.data]

def to_scalar(value):
    """Convert metadata values to allowed scalar types for Chroma."""
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, list):
        return ", ".join(map(str, value))
    return json.dumps(value, ensure_ascii=False)

def main():
    client = chromadb.PersistentClient(
        path="../chroma", settings=Settings(allow_reset=True)
    )
    collection = client.get_or_create_collection(
        name="books",
        metadata={"hnsw:space": "cosine"}
    )

    docs, metadatas, ids = [], [], []
    with open("../data/book_summaries.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            docs.append(row["summary"])

            metadata = {
                "title": row.get("title", ""),
                "author": row.get("author", ""),
                "themes": row.get("themes", []),
                "year": row.get("year", None)
            }
            metadata = {k: to_scalar(v) for k, v in metadata.items()}
            metadatas.append(metadata)

            ids.append(str(row["id"]))

    oa = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    embeddings = []

    BATCH = 64
    for i in range(0, len(docs), BATCH):
        embeddings.extend(embed_texts(docs[i:i+BATCH], oa))

    collection.add(
        documents=docs,
        metadatas=metadatas,
        ids=ids,
        embeddings=embeddings
    )
    print(f"Ingested {len(ids)} summaries (OpenAI embeddings) into the 'books' collection.")

if __name__ == "__main__":
    main()
