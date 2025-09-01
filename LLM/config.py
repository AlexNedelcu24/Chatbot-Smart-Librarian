import os
from dataclasses import dataclass

@dataclass
class Settings:
    # OpenAI
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    chat_model: str = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-nano")
    # RAG / Chroma
    chroma_path: str = os.getenv("CHROMA_PATH", "./chroma")
    collection_name: str = os.getenv("CHROMA_COLLECTION", "books")
    # Embeddings
    embed_model: str = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")

settings = Settings()
