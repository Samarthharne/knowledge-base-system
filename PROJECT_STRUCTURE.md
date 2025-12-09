# Legal Document RAG Chat - Project Structure

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                         │
├─────────────────────────────────────────────────────────────────┤
│  Frontend (HTML/CSS/JavaScript)                                │
│  - Document Upload Interface                                   │
│  - Chat Interface                                              │
│  - Legal Agents Panel                                          │
│  - Conversation History                                        │
└─────────────────────┬───────────────────────────────────────────┘
                      │ HTTP API Calls
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                            │
├─────────────────────────────────────────────────────────────────┤
│  Backend (FastAPI - Python)                                    │
│  ├── Main Application (main.py)                               │
│  ├── Document Processor (document_processor.py)               │
│  ├── RAG Chat Engine (rag_chat.py)                            │
│  ├── Legal Agents (legal_agents.py)                           │
│  ├── Vector Store Manager (vector_store.py)                   │
│  └── Database Manager (database.py)                           │
└─────────────────────┬───────────────────────────────────────────┘
                      │ Data Flow
         ┌────────────▼────────────┐
         │        DATA LAYER       │
         ├─────────────────────────┤
         │ Vector Database         │
         │ (ChromaDB)              │
         │                         │
         │ Relational Database     │
         │ (SQLite - documents.db) │
         │                         │
         │ Document Storage        │
         │ (uploads/ directory)    │
         └─────────────────────────┘
                      │
         ┌────────────▼────────────┐
         │     AI SERVICES LAYER   │
         ├─────────────────────────┤
         │ Google Gemini API       │
         │ (Large Language Model)  │
         └─────────────────────────┘
```

## User Workflow

```
1. Document Upload
   User → Frontend → Backend API → PDF Processing → Vector DB → SQL DB

2. Chat Interaction
   User → Frontend → Backend API → Vector Search → Gemini API → Frontend

3. Legal Analysis
   User → Frontend → Backend API → Document Context → Gemini API → Frontend

4. Conversation History
   User → Frontend → Backend API → SQL DB → Frontend
```

## Directory Structure

```
Legal Document RAG Chat/
├── app/                          # Backend application
│   ├── __init__.py
│   ├── main.py                  # FastAPI application entry point
│   ├── document_processor.py    # PDF text extraction and chunking
│   ├── vector_store.py          # ChromaDB vector database interface
│   ├── rag_chat.py             # RAG chat implementation
│   ├── legal_agents.py         # Specialized legal analysis agents
│   └── database.py             # SQLite database interface
├── frontend/                    # Frontend user interface
│   ├── index.html              # Main HTML page
│   ├── style.css               # Styling
│   └── script.js               # Client-side JavaScript
├── uploads/                    # Uploaded PDF documents
├── chroma_db/                  # Vector database storage
├── documents.db               # SQLite database
├── .env                       # Environment variables
├── .env.example              # Environment variables template
├── requirements.txt           # Python dependencies
├── README.md                 # Project documentation
└── PROJECT_FLOWCHART.md      # This flowchart
```

## Core Data Flow

```
Document Upload Process:
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│   User      │───▶│   Frontend   │───▶│   Backend API   │
└─────────────┘    └──────────────┘    └─────────┬───────┘
                                                │
                                                ▼
┌─────────────┐    ┌─────────────────────────────────────┐
│ PDF File    │◀───│        Document Processing          │
└─────────────┘    │  1. PyPDF2 extracts text            │
                   │  2. Text splitting into chunks      │
                   │  3. Vector embeddings created       │
                   └─────────────────┬───────────────────┘
                                     │
                                     ▼
                   ┌─────────────────────────────────────┐
                   │        Data Storage                 │
                   │  ├── ChromaDB (vector embeddings)   │
                   │  └── SQLite (document metadata)     │
                   └─────────────────────────────────────┘

Chat Process:
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│   User      │───▶│   Frontend   │───▶│   Backend API   │
└─────────────┘    └──────────────┘    └─────────┬───────┘
                                                │
                                                ▼
┌─────────────┐    ┌─────────────────────────────────────┐
│ User Query  │◀───│        RAG Chat Engine              │
└─────────────┘    │  1. Semantic search in ChromaDB     │
                   │  2. Retrieve relevant document chunks│
                   │  3. Compose context-aware prompt    │
                   └─────────────────┬───────────────────┘
                                     │
                                     ▼
                   ┌─────────────────────────────────────┐
                   │      Google Gemini API              │
                   │  1. Process prompt with context     │
                   │  2. Generate intelligent response   │
                   └─────────────────┬───────────────────┘
                                     │
                                     ▼
                   ┌─────────────────────────────────────┐
                   │        Response Storage             │
                   │  └── SQLite (chat history)          │
                   └─────────────────────────────────────┘

Legal Agents Process:
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│   User      │───▶│   Frontend   │───▶│   Backend API   │
└─────────────┘    └──────────────┘    └─────────┬───────┘
                                                │
                                                ▼
┌─────────────┐    ┌─────────────────────────────────────┐
│ Agent Type  │◀───│        Legal Agents                 │
└─────────────┘    │  1. Risk Analysis Agent             │
                   │  2. Key Highlights Agent            │
                   │  3. Document Summary Agent          │
                   │  4. Clause Analysis Agent           │
                   │                                     │
                   │  Process:                           │
                   │  1. Retrieve document context       │
                   │  2. Compose specialized prompt      │
                   └─────────────────┬───────────────────┘
                                     │
                                     ▼
                   ┌─────────────────────────────────────┐
                   │      Google Gemini API              │
                   │  1. Perform specialized analysis    │
                   │  2. Return structured results       │
                   └─────────────────────────────────────┘
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND                               │
├─────────────────────────────────────────────────────────────────┤
│ HTML5 - Structure                                               │
│ CSS3 - Styling                                                  │
│ JavaScript - Interactivity                                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                        BACKEND                                │
├─────────────────────────────────────────────────────────────────┤
│ Python 3.8+                                                     │
│ FastAPI - Web Framework                                         │
│ PyPDF2 - PDF Processing                                         │
│ LangChain - Text Processing                                     │
│ ChromaDB - Vector Database                                      │
│ SQLite - Relational Database                                    │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      AI SERVICES                              │
├─────────────────────────────────────────────────────────────────┤
│ Google Gemini API - Large Language Model                        │
│ google-generativeai - Python SDK                                │
└─────────────────────────────────────────────────────────────────┘
```