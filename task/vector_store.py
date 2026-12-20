"""Create embeddings and search policy chunks in a persistent ChromaDB store."""

from pathlib import Path
from typing import Any

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction


class PolicyVectorStore:
    """Small wrapper around a persistent ChromaDB collection."""

    def __init__(
        self,
        database_path: str | Path,
        collection_name: str = "hr_leave_policy",
    ) -> None:
        self.client = chromadb.PersistentClient(path=str(database_path))
        self.embedding_function = SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"},
        )

    def index_chunks(
        self, chunks: list[dict[str, Any]], source_file: str
    ) -> None:
        """Replace the selected source's old chunks with its current content."""
        self.collection.delete(where={"source_file": source_file})
        self.collection.add(
            ids=[chunk["id"] for chunk in chunks],
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[
                {
                    "page_number": chunk["page_number"],
                    "section": chunk["section"],
                    "source_file": source_file,
                }
                for chunk in chunks
            ],
        )

    def search(self, question: str, top_k: int = 3) -> list[dict[str, Any]]:
        """Return the closest policy chunks, including their citation metadata."""
        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_texts=[question],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        return [
            {
                "text": document,
                "page_number": metadata["page_number"],
                "section": metadata["section"],
                "source_file": metadata["source_file"],
                "distance": distance,
            }
            for document, metadata, distance in zip(
                documents, metadatas, distances
            )
        ]
