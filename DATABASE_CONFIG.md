# Database Configuration Guide

## ✅ **NO CONFIGURATION NEEDED!**

Your project uses **file-based databases** that work automatically. No setup required!

## 📊 Current Database Setup

### 1. **SQLite Database** (`documents.db`)
- **Type**: File-based SQLite (no server needed)
- **Location**: `./documents.db` (project root)
- **Status**: ✅ **Auto-created on first use**
- **Configuration**: ❌ **None required**

**What it stores:**
- Document metadata (filename, size, upload date)
- Chat history (all conversations)
- Document relationships

### 2. **ChromaDB** (`chroma_db/`)
- **Type**: File-based vector database (no server needed)
- **Location**: `./chroma_db/` (project root)
- **Status**: ✅ **Auto-created on first use**
- **Configuration**: ❌ **None required**

**What it stores:**
- Document chunks (text pieces)
- Vector embeddings (for semantic search)
- Search metadata

## 🚀 How It Works

Both databases are **automatically initialized** when you:
1. Start the server
2. Upload your first document
3. Make your first API call

**No manual setup needed!**

## 📁 Database Files

When running, you'll see:
```
project/
├── documents.db          ← SQLite database (auto-created)
├── chroma_db/            ← ChromaDB folder (auto-created)
│   └── chroma.sqlite3   ← ChromaDB internal storage
└── uploads/              ← PDF files folder
```

## 🔧 Optional: Custom Configuration

If you want to customize (optional):

### Change SQLite Database Location
Edit `app/database.py`:
```python
db = DocumentDatabase(db_path="./custom_path/my_database.db")
```

### Change ChromaDB Location
Edit `app/vector_store.py`:
```python
vector_store = VectorStore(persist_directory="./custom_path/my_chroma_db")
```

## 🗄️ Production: Upgrade to External Database (Optional)

For production with multiple users, you might want:

### Option 1: PostgreSQL (Recommended for production)
- Better for concurrent users
- More robust
- Requires PostgreSQL server setup

### Option 2: MySQL
- Similar to PostgreSQL
- Good for web applications
- Requires MySQL server setup

### Option 3: Keep Current Setup
- ✅ Perfect for single-user or small teams
- ✅ No server maintenance
- ✅ Easy backups (just copy files)
- ✅ Works offline

## 📦 Current Setup Benefits

✅ **Zero Configuration** - Works immediately
✅ **No Server Required** - File-based storage
✅ **Easy Backups** - Just copy database files
✅ **Portable** - Move entire project easily
✅ **No Dependencies** - SQLite is built into Python
✅ **Fast** - Perfect for single-user applications

## 🔍 Verify Database Status

Check if databases are working:
```bash
# Check SQLite
python -c "from app.database import DocumentDatabase; db = DocumentDatabase(); print('✅ SQLite OK')"

# Check ChromaDB
python -c "from app.vector_store import VectorStore; vs = VectorStore(); print('✅ ChromaDB OK')"
```

## 📝 Summary

**Answer: NO, you don't need to configure anything!**

- ✅ Databases are file-based (no server)
- ✅ Auto-created on first use
- ✅ No connection strings needed
- ✅ No credentials required
- ✅ Works out of the box

Just start the server and everything works automatically! 🎉

