# Quick Start Guide

## ✅ Dependencies Installed
The core dependencies have been installed successfully!

## ⚙️ Setup Required

### 1. Create `.env` file
Create a file named `.env` in the project root with your API keys:

```
GOOGLE_API_KEY=your_google_api_key_here
```

**Get API Key:**
- Google Gemini: https://makersuite.google.com/app/apikey

### 2. Start the Server

**Option 1: Using the batch file (Windows)**
```bash
run.bat
```

**Option 2: Using Python directly**
```bash
python -m uvicorn app.main:app --reload
```

The server will start at: **http://localhost:8000**

### 3. Open the Frontend

1. Navigate to the `frontend` folder
2. Open `index.html` in your web browser
   - Or use a local server: `python -m http.server 8080` (in the frontend folder)
   - Then open: http://localhost:8080

## 🚀 Usage

1. **Upload a PDF legal document** using the upload interface
2. **Wait for processing** (the document will be chunked and embedded)
3. **Start chatting** with your document!

## 📝 Note

- The server must be running for the frontend to work
- Make sure your `.env` file has valid API keys
- The first document upload may take a few moments to process

## 🐛 Troubleshooting

- **"GOOGLE_API_KEY not set"**: Make sure your `.env` file exists and has the key
- **Port 8000 already in use**: Change the port in the uvicorn command
- **Import errors**: Make sure all dependencies are installed (`pip install -r requirements.txt`)

