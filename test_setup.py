"""
Test script to verify the Recipe Chatbot setup
Run this to check if all dependencies are installed correctly
"""

def test_imports():
    """Test if all required packages are importable"""
    print("Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Error importing Streamlit: {e}")
        return False
    
    try:
        import pandas as pd
        print("✅ Pandas imported successfully")
    except ImportError as e:
        print(f"❌ Error importing Pandas: {e}")
        return False
    
    try:
        import openpyxl
        print("✅ Openpyxl imported successfully")
    except ImportError as e:
        print(f"❌ Error importing Openpyxl: {e}")
        return False
    
    try:
        import google.generativeai as genai
        print("✅ Google Generative AI imported successfully")
    except ImportError as e:
        print(f"❌ Error importing Google Generative AI: {e}")
        return False
    
    return True

def test_data_loading():
    """Test if sample data can be loaded"""
    print("\nTesting data loading...")
    
    try:
        import pandas as pd
        
        # Create sample data
        pantry_data = pd.DataFrame({
            'ingredient': ['chicken', 'tomato', 'rice'],
            'qty': [1.5, 2.0, 0.5],
            'unit': ['kg', 'kg', 'kg']
        })
        print("✅ Sample pantry data created successfully")
        
        # Test JSON parsing
        import json
        sample_recipe = json.dumps([
            {"ingredient": "chicken", "qty": 300, "unit": "g"},
            {"ingredient": "tomato", "qty": 100, "unit": "g"}
        ])
        parsed = json.loads(sample_recipe)
        print("✅ JSON parsing works correctly")
        
        return True
    except Exception as e:
        print(f"❌ Error in data loading test: {e}")
        return False

def main():
    print("=" * 50)
    print("Recipe Chatbot - Setup Verification")
    print("=" * 50)
    print()
    
    # Run tests
    imports_ok = test_imports()
    data_ok = test_data_loading()
    
    print("\n" + "=" * 50)
    if imports_ok and data_ok:
        print("✅ All tests passed!")
        print("\nYou're ready to run the chatbot:")
        print("  streamlit run recipe_chatbot.py")
    else:
        print("❌ Some tests failed. Please install missing dependencies:")
        print("  pip install -r requirements.txt")
    print("=" * 50)

if __name__ == "__main__":
    main()