import chromadb
from typing import List, Optional, Dict, Any
from openai import OpenAI
import os

class BookRetriever:
    def __init__(self, path="./chroma", collection_name="books"):
        self.client = chromadb.PersistentClient(path=path)
        self.col = self.client.get_or_create_collection(
            collection_name,
            embedding_function=None
        )
        self.oa = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        self.embed_model = os.environ.get("OPENAI_EMBED_MODEL", "text-embedding-3-small")

    def _normalize_themes(self, meta_value) -> List[str]:
        if isinstance(meta_value, list):
            return [str(x).strip().lower() for x in meta_value if str(x).strip()]
        if isinstance(meta_value, str):
            return [s.strip().lower() for s in meta_value.split(",") if s.strip()]
        return []

    def _theme_match(self, meta_themes, wanted: List[str]) -> bool:
        mt = set(self._normalize_themes(meta_themes))
        for w in (wanted or []):
            if w.lower() in mt:
                return True
        return False

    def _embed_query(self, text: str) -> List[float]:
        resp = self.oa.embeddings.create(model=self.embed_model, input=text)
        return resp.data[0].embedding

    def retrieve(
            self,
            query: str,
            themes: Optional[List[str]] = None,
            top_k: int = 5,
            fetch_k: int = 20,
    ) -> List[Dict[str, Any]]:
        embedding = self._embed_query(query)
        res = self.col.query(
            query_embeddings=[embedding],
            n_results=fetch_k,
            include=["documents", "metadatas", "distances"],
        )
        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        ids = res.get("ids", [[]])[0] if "ids" in res else [None] * len(docs)
        dists = res.get("distances", [[]])[0]

        items = []
        for doc, meta, _id, dist in zip(docs, metas, ids, dists):
            items.append({
                "id": _id,
                "summary": doc,
                "metadata": meta or {},
                "distance": float(dist) if dist is not None else 0.0,
            })

        if themes:
            items = [
                it for it in items
                if self._theme_match(it["metadata"].get("themes", []), themes)
            ]

        items.sort(key=lambda x: x["distance"])
        return items[:top_k]
