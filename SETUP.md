# Quick Setup Guide

## Step 1: Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Set Up Google Gemini API Key

1. Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a `.env` file in the project root:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

## Step 3: Start the Backend Server

```bash
# Windows
python -m uvicorn app.main:app --reload

# Or use the provided script
run.bat
```

The API will be available at `http://localhost:8000`

## Step 4: Open the Frontend

1. Open `frontend/index.html` in your web browser
2. Or use a local server:
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Then navigate to `http://localhost:8080`

## Step 5: Use the Application

1. Upload a PDF legal document
2. Wait for processing to complete
3. Start chatting with your document!

## Troubleshooting

- **Import errors**: Make sure all dependencies are installed and virtual environment is activated
- **API key errors**: Verify your `.env` file exists and contains a valid `GOOGLE_API_KEY`
- **Port already in use**: Change the port in the uvicorn command: `--port 8001`
- **CORS errors**: The backend includes CORS middleware. If issues persist, check browser console

## Testing the API

You can test the API endpoints using:

```bash
# List documents
curl http://localhost:8000/documents

# Chat (example)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is this document about?"}'
```

