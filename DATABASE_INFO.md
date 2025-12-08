# Database Storage System

## Overview

The project now uses a **multi-database architecture** for efficient file and data storage:

### 1. **SQLite Database** (`documents.db`)
   - **Purpose**: Stores document metadata and chat history
   - **Location**: Project root directory
   - **Tables**:
     - `documents` - File metadata (filename, size, upload date, etc.)
     - `chat_history` - All chat conversations and messages

### 2. **ChromaDB** (`chroma_db/`)
   - **Purpose**: Vector database for semantic search
   - **Location**: `./chroma_db/` directory
   - **Stores**: Document chunks, embeddings, and vector metadata

### 3. **File System** (`uploads/`)
   - **Purpose**: Physical file storage
   - **Location**: `./uploads/` directory
   - **Stores**: Original PDF files

## Database Schema

### Documents Table
```sql
CREATE TABLE documents (
    id TEXT PRIMARY KEY,              -- Unique document ID (UUID)
    filename TEXT NOT NULL,            -- Original filename
    file_path TEXT NOT NULL,           -- Path to physical file
    file_size INTEGER,                 -- File size in bytes
    upload_date TEXT NOT NULL,         -- ISO format timestamp
    chunk_count INTEGER,               -- Number of text chunks
    status TEXT DEFAULT 'processed',   -- Processing status
    metadata TEXT,                     -- JSON metadata
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
```

### Chat History Table
```sql
CREATE TABLE chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL,     -- Conversation identifier
    document_id TEXT,                   -- Associated document (optional)
    message TEXT NOT NULL,              -- User's message
    response TEXT NOT NULL,             -- AI's response
    sources TEXT,                       -- JSON array of source documents
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id)
)
```

## Features

### Document Management
- ✅ **File Metadata Storage**: Filename, size, upload date, chunk count
- ✅ **Automatic File Tracking**: Every upload is recorded in the database
- ✅ **File Deletion**: Deleting a document removes it from all storage systems
- ✅ **Query Support**: Fast queries by ID, filename, or date

### Chat History
- ✅ **Conversation Tracking**: All chats are stored with timestamps
- ✅ **Message History**: Complete conversation history per session
- ✅ **Source Tracking**: Know which documents were used for each response
- ✅ **Conversation Listing**: View all past conversations

## API Endpoints

### Document Endpoints
- `GET /documents` - List all documents with metadata
- `DELETE /documents/{document_id}` - Delete document (removes from all systems)

### Chat History Endpoints
- `GET /conversations` - List all conversations
- `GET /conversations/{conversation_id}` - Get full chat history for a conversation

## Data Flow

1. **Upload Process**:
   ```
   PDF File → File System (uploads/)
            → Processing → Chunks
            → ChromaDB (vectors)
            → SQLite (metadata)
   ```

2. **Chat Process**:
   ```
   User Query → Vector Search (ChromaDB)
              → AI Response
              → Store in SQLite (chat_history)
   ```

3. **Delete Process**:
   ```
   Delete Request → Remove from ChromaDB
                 → Remove from SQLite
                 → Delete physical file
   ```

## Benefits

1. **Organized Storage**: Clear separation of concerns
2. **Fast Queries**: SQLite for structured queries
3. **Semantic Search**: ChromaDB for AI-powered search
4. **History Tracking**: Complete audit trail of all interactions
5. **Scalability**: Easy to migrate to PostgreSQL/MySQL later

## Database Location

- **SQLite**: `./documents.db` (created automatically)
- **ChromaDB**: `./chroma_db/` (created automatically)
- **Files**: `./uploads/` (created automatically)

## Backup Recommendations

To backup your data:
1. **SQLite**: Copy `documents.db` file
2. **ChromaDB**: Copy entire `chroma_db/` directory
3. **Files**: Copy `uploads/` directory

All three are needed for a complete backup!

