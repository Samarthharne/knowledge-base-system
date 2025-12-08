import os
from typing import Optional, List
import google.generativeai as genai
from app.vector_store import VectorStore
import uuid


class RAGChat:
    """
    Handles RAG-based chat functionality using Google Gemini
    """
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.conversations = {}  # Store conversation histories as lists of messages
        
        # Get Google Gemini API key
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY environment variable is not set.\n"
                "Please add it to your .env file.\n"
                "Get your key from: https://makersuite.google.com/app/apikey"
            )
        
        try:
            genai.configure(api_key=api_key)
            # Try newer model names first, fallback to older ones
            # Based on available models from API: models/gemini-2.5-flash, models/gemini-2.0-flash, etc.
            model_names = [
                'models/gemini-2.0-flash',      # Latest fast model (with models/ prefix)
                'models/gemini-1.5-flash',       # Stable fast model
                'models/gemini-2.5-flash',       # Newest model
                'gemini-2.0-flash',             # Try without prefix
                'gemini-1.5-flash',             # Try without prefix
                'models/gemini-pro-latest'       # Fallback
            ]
            self.model = None
            last_error = None
            for model_name in model_names:
                try:
                    self.model = genai.GenerativeModel(model_name)
                    self.api_available = True
                    print(f"✅ Using Google Gemini model: {model_name}")
                    break
                except Exception as e:
                    last_error = e
                    continue
            
            if self.model is None:
                raise ValueError(f"Could not initialize any Gemini model. Tried: {model_names}. Last error: {last_error}")
        except Exception as e:
            raise ValueError(f"Could not initialize Google Gemini: {e}\nPlease check your GOOGLE_API_KEY in the .env file.")
    
    def _get_or_create_memory(self, conversation_id: str) -> List:
        """
        Get or create conversation memory
        """
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = []
        return self.conversations[conversation_id]
    
    async def get_response(self, query: str, conversation_id: Optional[str] = None) -> dict:
        """
        Generate response using RAG with Google Gemini
        """
        # Create or get conversation ID
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
        
        # Get conversation memory
        memory = self._get_or_create_memory(conversation_id)
        
        # Search for relevant chunks
        search_results = self.vector_store.search(query, n_results=5)
        
        if not search_results:
            return {
                "response": "I don't have any documents loaded yet. Please upload a legal document first.",
                "sources": [],
                "conversation_id": conversation_id
            }
        
        # Build context from retrieved chunks
        context = "\n\n".join([result["text"] for result in search_results])
        sources = list(set([result["metadata"]["source"] for result in search_results]))
        
        # Build prompt
        system_prompt = """You are a helpful legal assistant. Answer questions based on the provided legal document context.

Use the context above to answer the user's question. If the answer is not in the context, say so.
Be precise and cite relevant sections when possible."""
        
        # Build conversation history text
        history_text = ""
        if memory:
            for msg in memory:
                if isinstance(msg, dict):
                    role = msg.get('role', 'user')
                    content = msg.get('content', str(msg))
                    history_text += f"{role.capitalize()}: {content}\n"
                elif hasattr(msg, 'content'):
                    if 'Human' in str(type(msg)) or 'User' in str(type(msg)):
                        history_text += f"User: {msg.content}\n"
                    elif 'AI' in str(type(msg)) or 'Assistant' in str(type(msg)):
                        history_text += f"Assistant: {msg.content}\n"
                else:
                    history_text += f"{str(msg)}\n"
        
        # Create full prompt for Gemini
        full_prompt = f"""{system_prompt}

Context from document:
{context}

{history_text}User: {query}
Assistant:"""
        
        # Generate response using Google Gemini
        try:
            response = self.model.generate_content(full_prompt)
            answer = response.text if hasattr(response, 'text') else str(response)
        except Exception as e:
            error_msg = str(e)
            if "quota" in error_msg.lower() or "429" in error_msg:
                answer = "⚠️ API Quota Exceeded: Your Google Gemini API key has exceeded its quota. Please check your Google Cloud Console or wait a bit and try again."
            elif "401" in error_msg or "invalid" in error_msg.lower() or "API key" in error_msg or "permission" in error_msg.lower():
                answer = "⚠️ Invalid API Key: Please check your GOOGLE_API_KEY in the .env file. Get a valid key from https://makersuite.google.com/app/apikey"
            else:
                answer = f"⚠️ Error generating response: {error_msg}\n\nI can still search your documents, but AI generation failed. Please check your GOOGLE_API_KEY."
        
        # Save to memory (using simple dict format)
        memory.append({"role": "user", "content": query})
        memory.append({"role": "assistant", "content": answer})
        
        return {
            "response": answer,
            "sources": sources,
            "conversation_id": conversation_id
        }
