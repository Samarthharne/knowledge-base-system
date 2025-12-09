# Legal Document RAG Chat - Project Flowchart

## Overall Architecture

```mermaid
graph TD
    A[User] --> B[Frontend<br/>HTML/CSS/JS]
    B --> C[Backend API<br/>FastAPI]
    C --> D[Document Processor<br/>PyPDF2]
    C --> E[RAG Chat<br/>Google Gemini]
    C --> F[Legal Agents<br/>Google Gemini]
    C --> G[Vector Store<br/>ChromaDB]
    C --> H[Database<br/>SQLite]
    D --> G
    E --> G
    F --> G
    G --> E
    G --> F
    C --> H
```

## Detailed Data Flow

### 1. Document Upload Flow

```mermaid
graph LR
    A[User uploads PDF] --> B[Frontend File Upload]
    B --> C[POST /upload API]
    C --> D[Save File to uploads/]
    D --> E[DocumentProcessor<br/>PyPDF2 extracts text]
    E --> F[Text Chunking<br/>RecursiveCharacterTextSplitter]
    F --> G[Store Chunks in Vector DB<br/>ChromaDB]
    G --> H[Store Metadata in SQL DB<br/>SQLite]
    H --> I[Return Success Response]
    I --> J[Frontend Updates UI]
```

### 2. Chat Interaction Flow

```mermaid
graph LR
    A[User enters question] --> B[Frontend Chat Interface]
    B --> C[POST /chat API]
    C --> D[RAGChat receives message]
    D --> E[Query Vector Store<br/>Semantic Search]
    E --> F[Retrieve Relevant Chunks]
    F --> G[Compose Prompt with Context]
    G --> H[Call Google Gemini API]
    H --> I[Receive AI Response]
    I --> J[Store Chat in SQL DB]
    J --> K[Return Response to Frontend]
    K --> L[Display in Chat UI]
```

### 3. Legal Agents Flow

```mermaid
graph LR
    A[User selects agent] --> B[Frontend Agent Panel]
    B --> C[POST /agents/{type} API]
    C --> D[LegalAgent receives request]
    D --> E[Retrieve Document Context<br/>From Vector Store]
    E --> F[Compose Specialized Prompt]
    F --> G[Call Google Gemini API]
    G --> H[Receive AI Analysis]
    H --> I[Format Response]
    I --> J[Return to Frontend]
    J --> K[Display Analysis Results]
```

### 4. Conversation History Flow

```mermaid
graph LR
    A[User requests conversations] --> B[GET /conversations API]
    B --> C[Query SQL Database]
    C --> D[Retrieve Conversation List]
    D --> E[Return to Frontend]
    E --> F[Display in UI]
    
    A2[User loads conversation] --> B2[GET /conversations/{id} API]
    B2 --> C2[Query SQL Database]
    C2 --> D2[Retrieve Chat History]
    D2 --> E2[Return to Frontend]
    E2 --> F2[Display Chat History]
```

## Component Relationships

### Core Components

```mermaid
graph BT
    subgraph Frontend
        A[HTML/CSS/JS<br/>User Interface]
    end
    
    subgraph Backend
        B[FastAPI<br/>Main Application]
        C[Document Processor<br/>PDF Text Extraction]
        D[RAG Chat<br/>Contextual Conversations]
        E[Legal Agents<br/>Specialized Analysis]
        F[Vector Store<br/>ChromaDB]
        G[Database<br/>SQLite]
    end
    
    subgraph External_Services
        H[Google Gemini API<br/>AI Processing]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    D --> F
    E --> F
    F --> D
    F --> E
    B --> G
    D --> H
    E --> H
```

## File Structure

```mermaid
graph TD
    A[Project Root] --> B[app/]
    A --> C[frontend/]
    A --> D[uploads/]
    A --> E[chroma_db/]
    A --> F[documents.db]
    A --> G[.env]
    A --> H[requirements.txt]
    
    B --> B1[__init__.py]
    B --> B2[main.py<br/>FastAPI Entry Point]
    B --> B3[document_processor.py<br/>PDF Processing]
    B --> B4[vector_store.py<br/>ChromaDB Interface]
    B --> B5[rag_chat.py<br/>RAG Implementation]
    B --> B6[legal_agents.py<br/>Specialized Agents]
    B --> B7[database.py<br/>SQLite Interface]
    
    C --> C1[index.html<br/>Main Interface]
    C --> C2[style.css<br/>Styling]
    C --> C3[script.js<br/>Frontend Logic]
```

## API Endpoints

```mermaid
graph LR
    A[API Endpoints] --> B[Document Management]
    A --> C[Chat Operations]
    A --> D[Legal Agents]
    A --> E[Conversation History]
    
    B --> B1[POST /upload<br/>Upload PDF]
    B --> B2[GET /documents<br/>List Documents]
    B --> B3[DELETE /documents/{id}<br/>Delete Document]
    
    C --> C1[POST /chat<br/>Chat with Documents]
    
    D --> D1[GET /agents/status<br/>Agent Availability]
    D --> D2[POST /agents/analyze-risks<br/>Risk Analysis]
    D --> D3[POST /agents/extract-highlights<br/>Key Highlights]
    D --> D4[POST /agents/generate-summary<br/>Document Summary]
    D --> D5[POST /agents/extract-clauses<br/>Clause Analysis]
    
    E --> E1[GET /conversations<br/>List Conversations]
    E --> E2[GET /conversations/{id}<br/>Get Conversation]
```

## Data Flow Between Components

```mermaid
graph TD
    A[User Actions] --> B[Frontend<br/>HTML/CSS/JS]
    B --> C[FastAPI<br/>Backend]
    
    C --> D[Document Processing]
    C --> E[Chat Processing]
    C --> F[Agent Processing]
    
    D --> G[PyPDF2<br/>Text Extraction]
    G --> H[Chunking<br/>LangChain]
    H --> I[ChromaDB<br/>Vector Storage]
    
    E --> J[Semantic Search<br/>ChromaDB]
    J --> K[Gemini API<br/>Chat Response]
    
    F --> L[Document Context<br/>ChromaDB]
    L --> M[Gemini API<br/>Agent Analysis]
    
    I --> N[SQLite<br/>Metadata Storage]
    K --> N
    M --> N
    
    N --> O[Frontend Display]
    I --> O
```

This flowchart represents the complete architecture of the Legal Document RAG Chat application, showing how data flows between components and how users interact with the system.