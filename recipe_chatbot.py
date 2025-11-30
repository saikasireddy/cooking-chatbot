import streamlit as st
import pandas as pd
import json
import google.generativeai as genai

# ============================================================================
# CONFIGURATION: Set your API key here
# ============================================================================
HARDCODED_API_KEY = ""  # Put your Gemini API key here  # Put your API key here: "AIza..."
# ============================================================================

st.set_page_config(page_title="Recipe Chatbot", page_icon="🍳", layout="wide")

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False

st.title("🍳 Recipe Chatbot")

# Sidebar
with st.sidebar:
    st.header("⚙️ Setup")
    
    # API Key
    if HARDCODED_API_KEY:
        api_key = HARDCODED_API_KEY
        st.success("✅ Using API key from code")
    else:
        api_key = st.text_input("Google Gemini API Key", type="password")
    
    if not api_key:
        st.warning("⚠️ Please add your API key in the code (line 11)")
        st.info("Get free key: https://makersuite.google.com/app/apikey")
    
    st.divider()
    
    # File uploads
    st.header("📁 Upload Files")
    pantry_file = st.file_uploader("Pantry CSV", type=['csv'])
    recipes_file = st.file_uploader("Recipes XLSX", type=['xlsx'])
    
    if st.button("🔄 Load Data", type="primary"):
        if pantry_file and recipes_file and api_key:
            try:
                # Load pantry
                pantry_df = pd.read_csv(pantry_file)
                
                # Load recipes - convert everything to string to avoid type issues
                recipes_df = pd.read_excel(recipes_file, dtype=str)
                
                # Store in session
                st.session_state.pantry_df = pantry_df
                st.session_state.recipes_df = recipes_df
                st.session_state.api_key = api_key
                st.session_state.data_loaded = True
                
                st.success("✅ Data loaded!")
                st.info(f"Pantry: {len(pantry_df)} items")
                st.info(f"Recipes: {len(recipes_df)} recipes")
                
            except Exception as e:
                st.error(f"Error: {str(e)}")
        else:
            st.warning("Please upload files and set API key!")

# Main chat area
if st.session_state.data_loaded:
    
    # Show example
    if len(st.session_state.messages) == 0:
        st.info("💡 Example: 'There are 3 people who want breakfast: 300cal, 400cal, 700cal. Give me 3 recipes.'")
    
    # Display messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about recipes..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("🤔 Thinking..."):
                try:
                    # Configure Gemini
                    genai.configure(api_key=st.session_state.api_key)
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    
                    # Create simple prompt with ALL data
                    pantry_text = st.session_state.pantry_df.to_string(index=False)
                    recipes_text = st.session_state.recipes_df.head(50).to_string(index=False)  # First 50 recipes as sample
                    
                    full_prompt = f"""You are a helpful recipe assistant.

AVAILABLE PANTRY INGREDIENTS:
{pantry_text}

SAMPLE RECIPES (showing first 50):
{recipes_text}

USER QUESTION:
{prompt}

INSTRUCTIONS:
1. Suggest recipes that use ingredients from the pantry
2. Match calorie requirements if mentioned
3. Give detailed cooking instructions
4. Include nutritional benefits
5. Use markdown formatting with headers and bullet points

Respond to the user's question:"""
                    
                    # Get response
                    response = model.generate_content(full_prompt)
                    answer = response.text
                    
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    
                except Exception as e:
                    error_msg = f"Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    # Clear button
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

else:
    st.info("👈 Please upload your data files in the sidebar and click 'Load Data'")
    
    st.markdown("""
    ### Quick Start:
    
    1. **Set API Key** - Add your Gemini API key on line 11 of the code
    2. **Upload Files** - Upload your pantry CSV and recipes XLSX
    3. **Load Data** - Click the "Load Data" button
    4. **Ask Questions** - Start chatting!
    
    ### Example Query:
    ```
    There are 3 people who want breakfast:
    - Person 1: 300 calories
    - Person 2: 400 calories  
    - Person 3: 700 calories
    
    Give me 3 different recipes from my pantry.
    ```
    """)