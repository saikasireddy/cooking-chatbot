# Cooking Chatbot - Production Ready

A production-grade meal planning application with AI-powered recipe suggestions, MILP optimization, and user authentication.

## Features

✅ **User Authentication** - Secure JWT-based authentication
✅ **Meal Planning** - Greedy and MILP-based optimizers
✅ **AI Recipe Suggestions** - Powered by Google Gemini API
✅ **Pantry Management** - Track ingredients and quantities
✅ **User Profiles** - Personalized calorie targets and preferences
✅ **RESTful API** - FastAPI backend with auto-generated docs
✅ **Production Logging** - Structured logging with loguru
✅ **Database** - SQLite (easily migrate to PostgreSQL)

---

## Quick Start

### 1. Install Dependencies

```bash
cd cooking_chatbot
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your Gemini API key
# The file already has a dummy key - replace it with your real one if needed
```

### 3. Initialize Database

```bash
python scripts/init_db.py
```

### 4. Create Demo User

```bash
python scripts/create_demo_user.py
```

This creates a demo account:
- **Email**: `demo@cookingapp.com`
- **Password**: `demo123`

### 5. Start the API

```bash
uvicorn api.main:app --reload
```

API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## API Endpoints

### Authentication

- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user info
- `POST /auth/logout` - Logout

### Meal Planning

- `POST /planning/plan` - Generate meal plan
- `POST /planning/validate` - Validate plan configuration
- `GET /planning/history` - Get user's meal plan history

### Health

- `GET /health` - Health check
- `GET /` - API information

---

## Testing the API

### 1. Register a User (or use demo user)

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123",
    "full_name": "Test User"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo@cookingapp.com&password=demo123"
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### 3. Create Meal Plan

```bash
curl -X POST "http://localhost:8000/planning/plan" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "hybrid",
    "strict_pantry": true,
    "delta_calories": 50,
    "days": 1,
    "meals": ["breakfast", "lunch", "dinner"]
  }'
```

---

## Project Structure

```
cooking_chatbot/
├── config/                  # Configuration management
│   ├── settings.py         # Pydantic settings
│   └── logging_config.py   # Logging setup
├── db/                     # Database layer
│   ├── models.py          # SQLAlchemy models
│   └── database.py        # DB connection
├── auth/                   # Authentication
│   ├── security.py        # Password hashing, JWT
│   ├── schemas.py         # Pydantic models
│   └── dependencies.py    # FastAPI dependencies
├── api/                    # FastAPI application
│   ├── main.py            # Main app
│   └── routes/            # API endpoints
│       ├── auth.py
│       ├── planning.py
│       └── health.py
├── services/               # Business logic
│   └── llm_service.py     # Gemini API wrapper
├── meal_planner/           # Optimization logic
│   ├── data_utils.py      # Data loading
│   ├── planners.py        # Greedy planner
│   ├── milp_model.py      # MILP solver
│   └── metrics.py         # Performance metrics
├── scripts/                # Utility scripts
│   ├── init_db.py         # Database init
│   └── create_demo_user.py # Demo data
├── logs/                   # Log files (gitignored)
├── .env                    # Environment variables (gitignored)
├── .env.example            # Template
├── .gitignore             # Git ignore rules
└── requirements.txt        # Dependencies
```

---

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | *required* |
| `DATABASE_URL` | Database connection string | `sqlite:///./cooking_app.db` |
| `SECRET_KEY` | JWT secret key | *required* |
| `ENVIRONMENT` | Environment (development/production) | `development` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT expiry time | `1440` (24 hours) |

---

## Development

### Run Tests

```bash
pytest tests/ -v --cov=. --cov-report=html
```

### Format Code

```bash
black cooking_chatbot/
```

### Type Checking

```bash
mypy cooking_chatbot/
```

### Reset Database

```bash
python scripts/init_db.py --reset
```

**Warning**: This deletes all data!

---

## Architecture

### Authentication Flow

```
User → POST /auth/login → Verify password → Generate JWT → Return token
     ↓
Protected endpoints require: Authorization: Bearer <token>
     ↓
JWT decoded → User fetched from DB → Endpoint accessed
```

### Meal Planning Flow

```
User → POST /planning/plan
     ↓
Load user profile & pantry from DB
     ↓
Build meal requests (calorie targets)
     ↓
Run planner (greedy/hybrid/llm_only)
     ↓
MILP solver optimizes portions
     ↓
Compute metrics (calorie MAE, pantry utilization)
     ↓
Save plan to DB → Return to user
```

---

## Data Files

Place these in `/Users/sai/Documents/Chandproj/`:

- `recipes.xlsx` - Recipe database
- `synonyms.csv` - Ingredient synonyms
- `unit_conversions.csv` - Unit conversions
- `profiles_100.csv` - User profiles (for testing)
- `pantry_005/` - Sample pantry files

---

## Logging

Logs are written to:
- **Console**: Colored output with full stack traces
- **File**: `logs/app_YYYY-MM-DD.log` (daily rotation, 30-day retention)
- **Errors**: `logs/errors_YYYY-MM-DD.log` (90-day retention)

---

## Security Features

✅ Password hashing with bcrypt
✅ JWT token authentication
✅ Environment variable management
✅ SQL injection protection (SQLAlchemy ORM)
✅ Input validation (Pydantic)
✅ CORS configuration
✅ Request logging

---

## Troubleshooting

### Database Locked Error

SQLite doesn't handle concurrent writes well. For production, migrate to PostgreSQL:

```python
# In .env
DATABASE_URL=postgresql://user:password@localhost/cooking_db
```

### API Key Error

```
pydantic_core._pydantic_core.ValidationError: gemini_api_key
```

**Solution**: Add `GEMINI_API_KEY` to your `.env` file

### Import Errors

```
ModuleNotFoundError: No module named 'config'
```

**Solution**: Run commands from the `cooking_chatbot/` directory

---

## Future Enhancements

- [ ] Streamlit UI with authentication
- [ ] Docker containerization
- [ ] PostgreSQL migration
- [ ] Recipe recommendations based on history
- [ ] Shopping list generation
- [ ] Nutrition tracking
- [ ] Multi-language support

---

## License

MIT License

## Support

For issues, please check:
- API Docs: http://localhost:8000/docs
- Logs: `logs/app_*.log`
- Health Check: http://localhost:8000/health

---

**Built with**: FastAPI, SQLAlchemy, Gemini AI, PuLP (MILP solver)
