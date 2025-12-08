#!/bin/bash
echo "Starting Legal Document RAG Chat Server..."
echo ""
echo "Make sure you have:"
echo "1. Created a virtual environment"
echo "2. Installed dependencies (pip install -r requirements.txt)"
echo "3. Set up your .env file with GOOGLE_API_KEY"
echo ""
python -m uvicorn app.main:app --reload

