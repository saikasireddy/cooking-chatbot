# API Key Configuration Guide

You have **3 options** to provide your Google Gemini API key:

## Option 1: Hardcode in the Code (Easiest for Testing)

1. Open `recipe_chatbot.py` in any text editor
2. Find this line at the top (around line 11):
   ```python
   HARDCODED_API_KEY = ""  # Put your API key here
   ```
3. Add your API key:
   ```python
   HARDCODED_API_KEY = "AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   ```
4. Save the file
5. Run the app - it will automatically use this key!

**Pros:** 
- ✅ Very simple, no need to enter key each time
- ✅ Good for personal use

**Cons:**
- ⚠️ Don't share this file publicly with your key in it
- ⚠️ Not recommended if you're sharing the code

---

## Option 2: Environment Variable (Recommended for Development)

### On Mac/Linux:
```bash
# Set temporarily (current terminal session only)
export GOOGLE_API_KEY="AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
streamlit run recipe_chatbot.py

# Or set permanently (add to ~/.bashrc or ~/.zshrc)
echo 'export GOOGLE_API_KEY="AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"' >> ~/.bashrc
source ~/.bashrc
```

### On Windows (Command Prompt):
```cmd
# Set temporarily
set GOOGLE_API_KEY=AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
streamlit run recipe_chatbot.py

# Set permanently
setx GOOGLE_API_KEY "AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### On Windows (PowerShell):
```powershell
# Set temporarily
$env:GOOGLE_API_KEY="AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
streamlit run recipe_chatbot.py

# Set permanently
[System.Environment]::SetEnvironmentVariable('GOOGLE_API_KEY', 'AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'User')
```

**Pros:**
- ✅ More secure than hardcoding
- ✅ Can share code without exposing key
- ✅ Works across multiple sessions

---

## Option 3: Enter in UI (Good for Demos)

1. Run the app: `streamlit run recipe_chatbot.py`
2. Enter your API key in the sidebar text field
3. The key is stored only for that session

**Pros:**
- ✅ Most secure for shared computers
- ✅ Easy to change keys

**Cons:**
- ❌ Must enter every time you start the app

---

## Getting Your API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (looks like: `AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)

**Free Tier Limits:**
- 60 requests per minute
- Perfect for personal use!

---

## Which Option Should I Choose?

| Use Case | Recommended Option |
|----------|-------------------|
| Personal use, testing locally | Option 1 (Hardcode) |
| Development, sharing code | Option 2 (Environment Variable) |
| Demo on shared computer | Option 3 (UI Input) |
| Production deployment | Option 2 (Environment Variable) |

---

## Verifying Your Setup

After configuring your API key using any option above, run:

```bash
streamlit run recipe_chatbot.py
```

You should see one of these messages in the sidebar:
- ✅ "Using hardcoded API key from code"
- ✅ "Using API key from environment variable"
- Or the API key input field if neither is set

---

## Troubleshooting

**Problem:** "Please enter your Gemini API key"
- Check that you've set the key correctly
- For hardcoded: Make sure you saved the file after editing
- For environment variable: Restart your terminal after setting

**Problem:** API errors when chatting
- Verify your API key is correct (copy-paste from Google AI Studio)
- Check you're not exceeding rate limits (60 requests/minute)
- Make sure your API key hasn't been revoked

**Problem:** Key not loading from environment variable
- Restart your terminal/IDE
- Check spelling: `GOOGLE_API_KEY` (case-sensitive)
- Try hardcoding temporarily to verify the key works

---

## Security Best Practices

1. **Never commit API keys to Git**
   ```bash
   # Add to .gitignore if hardcoding:
   echo "recipe_chatbot.py" >> .gitignore  # Only if you put key in code
   ```

2. **Rotate keys regularly**
   - Create new keys periodically
   - Delete old keys from Google AI Studio

3. **Use environment variables for production**
   - Most secure method
   - Easy to manage across deployments

4. **Monitor usage**
   - Check [Google AI Studio](https://makersuite.google.com/app/apikey) for usage stats
   - Watch for unexpected spikes

---

## Quick Start Example

**Fastest way to get started:**

1. Edit `recipe_chatbot.py` line 11:
   ```python
   HARDCODED_API_KEY = "paste_your_key_here"
   ```

2. Run:
   ```bash
   streamlit run recipe_chatbot.py
   ```

3. Upload your data files and start chatting!

That's it! 🎉