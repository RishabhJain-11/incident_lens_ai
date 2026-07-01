import chromadb
from chromadb.utils import embedding_functions
import hashlib
from dataclasses import dataclass

@dataclass
class RetrievalResult:
    chunk_name: str
    chunk_type: str
    content: str
    relevance_score: float
    file_hint: str
    
class CodeRAG:
    def __init__(self):
        self.client = chromadb.Client()
        
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        self.collection = self.client.create_collection(
            name="incident_lens_code",
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )
        
    def index_chunks(self, chunks: list[dict], file_hint: str = "unknown"):
        """
            Takes parsed code chunks and stores them in the vector DB.
            chunks: output of parse_code().chunks
        """
        
        if not chunks:
            return
        
        documents, metadatas, ids = [], [], []
        
        for chunk in chunks:
            embed_text = f"{chunk['type']} {chunk['name']}:\n{chunk['content']}"
            
            chunk_id = hashlib.md5(embed_text.encode()).hexdigest()
            
            documents.append(embed_text)
            metadatas.append({
                "name": chunk["name"],
                "tyoe": chunk["type"],
                "file_hint": file_hint
            })
            
            ids.append(chunk_id)
            
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )            
        print(f"✅ Indexed {len(chunks)} chunks from {file_hint}")
        
    
    def retreive(self, query: str, top_k: int = 3) -> list[RetrievalResult]:
        if self.collection.count() == 0:
            return []
        
        results = self.collection.query(
            query_texts=[query],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )
        
        retrieval_results = []
        
        for i in range(len(results["documents"][0])):
            distance=results["distances"][0][i]
            similarity= 1 - (distance / 2)
            
            retrieval_results.append(RetrievalResult(
                chunk_name=results["metadatas"][0][i]["name"],
                 chunk_type=results["metadatas"][0][i]["type"],
                content=results["documents"][0][i],
                relevance_score=round(similarity, 3),
                file_hint=results["metadatas"][0][i]["file_hint"]
            ))
            
        retrieval_results.sort(key=lambda x: x.relevance_score, reverse=True)
        return retrieval_results
    
    def clear(self):
        """Reset the index - useful between incidents"""
        
        self.client.delete_collection("incident_lens_code")
        self.collection = self.client.create_collection(
            name="incident_lens_code",
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )