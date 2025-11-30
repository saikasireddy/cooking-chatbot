"""
Configuration and constants for the Streamlit app.
"""

import os

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_TIMEOUT = 30

# App Configuration
APP_NAME = "🍳 Cooking Chatbot"
APP_ICON = "🍳"
PAGE_LAYOUT = "wide"
SIDEBAR_STATE = "expanded"

# Session State Keys
SESSION_KEYS = {
    "authenticated": "authenticated",
    "token": "token",
    "user_id": "user_id",
    "user_email": "user_email",
    "user_name": "user_name",
    "profile": "profile",
    "pantry": "pantry",
    "meal_plan": "meal_plan",
    "calculated_targets": "calculated_targets",
    "profile_cache_time": "profile_cache_time",
    "pantry_cache_time": "pantry_cache_time",
}

# Meal Planning Options
PLANNING_MODES = {
    "hybrid": "Hybrid (Optimized with math)",
    "greedy": "Greedy (Fast)",
    "llm_only": "LLM Only (AI-based)"
}

MEAL_OPTIONS = ["breakfast", "lunch", "dinner"]
ACTIVITY_LEVELS = {
    "low": "Low (Sedentary)",
    "moderate": "Moderate (Regular exercise)",
    "high": "High (Very active)"
}

GOALS = {
    "lose": "Lose weight",
    "maintain": "Maintain weight",
    "gain": "Gain weight"
}

DIET_TYPES = {
    "omnivore": "Omnivore",
    "vegetarian": "Vegetarian",
    "vegan": "Vegan",
    "pescatarian": "Pescatarian"
}

UNITS = ["g", "kg", "ml", "L", "pieces", "tbsp", "tsp", "cup", "oz", "lb"]

# Planning Defaults
DEFAULT_DAYS = 1
DEFAULT_MODE = "hybrid"
DEFAULT_MEALS = ["breakfast", "lunch", "dinner"]
DEFAULT_DELTA_CALORIES = 50
DEFAULT_STRICT_PANTRY = True

# Calorie Defaults
DEFAULT_BREAKFAST_CALORIES = 400
DEFAULT_LUNCH_CALORIES = 600
DEFAULT_DINNER_CALORIES = 700

# UI Strings
UI_STRINGS = {
    "welcome_title": "🍳 Cooking Chatbot",
    "welcome_subtitle": "Your personal meal planning assistant",
    "logged_in_as": "Logged in as",
    "login": "Login",
    "register": "Register",
    "logout": "Logout",
    "save": "Save",
    "create": "Create",
    "delete": "Delete",
    "cancel": "Cancel",
    "loading": "Loading...",
    "success": "Success!",
    "error": "Error",
    "warning": "Warning",
}

# API Error Messages
ERROR_MESSAGES = {
    "login_failed": "Login failed. Please check your credentials.",
    "register_failed": "Registration failed. Email might already be registered.",
    "profile_load_failed": "Failed to load profile.",
    "profile_save_failed": "Failed to save profile.",
    "pantry_load_failed": "Failed to load pantry.",
    "pantry_save_failed": "Failed to save pantry item.",
    "plan_failed": "Failed to generate meal plan.",
    "api_error": "API error occurred. Please try again.",
}

# Success Messages
SUCCESS_MESSAGES = {
    "login": "✓ Logged in successfully!",
    "register": "✓ Account created successfully!",
    "profile_saved": "✓ Profile saved successfully!",
    "item_added": "✓ Item added to pantry!",
    "item_deleted": "✓ Item deleted!",
    "plan_created": "✓ Meal plan generated!",
    "pantry_cleared": "✓ Pantry cleared!",
}
