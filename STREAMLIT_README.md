# 🍳 Cooking Chatbot - Streamlit Frontend

Production-ready Streamlit application for the Cooking Chatbot system with full integration to FastAPI backend.

## 📁 Project Structure

```
streamlit_app/
├── config.py                    # Configuration and constants
├── app.py                       # Main entry point
├── utils/
│   ├── __init__.py             # Package initialization
│   ├── api_client.py           # HTTP client for backend API
│   └── auth.py                 # Authentication utilities
├── components/
│   ├── __init__.py             # Package initialization
│   ├── auth_forms.py           # Login/Register forms
│   ├── stats_cards.py          # Statistics display
│   └── meal_display.py         # Meal plan visualization
└── pages/
    ├── __init__.py             # Package initialization
    ├── home.py                 # Dashboard/home page
    ├── profile.py              # Profile management
    ├── pantry.py               # Pantry management
    ├── meal_plan.py            # Meal planning interface
    └── history.py              # View meal plan history
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- FastAPI backend running on `http://localhost:8000`
- Streamlit installed (`pip install streamlit`)

### Installation

```bash
# Navigate to project directory
cd /Users/sai/Documents/Chandproj/cooking_chatbot

# Activate virtual environment
source venv/bin/activate

# Install dependencies (if needed)
pip install streamlit pandas requests

# Start Streamlit app
streamlit run streamlit_app/app.py --server.port 8501
```

### Running Both Services

```bash
# Terminal 1: Start FastAPI backend
cd /path/to/cooking_chatbot
source venv/bin/activate
uvicorn api.main:app --reload --port 8000

# Terminal 2: Start Streamlit frontend
cd /path/to/cooking_chatbot
source venv/bin/activate
streamlit run streamlit_app/app.py --server.port 8501
```

Then open your browser:
- **Streamlit App**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

## 📚 Module Documentation

### `config.py`
**Purpose**: Centralized configuration and constants

**Contents**:
- API configuration (base URL, timeout)
- App settings (name, layout, sidebar state)
- Session state keys
- Planning options (modes, meals, activity levels, goals, diet types)
- UI strings and error messages
- Success messages

**Usage**:
```python
from config import PLANNING_MODES, DEFAULT_MEALS, ERROR_MESSAGES

mode = PLANNING_MODES["hybrid"]  # Get friendly mode name
meals = DEFAULT_MEALS  # Get default meals
error_msg = ERROR_MESSAGES["login_failed"]  # Get error message
```

### `utils/api_client.py`
**Purpose**: HTTP client for backend communication

**Key Methods**:
- **Authentication**: `register()`, `login()`, `get_current_user()`
- **Profile**: `get_profile()`, `update_profile()`, `calculate_targets()`
- **Pantry**: `get_pantry()`, `add_pantry_item()`, `bulk_add_pantry()`, `delete_pantry_item()`, `clear_pantry()`
- **Planning**: `create_meal_plan()`, `get_plan_history()`

**Usage**:
```python
from utils import get_client

client = get_client(token=st.session_state.token)
result = client.get_profile()

if result["success"]:
    profile = result["data"]
else:
    error = result["error"]
```

### `utils/auth.py`
**Purpose**: Authentication and session management utilities

**Key Functions**:
- `init_session_state()` - Initialize session variables
- `is_authenticated()` - Check authentication status
- `set_token()` - Store auth token and user info
- `clear_session()` - Logout (clear all data)
- `require_auth()` - Protect pages (redirect if not authenticated)

**Usage**:
```python
from utils import require_auth, is_authenticated

require_auth()  # Protect page

if is_authenticated():
    st.write(f"Hello, {st.session_state.user_name}")
```

### `components/auth_forms.py`
**Purpose**: Reusable login and registration forms

**Functions**:
- `show_login_form()` - Display login form with email/password
- `show_register_form()` - Display registration form

**Usage**:
```python
from components import show_login_form, show_register_form

tab1, tab2 = st.tabs(["Login", "Register"])
with tab1:
    show_login_form()
with tab2:
    show_register_form()
```

### `components/stats_cards.py`
**Purpose**: Display statistics and metrics

**Functions**:
- `show_stats_cards()` - Display 3-column stat metrics
- `show_recent_plans()` - Display recent meal plans

**Usage**:
```python
from components import show_stats_cards, show_recent_plans

show_stats_cards()  # Show pantry, calorie target, meal plans count
show_recent_plans()  # Show recent 3 plans
```

### `components/meal_display.py`
**Purpose**: Display meal plans and metrics

**Functions**:
- `show_meal_assignments()` - Display meals grouped by type
- `show_metrics_cards()` - Display meal plan metrics (4 columns)
- `show_plan_details()` - Display complete plan with all details

**Usage**:
```python
from components import show_plan_details

if "meal_plan" in st.session_state:
    show_plan_details(st.session_state.meal_plan)
```

### `app.py`
**Purpose**: Main application entry point

**Structure**:
- `show_login_page()` - Display authentication interface
- `show_authenticated_page()` - Display main application with navigation
- `main()` - Route to appropriate page based on auth status

**Features**:
- Auto-rerun on successful login/logout
- Multi-page navigation via sidebar radio buttons
- User info display in sidebar
- Logout button in sidebar

### Page Modules

#### `pages/home.py` - Dashboard
**Features**:
- Welcome message
- Quick stats (pantry items, calorie targets, meal plans created)
- Recent meal plans preview
- Quick action buttons
- Tips section

#### `pages/profile.py` - Profile Management
**Features**:
- 4 tabs for different sections:
  1. Basic Info (read-only): name, email, member since
  2. Biometrics: age, sex, height, weight
  3. Activity & Goals: activity level, weight loss/gain goal, diet type
  4. Preferences: allergies, excluded ingredients, cuisines, prep time, budget
- Auto-calculate calorie targets button (Harris-Benedict formula)
- Manual calorie target override
- Save button to persist changes

#### `pages/pantry.py` - Pantry Management
**Features**:
- 3 tabs:
  1. View Pantry: Display items in table with delete buttons
  2. Add Item: Form to add single ingredient
  3. Bulk Upload: CSV file import with preview
- Delete individual items
- Clear entire pantry with confirmation
- CSV template example provided

#### `pages/meal_plan.py` - Meal Planning
**Features**:
- Configuration section:
  - Mode selector (Hybrid/Greedy/LLM Only)
  - Days slider (1-14)
  - Strict pantry mode toggle
  - Calorie tolerance slider
  - Multi-select meals
- Results display:
  - Metrics cards (status, mode, MAE, utilization)
  - Meal assignments grouped by meal type
  - Calories and portions per recipe
  - Planning explanation
  - Tips section
- Auto-save to history

#### `pages/history.py` - Meal Plan History
**Features**:
- List all past meal plans
- Expandable cards with full details
- Mode statistics summary
- "Reuse Config" button for quick regeneration
- Delete all history option (placeholder)

## 🔐 Authentication Flow

```
User lands on app
    ↓
Is authenticated?
    ├─ No  → Show Login/Register
    │         └─ Register/Login → Set token & user info → Redirect to Home
    └─ Yes → Show Main App
            └─ Sidebar with navigation & logout
```

## 📊 Session State Management

Session state keys defined in `config.py`:

```python
{
    "authenticated": bool,              # Auth status
    "token": str,                       # JWT token
    "user_id": int,                     # User ID
    "user_email": str,                  # User email
    "user_name": str,                   # User name
    "profile": dict,                    # Cached profile
    "pantry": list,                     # Cached pantry
    "meal_plan": dict,                  # Current meal plan
    "calculated_targets": dict,         # Temp calculated targets
    "profile_cache_time": datetime,     # Cache timestamp
    "pantry_cache_time": datetime,      # Cache timestamp
}
```

## 🌐 API Integration Points

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user info

### Profile Management
- `GET /profile` - Get user's profile
- `PUT /profile` - Update profile
- `POST /profile/calculate-targets` - Calculate calorie targets

### Pantry Management
- `GET /pantry` - Get all pantry items
- `POST /pantry` - Add single item
- `POST /pantry/bulk` - Add multiple items
- `DELETE /pantry/{item_id}` - Delete item
- `DELETE /pantry` - Clear pantry

### Meal Planning
- `POST /planning/plan` - Generate meal plan
- `GET /planning/history` - Get meal plan history

## 🎨 UI/UX Features

### Visual Hierarchy
- Clear page titles with emojis
- Organized tabs for complex sections
- Expandable cards for details
- Color-coded status indicators (green success, red error)

### User Feedback
- Success messages with ✓ checkmarks
- Error messages with clear details
- Loading spinners for async operations
- Progress indicators for long operations

### Forms & Validation
- Client-side validation
- Clear field labels
- Placeholder text for guidance
- Helpful descriptions
- Min/max constraints

### Responsive Design
- Multi-column layouts
- Container-aware sizing
- Mobile-friendly (Streamlit responsive)
- Full-width buttons for actions

## ⚙️ Configuration

### Environment Variables
```bash
# Optional: Override API base URL
export API_BASE_URL="http://custom-api.com:8000"

# Run Streamlit
streamlit run streamlit_app/app.py
```

### Streamlit Config File (~/.streamlit/config.toml)
```toml
[theme]
primaryColor = "#FF6B35"
backgroundColor = "#FFF8F3"
secondaryBackgroundColor = "#F0E6D2"
textColor = "#2D3142"
font = "sans serif"

[client]
showErrorDetails = true
```

## 🧪 Testing Workflows

### User Registration & Login
1. Click "Register" tab
2. Fill in full name, email, password
3. Verify passwords match
4. Click "Register"
5. Should auto-login and redirect to Home

### Profile Setup
1. Go to Profile page
2. Fill biometric data
3. Click "Calculate" button
4. Targets auto-populate
5. Click "Save Profile"
6. Verify toast message

### Pantry Management
1. Go to Pantry page
2. Add 3-4 items individually
3. Upload CSV with bulk items
4. Verify all items appear
5. Delete one item
6. Clear pantry

### Meal Planning
1. Go to Meal Plan page
2. Configure (mode, days, meals)
3. Click "Generate Plan"
4. Verify results appear
5. View history with new plan

## 🐛 Debugging

### Enable Streamlit Debug Mode
```bash
streamlit run streamlit_app/app.py --logger.level=debug
```

### Check Session State
```python
import streamlit as st
st.write(st.session_state)
```

### View API Requests/Responses
```python
from utils import get_client
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Performance Optimization

### Caching Strategies
- User profile cached with timestamp
- Pantry cached with invalidation
- Default meals data cached
- API client reused globally

### Page Loading
- Lazy load page modules
- Don't refresh on reruns unnecessarily
- Use spinners to indicate loading
- Cache expensive computations

## 🚀 Deployment

### Local Development
```bash
streamlit run streamlit_app/app.py --server.port 8501
```

### Streamlit Cloud
```bash
# Create .streamlit/secrets.toml
api_base_url = "https://api.example.com"

# Deploy
streamlit cloud deploy
```

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY streamlit_app/ .
CMD ["streamlit", "run", "app.py"]
```

## 📝 Notes

- All API calls include JWT token authentication
- Error messages are user-friendly and informative
- Session state persists across page navigations
- Logout clears all sensitive data immediately
- Streamlit reruns entire script on interaction (design carefully)

## 🤝 Contributing

When adding new features:
1. Create new component in `components/` if reusable UI
2. Create new page in `pages/` if new section
3. Add constants to `config.py` if new options
4. Update this README with documentation

---

**Built with ❤️ using Streamlit & FastAPI**
