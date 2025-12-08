import chromadb
from chromadb.config import Settings
from typing import List, Dict
import uuid
import os


class VectorStore:
    """
    Manages vector storage using ChromaDB
    """
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="legal_documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_document(self, filename: str, chunks: List[str]) -> str:
        """
        Add document chunks to vector store
        """
        doc_id = str(uuid.uuid4())
        
        # Create IDs and metadata for each chunk
        chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "document_id": doc_id,
                "filename": filename,
                "chunk_index": i,
                "source": filename
            }
            for i in range(len(chunks))
        ]
        
        # Add to collection
        self.collection.add(
            ids=chunk_ids,
            documents=chunks,
            metadatas=metadatas
        )
        
        return doc_id
    
    def search(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar chunks
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and len(results['documents'][0]) > 0:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    "text": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if 'distances' in results else None
                })
        
        return formatted_results
    
    def list_documents(self) -> List[Dict]:
        """
        List all unique documents in the store
        """
        all_data = self.collection.get()
        
        # Get unique document IDs
        unique_docs = {}
        if all_data['metadatas']:
            for metadata in all_data['metadatas']:
                doc_id = metadata.get('document_id')
                if doc_id and doc_id not in unique_docs:
                    unique_docs[doc_id] = {
                        "document_id": doc_id,
                        "filename": metadata.get('filename', 'Unknown')
                    }
        
        return list(unique_docs.values())
    
    def delete_document(self, document_id: str):
        """
        Delete all chunks belonging to a document
        """
        # Get all chunks for this document
        all_data = self.collection.get()
        chunk_ids_to_delete = []
        
        if all_data['ids'] and all_data['metadatas']:
            for i, metadata in enumerate(all_data['metadatas']):
                if metadata.get('document_id') == document_id:
                    chunk_ids_to_delete.append(all_data['ids'][i])
        
        if chunk_ids_to_delete:
            self.collection.delete(ids=chunk_ids_to_delete)
        else:
            raise Exception(f"Document {document_id} not found")

