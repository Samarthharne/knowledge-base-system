# Troubleshooting Upload Issues

## Issue: "Uploading and processing document..." Stuck

If the upload is stuck, here are steps to fix it:

### 1. Check Browser Console
- Press `F12` to open Developer Tools
- Go to "Console" tab
- Look for any red error messages
- Share the error if you see one

### 2. Check Backend Server
Make sure the backend is running:
```bash
# Check if server is running
curl http://localhost:8000
```

### 3. Common Issues & Solutions

#### Issue: Server Not Running
**Solution**: Start the server
```bash
python -m uvicorn app.main:app --reload
```

#### Issue: CORS Error
**Solution**: Backend has CORS enabled, but if you see CORS errors:
- Make sure you're accessing frontend from `http://localhost:8080` (not `file://`)
- Check backend is running on port 8000

#### Issue: PDF Processing Error
**Solution**: 
- Make sure the PDF is not corrupted
- Try a different PDF file
- Check if PDF has text (not just images)

#### Issue: Timeout
**Solution**: 
- Large PDFs take longer to process
- Wait up to 2 minutes for large files
- Check browser console for timeout errors

### 4. Test Upload Manually

Test the upload endpoint directly:
```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@your_document.pdf"
```

### 5. Check Server Logs

Look at the terminal where the server is running for error messages.

### 6. Verify Environment

Make sure `.env` file exists with:
```
GOOGLE_API_KEY=your_key_here
```

### 7. Restart Everything

1. Stop the backend server (Ctrl+C)
2. Restart: `python -m uvicorn app.main:app --reload`
3. Refresh the browser
4. Try uploading again

### 8. Check File Size

Very large PDFs (>50MB) might timeout. Try with a smaller file first.

### 9. Enable Debug Mode

Open browser console and check:
- Network tab: See if request is pending or failed
- Console tab: Look for JavaScript errors

### 10. Quick Fixes Applied

✅ Added timeout handling (2 minutes)
✅ Better error messages
✅ Improved error handling in backend
✅ Added file cleanup on errors

## Still Having Issues?

1. Check browser console (F12)
2. Check server terminal for errors
3. Try a different PDF file
4. Restart both frontend and backend servers

