import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os
import uuid

# Configuration
CHROMA_DB_PATH = "chroma_db"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

class RAGService:
    def __init__(self):
        # Initialize ChromaDB Client
        self.chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        
        # Initialize Embedding Model
        # Using a small, fast local model for embeddings
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
        
        # Get or Create Collection
        self.collection = self.chroma_client.get_or_create_collection(name="business_plans_context")

    def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        return self.embedding_model.encode(texts).tolist()

    def add_document(self, content: str, project_id: int, source: str) -> None:
        """
        Chunks and adds a document to the vector store.
        """
        # Simple chunking strategy (can be improved)
        chunk_size = 500
        chunks = [content[i:i+chunk_size] for i in range(0, len(content), chunk_size)]
        
        if not chunks:
            return

        ids = [str(uuid.uuid4()) for _ in chunks]
        embeddings = self._generate_embeddings(chunks)
        metadatas = [{"project_id": str(project_id), "source": source} for _ in chunks]

        self.collection.add(
            documents=chunks,
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def query_context(self, query: str, project_id: int, n_results: int = 3) -> str:
        """
        Retrieves relevant context for a given query and project.
        """
        query_embedding = self._generate_embeddings([query])
        
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where={"project_id": str(project_id)} # Filter by project
        )

        if not results['documents'] or not results['documents'][0]:
            return ""

        # Combine retrieved chunks into a single context string
        context = "\n\n".join(results['documents'][0])
        return context

    def clear_project_context(self, project_id: int):
        """
        Removes all documents associated with a project.
        """
        try:
            self.collection.delete(where={"project_id": str(project_id)})
        except Exception as e:
            print(f"Error clearing context: {e}")
