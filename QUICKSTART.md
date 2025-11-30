# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Get Your Free API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with Google
3. Click "Create API Key"
4. Copy the key

### Step 3: Run the App
```bash
streamlit run recipe_chatbot.py
```

## 📝 First Time Setup

1. **Launch the app** - Run the command above
2. **Enter API Key** - Paste your Gemini API key in the sidebar
3. **Upload Files** - Upload your data files:
   - `pantry_010.csv`
   - `recipes.xlsx`
   - `synonyms.csv` (optional)
   - `unit_conversions.csv` (optional)
4. **Click "Load Data"** - Initialize the chatbot
5. **Start Chatting!** - Ask your first question

## 💡 Example First Query

Try this:
```
There are 3 people who want to eat breakfast:
- Person 1: 300 calories
- Person 2: 400 calories  
- Person 3: 700 calories

Based on my pantry ingredients, give me 3 different breakfast 
items with preparation instructions and health benefits.
```

## 🎯 Tips for Best Results

1. **Be Specific**: Include number of people, calorie targets, and meal type
2. **Mention Preferences**: Add dietary restrictions or preferences
3. **Ask Follow-ups**: You can ask for variations or substitutions
4. **Try Different Queries**: Experiment with different phrasings

## 🔧 Troubleshooting

**App won't start?**
```bash
# Make sure you're in the correct directory
cd /path/to/recipe_chatbot
# Install dependencies again
pip install -r requirements.txt --upgrade
```

**API Key Error?**
- Check that you copied the entire key
- Make sure you're using a valid Gemini API key
- Try generating a new key

**Data Loading Error?**
- Verify file formats match the specification in README.md
- Check for any special characters in CSV files
- Ensure XLSX file is not corrupted

## 📚 Learn More

- Full documentation: See README.md
- Data formats: Check the README for detailed specifications
- API documentation: [Google Gemini Docs](https://ai.google.dev/docs)

---

Happy Cooking! 🍳