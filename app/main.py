from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

from app.document_processor import DocumentProcessor
from app.vector_store import VectorStore
from app.rag_chat import RAGChat
from app.database import DocumentDatabase
from app.legal_agents import (
    RiskAnalysisAgent,
    KeyHighlightsAgent,
    SummaryAgent,
    ClausesAgent
)

load_dotenv()

app = FastAPI(title="Legal Document RAG Chat")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
document_processor = DocumentProcessor()
vector_store = VectorStore()
rag_chat = RAGChat(vector_store)
db = DocumentDatabase()

# Initialize legal agents
try:
    risk_agent = RiskAnalysisAgent(vector_store)
    highlights_agent = KeyHighlightsAgent(vector_store)
    summary_agent = SummaryAgent(vector_store)
    clauses_agent = ClausesAgent(vector_store)
    agents_available = True
except Exception as e:
    print(f"Warning: Legal agents not available: {e}")
    agents_available = False

# Ensure uploads directory exists
os.makedirs("uploads", exist_ok=True)


class ChatMessage(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[str]
    conversation_id: str


@app.get("/")
async def root():
    return {"message": "Legal Document RAG Chat API"}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a legal document (PDF) for processing
    """
    if not file.filename or not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Save uploaded file
        file_path = f"uploads/{file.filename}"
        os.makedirs("uploads", exist_ok=True)
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Process document
        try:
            chunks = document_processor.process_document(file_path)
        except Exception as e:
            # Clean up file if processing fails
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
        
        if not chunks or len(chunks) == 0:
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail="No text could be extracted from the PDF")
        
        # Store in vector database
        try:
            doc_id = vector_store.add_document(file.filename, chunks)
        except Exception as e:
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail=f"Error storing in vector database: {str(e)}")
        
        # Store metadata in SQLite database
        try:
            db.add_document(
                doc_id=doc_id,
                filename=file.filename,
                file_path=file_path,
                file_size=file_size,
                chunk_count=len(chunks),
                metadata={"original_filename": file.filename}
            )
        except Exception as e:
            # Log error but don't fail upload if DB write fails
            print(f"Warning: Could not save to database: {e}")
        
        return {
            "message": "Document uploaded and processed successfully",
            "document_id": doc_id,
            "filename": file.filename,
            "chunks": len(chunks),
            "file_size": file_size
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Upload error: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Chat with the uploaded legal documents using RAG
    """
    try:
        response = await rag_chat.get_response(
            message.message,
            message.conversation_id
        )
        
        # Store chat message in database
        # Try to get document_id from the first source if available
        document_id = None
        if response.get("sources"):
            # Get document_id from vector store metadata
            docs = vector_store.list_documents()
            if docs:
                # For simplicity, use the first document
                # In production, you'd match based on source filename
                document_id = docs[0].get("document_id")
        
        db.add_chat_message(
            conversation_id=response["conversation_id"],
            document_id=document_id,
            message=message.message,
            response=response["response"],
            sources=response.get("sources", [])
        )
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")


@app.get("/documents")
async def list_documents():
    """
    List all uploaded documents with metadata from database
    """
    try:
        documents = db.list_documents()
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")


@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a document from both vector store and database
    """
    try:
        # Delete from vector store
        vector_store.delete_document(document_id)
        
        # Delete from database (this also deletes the physical file)
        db.delete_document(document_id)
        
        return {"message": "Document deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")


@app.get("/conversations")
async def list_conversations():
    """
    List all chat conversations
    """
    try:
        conversations = db.list_conversations()
        return {"conversations": conversations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing conversations: {str(e)}")


@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """
    Get chat history for a specific conversation
    """
    try:
        history = db.get_chat_history(conversation_id)
        return {"conversation_id": conversation_id, "messages": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting conversation: {str(e)}")


# Legal Agent Endpoints
@app.get("/agents/status")
async def agents_status():
    """
    Check if legal agents are available
    """
    return {
        "agents_available": agents_available,
        "agents": {
            "risk_analysis": agents_available,
            "key_highlights": agents_available,
            "summary": agents_available,
            "clauses": agents_available
        }
    }


@app.post("/agents/analyze-risks")
async def analyze_risks(document_id: Optional[str] = None):
    """
    Analyze risks in a legal document using Risk Analysis Agent
    """
    if not agents_available:
        raise HTTPException(status_code=503, detail="Legal agents are not available. Please check GOOGLE_API_KEY in .env file")
    
    try:
        result = risk_agent.analyze_risks(document_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing risks: {str(e)}")


@app.post("/agents/extract-highlights")
async def extract_highlights(document_id: Optional[str] = None):
    """
    Extract key highlights from a legal document using Key Highlights Agent
    """
    if not agents_available:
        raise HTTPException(status_code=503, detail="Legal agents are not available. Please check GOOGLE_API_KEY in .env file")
    
    try:
        result = highlights_agent.extract_highlights(document_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting highlights: {str(e)}")


@app.post("/agents/generate-summary")
async def generate_summary(document_id: Optional[str] = None):
    """
    Generate a comprehensive summary of a legal document using Summary Agent
    """
    if not agents_available:
        raise HTTPException(status_code=503, detail="Legal agents are not available. Please check GOOGLE_API_KEY in .env file")
    
    try:
        result = summary_agent.generate_summary(document_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")


@app.post("/agents/extract-clauses")
async def extract_clauses(document_id: Optional[str] = None):
    """
    Extract and analyze clauses from a legal document using Clauses Agent
    """
    if not agents_available:
        raise HTTPException(status_code=503, detail="Legal agents are not available. Please check GOOGLE_API_KEY in .env file")
    
    try:
        result = clauses_agent.extract_clauses(document_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting clauses: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

