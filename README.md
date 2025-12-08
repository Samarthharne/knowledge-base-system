# Legal Document RAG Chat

A Retrieval-Augmented Generation (RAG) application that allows users to upload legal documents and chat with them using AI. The system processes PDF documents, creates vector embeddings, and uses them to answer questions about the document content.

## Features

- 📄 **Document Upload**: Upload PDF legal documents
- 🔍 **Intelligent Search**: Vector-based semantic search for relevant document sections
- 💬 **AI Chat**: Chat with your documents using Google's Gemini models
- 🧠 **Context-Aware**: Maintains conversation history for better context
- 📚 **Multiple Documents**: Support for multiple documents in the same session
- 🎨 **Modern UI**: Beautiful and intuitive web interface

## Architecture

- **Backend**: FastAPI (Python)
- **Vector Store**: ChromaDB
- **LLM**: Google Gemini (configurable)
- **Document Processing**: PyPDF2 for PDF text extraction
- **Frontend**: Vanilla HTML/CSS/JavaScript

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone or navigate to the project directory**

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**:
   - Copy `.env.example` to `.env`:
     ```bash
     copy .env.example .env
     ```
   - Edit `.env` and add your Google Gemini API key:
     ```
     GOOGLE_API_KEY=your_google_api_key_here
     ```

### Running the Application

1. **Start the backend server**:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
   The API will be available at `http://localhost:8000`

2. **Open the frontend**:
   - Open `frontend/index.html` in your web browser
   - Or use a local server (recommended):
     ```bash
     # Using Python
     cd frontend
     python -m http.server 8080
     ```
     Then navigate to `http://localhost:8080`

## Usage

1. **Upload a Document**:
   - Click the upload area or select a PDF file
   - Click "Upload Document" to process it
   - Wait for the document to be processed (chunked and embedded)

2. **Chat with Documents**:
   - Once a document is uploaded, the chat interface becomes active
   - Type your question in the chat input
   - The AI will search through your document and provide an answer based on the relevant sections

3. **Manage Documents**:
   - View all uploaded documents in the "Uploaded Documents" section
   - Delete documents using the "Delete" button

## API Endpoints

- `POST /upload` - Upload a PDF document
- `POST /chat` - Send a chat message and get AI response
- `GET /documents` - List all uploaded documents
- `DELETE /documents/{document_id}` - Delete a document

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── document_processor.py # PDF processing and chunking
│   ├── vector_store.py      # ChromaDB vector store management
│   └── rag_chat.py          # RAG chat implementation
├── frontend/
│   ├── index.html           # Main HTML file
│   ├── style.css            # Styles
│   └── script.js            # Frontend JavaScript
├── uploads/                 # Uploaded documents (created automatically)
├── chroma_db/              # Vector database (created automatically)
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## Configuration

You can modify the following settings in the code:

- **Chunk size**: Edit `chunk_size` in `app/document_processor.py` (default: 1000)
- **Chunk overlap**: Edit `chunk_overlap` in `app/document_processor.py` (default: 200)
- **LLM model**: Edit `model_name` in `app/rag_chat.py` (default: "gemini-1.5-flash")
- **Temperature**: Edit `temperature` in `app/rag_chat.py` (default: 0.7)
- **Search results**: Edit `n_results` in `app/rag_chat.py` (default: 5)

## Troubleshooting

- **"No text could be extracted from the PDF"**: The PDF might be scanned or image-based. Consider using OCR.
- **API errors**: Make sure your Google Gemini API key is correct and you have sufficient credits.
- **CORS errors**: The backend includes CORS middleware, but if issues persist, check your browser console.

## Future Enhancements

- Support for other document formats (DOCX, TXT)
- OCR support for scanned PDFs
- User authentication
- Document sharing capabilities
- Export chat history
- Support for local LLMs (Ollama, etc.)

## License

This project is open source and available for personal and commercial use.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

