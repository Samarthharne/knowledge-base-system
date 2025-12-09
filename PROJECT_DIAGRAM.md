# Legal Document RAG Chat - System Diagram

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

## Document Upload Process

```mermaid
graph LR
    A[User uploads PDF] --> B[Frontend]
    B --> C[POST /upload]
    C --> D[Save File]
    D --> E[PyPDF2 Extract]
    E --> F[Text Chunking]
    F --> G[ChromaDB Store]
    G --> H[SQLite Metadata]
    H --> I[Response]
    I --> J[Frontend Update]
```

## Chat Interaction Process

```mermaid
graph LR
    A[User Question] --> B[Frontend]
    B --> C[POST /chat]
    C --> D[RAG Chat]
    D --> E[Vector Search]
    E --> F[Retrieve Context]
    F --> G[Gemini API]
    G --> H[AI Response]
    H --> I[SQLite Store]
    I --> J[Frontend Display]
```

## Legal Agents Process

```mermaid
graph LR
    A[User selects agent] --> B[Frontend]
    B --> C[POST /agents/*]
    C --> D[Legal Agent]
    D --> E[Get Document]
    E --> F[Gemini Analysis]
    F --> G[Structured Result]
    G --> H[Frontend Display]
```

## Component Relationships

```mermaid
graph BT
    subgraph Frontend_Layer
        A[Frontend<br/>HTML/CSS/JS]
    end
    
    subgraph Backend_Layer
        B[FastAPI<br/>Main App]
        C[Document Processor<br/>PyPDF2]
        D[RAG Chat<br/>Contextual AI]
        E[Legal Agents<br/>Specialized AI]
        F[Vector Store<br/>ChromaDB]
        G[Database<br/>SQLite]
    end
    
    subgraph AI_Services
        H[Google Gemini API]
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