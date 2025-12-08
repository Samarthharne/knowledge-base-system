# .env File Setup Guide

## 📁 .env File Structure

Create a file named `.env` in your project root directory with this structure:

```env
# Google Gemini API Key (Required)
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

**That's it!** Only one API key is needed.

## 🔑 Where to Get Google Gemini API Key

### Google Gemini API Key (Required)

#### Why Use Google Gemini?
- ✅ **Free tier available** - No credit card required
- ✅ **More generous quota** - Better than typical LLM providers
- ✅ **Used for both chat and agents** - One key for everything
- ✅ **Cost effective** - Very affordable paid plans
- ✅ **Reliable quota** - More reliable than typical LLM providers

#### How to Get It:

1. **Visit**: https://makersuite.google.com/app/apikey
   - Or search: "Google AI Studio API key"

2. **Sign In**:
   - Use your Google account (Gmail account works)

3. **Create API Key**:
   - Click "Create API Key" button
   - Select "Create API key in new project" (or existing project)
   - Copy the generated key (starts with `AIza...`)

4. **Add to .env**:
   ```env
   GOOGLE_API_KEY=AIzaSyC...your_key_here
   ```

#### Example Key Format:
```
GOOGLE_API_KEY=AIzaSyC1234567890abcdefghijklmnopqrstuvwxyz
```

---

## 📝 Complete .env File Example

Create a file named `.env` in your project root:

```env
# ============================================
# Legal Document RAG Chat - Environment Variables
# ============================================
# Only Google Gemini API Key is required
# ============================================

# Google Gemini API Key (Required)
# Get from: https://makersuite.google.com/app/apikey
GOOGLE_API_KEY=AIzaSyC1234567890abcdefghijklmnopqrstuvwxyz
```

## 🎯 Setup

### Required Setup:
```env
GOOGLE_API_KEY=your_google_key_here
```
- ✅ Free tier available
- ✅ No credit card needed
- ✅ Works for chat and agents
- ✅ Only key you need!

## 📍 File Location

Your `.env` file should be in:
```
project_root/
├── .env              ← Create this file here
├── app/
├── frontend/
├── requirements.txt
└── README.md
```

## ✅ Verification Steps

### 1. Check if .env exists:
```bash
# Windows PowerShell
Test-Path .env

# Should return: True
```

### 2. Verify key is loaded:
```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Google Key:', '✅ Set' if os.getenv('GOOGLE_API_KEY') else '❌ Not set')"
```

### 3. Test the setup:
```bash
python -c "from app.rag_chat import RAGChat; from app.vector_store import VectorStore; vs = VectorStore(); chat = RAGChat(vs); print('✅ Setup successful!')"
```

## 🔒 Security Notes

1. **Never commit .env to Git**:
   - `.env` is already in `.gitignore`
   - Never share your API keys publicly

2. **Keep keys secret**:
   - Don't share in screenshots
   - Don't post in public forums
   - Don't email keys

3. **Rotate keys if exposed**:
   - If you accidentally share a key, revoke it immediately
   - Generate a new key from Google AI Studio

## 💰 Cost Information

### Google Gemini:
- **Free Tier**: 60 requests/minute, generous quota
- **Paid**: Very affordable, pay-as-you-go
- **No Credit Card**: Required for free tier
- **Cost**: Free tier is very generous, paid plans are cheap

## 🆘 Troubleshooting

### "GOOGLE_API_KEY not found"
- ✅ Check `.env` file exists in project root
- ✅ Verify key is spelled correctly: `GOOGLE_API_KEY`
- ✅ Make sure there are no spaces around `=`
- ✅ Restart server after updating `.env`

### "Invalid API Key"
- ✅ Verify key at: https://makersuite.google.com/app/apikey
- ✅ Make sure key is active
- ✅ Try generating a new key

### Keys not loading
- ✅ Make sure `.env` is in project root (same folder as `app/`)
- ✅ Check for typos in variable name: `GOOGLE_API_KEY`
- ✅ Restart server after changes

## 📚 Quick Links

### Get API Key:
- **Google Gemini**: https://makersuite.google.com/app/apikey

### Manage Account:
- **Google AI Studio**: https://makersuite.google.com/

### Check Usage:
- **Google Cloud Console**: https://console.cloud.google.com/

## ✨ Summary

1. **Create `.env` file** in project root
2. **Get Google Gemini key** from: https://makersuite.google.com/app/apikey
3. **Add to .env**: `GOOGLE_API_KEY=your_key_here`
4. **Restart server** to load the key
5. **Done!** Chat and agents will use Google Gemini

**Only one API key needed - Google Gemini!** 🎉
