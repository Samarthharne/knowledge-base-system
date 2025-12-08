import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional
import json


class DocumentDatabase:
    """
    SQLite database for storing document metadata
    """
    
    def __init__(self, db_path: str = "./documents.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """
        Initialize the database with required tables
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create documents table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                upload_date TEXT NOT NULL,
                chunk_count INTEGER,
                status TEXT DEFAULT 'processed',
                metadata TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create chat_history table for storing conversations
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                document_id TEXT,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                sources TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (document_id) REFERENCES documents(id)
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_conversation_id 
            ON chat_history(conversation_id)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_document_id 
            ON chat_history(document_id)
        ''')
        
        conn.commit()
        conn.close()
    
    def add_document(self, doc_id: str, filename: str, file_path: str, 
                    file_size: int, chunk_count: int, metadata: Optional[Dict] = None) -> bool:
        """
        Add a new document to the database
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            upload_date = datetime.now().isoformat()
            metadata_json = json.dumps(metadata) if metadata else None
            
            cursor.execute('''
                INSERT INTO documents 
                (id, filename, file_path, file_size, upload_date, chunk_count, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (doc_id, filename, file_path, file_size, upload_date, chunk_count, metadata_json))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error adding document to database: {e}")
            return False
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """
        Get document by ID
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM documents WHERE id = ?', (doc_id,))
            row = cursor.fetchone()
            
            conn.close()
            
            if row:
                doc = dict(row)
                if doc.get('metadata'):
                    doc['metadata'] = json.loads(doc['metadata'])
                return doc
            return None
        except Exception as e:
            print(f"Error getting document: {e}")
            return None
    
    def list_documents(self) -> List[Dict]:
        """
        List all documents
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, filename, file_size, upload_date, chunk_count, status
                FROM documents
                ORDER BY upload_date DESC
            ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error listing documents: {e}")
            return []
    
    def delete_document(self, doc_id: str) -> bool:
        """
        Delete a document from the database
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get file path before deleting
            cursor.execute('SELECT file_path FROM documents WHERE id = ?', (doc_id,))
            row = cursor.fetchone()
            
            # Delete from database
            cursor.execute('DELETE FROM documents WHERE id = ?', (doc_id,))
            
            # Delete associated chat history
            cursor.execute('DELETE FROM chat_history WHERE document_id = ?', (doc_id,))
            
            conn.commit()
            conn.close()
            
            # Delete physical file if it exists
            if row and os.path.exists(row[0]):
                try:
                    os.remove(row[0])
                except Exception as e:
                    print(f"Warning: Could not delete file {row[0]}: {e}")
            
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False
    
    def add_chat_message(self, conversation_id: str, document_id: Optional[str],
                        message: str, response: str, sources: List[str]) -> bool:
        """
        Store a chat message in history
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            sources_json = json.dumps(sources) if sources else None
            
            cursor.execute('''
                INSERT INTO chat_history 
                (conversation_id, document_id, message, response, sources)
                VALUES (?, ?, ?, ?, ?)
            ''', (conversation_id, document_id, message, response, sources_json))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error adding chat message: {e}")
            return False
    
    def get_chat_history(self, conversation_id: str) -> List[Dict]:
        """
        Get chat history for a conversation
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM chat_history 
                WHERE conversation_id = ?
                ORDER BY timestamp ASC
            ''', (conversation_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            result = []
            for row in rows:
                chat = dict(row)
                if chat.get('sources'):
                    chat['sources'] = json.loads(chat['sources'])
                result.append(chat)
            
            return result
        except Exception as e:
            print(f"Error getting chat history: {e}")
            return []
    
    def list_conversations(self) -> List[Dict]:
        """
        List all unique conversations
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    conversation_id,
                    document_id,
                    MAX(timestamp) as last_message,
                    COUNT(*) as message_count
                FROM chat_history
                GROUP BY conversation_id
                ORDER BY last_message DESC
            ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error listing conversations: {e}")
            return []

