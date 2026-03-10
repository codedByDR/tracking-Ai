# Workplace Request Management System - Quick Start Guide

**Status**: Implementation Phase ✅  
**Version**: 1.0.0  
**Last Updated**: March 10, 2026

---

## 🚀 Quick Start (5 Minutes)

### Prerequisites
- Python 3.11+
- PostgreSQL or SQLite3
- pip/poetry

### 1. Clone & Setup Backend

```bash
cd workplace-ai/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# Copy environment template and configure
cp .env.example .env
# Edit .env and add your API keys (see below)
```

### 2. Configure API Keys

**Edit `.backend/.env`**:
```
# REQUIRED: At least one LLM API key
GROQ_API_KEY=your_groq_api_key_here
# OR
OPENAI_API_KEY=your_openai_api_key_here

# OPTIONAL: For voice synthesis
ELEVEN_LABS_API_KEY=your_eleven_labs_key

# Database
DATABASE_URL=sqlite:///./tracking_ai.db
# OR for PostgreSQL:
# DATABASE_URL=postgresql://user:password@localhost:5432/tracking_ai
```

**Get Free API Keys**:
- **Groq** (RECOMMENDED - Free, Fast): https://console.groq.com/keys
- **OpenAI**: https://platform.openai.com/api-keys
- **Eleven Labs** (TTS - Optional): https://elevenlabs.io/

### 3. Run Backend

```bash
cd workplace-ai/backend

# Run migrations (if using PostgreSQL)
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

✅ Backend running: http://localhost:8000

**Test Nila Chatbot**:
```bash
curl -X POST http://localhost:8000/api/v1/nila/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I create a request?"}'
```

### 4. Setup & Run Frontend

```bash
cd workplace-ai/frontend

# Install NiceGUI
pip install nicegui httpx

# Start frontend
python main.py
```

✅ Frontend running: http://localhost:8080

---

## 📋 Feature Checklist

### Core Functionality
- [x] FastAPI Backend with JWT auth
- [x] NiceGUI Frontend with dashboards
- [x] Database models (User, Request, Approval, Fulfillment, AuditLog)
- [x] Request CRUD operations
- [x] Approval workflow
- [x] Request status tracking

### AI Features
- [x] **Nila Chatbot** (Text-based, ready for voice/image)
  - Text chat endpoint: `POST /api/v1/nila/chat`
  - Image analysis endpoint: `POST /api/v1/nila/image-analyze`
  - Intent detection (CREATE_REQUEST, TRACK_REQUEST, APPROVAL_ACTION, HELP)
  - Emotional responses

- [x] **Code Quality Checker**
  - Multi-dimensional analysis:
    - Complexity (McCabe)
    - Security (hardcoded secrets, SQL injection, eval/exec)
    - Performance (N+1 queries, blocking I/O)
    - Documentation (docstrings, type hints)
    - Style (PEP 8 compliance)
  - API endpoints:
    - `POST /api/v1/quality/analyze` (code string)
    - `POST /api/v1/quality/analyze-file` (upload .py file)
  - Quality scoring (0-100)
  - Actionable suggestions

### Dashboards
- [ ] Employee Dashboard (Create, Track requests)
- [ ] Approver Dashboard (Pending approvals queue)
- [ ] Handler Dashboard (Fulfillment queue)
- [ ] Admin Dashboard (User management, analytics)

### API Endpoints Ready

**Authentication**:
- `POST /api/v1/auth/login` - Get JWT token
- `POST /api/v1/auth/register` - Create account

**Requests**:
- `POST /api/v1/requests` - Create request
- `GET /api/v1/requests` - List requests (filterable)
- `GET /api/v1/requests/{id}` - Get request details
- `PUT /api/v1/requests/{id}` - Update request
- `DELETE /api/v1/requests/{id}` - Delete request

**Approvals**:
- `POST /api/v1/approvals` - Create approval (approve/reject)
- `GET /api/v1/approvals` - Get pending approvals
- `GET /api/v1/approvals/{id}` - Get approval details

**Nila Chatbot** (NEW):
- `POST /api/v1/nila/chat` - Text chat
- `POST /api/v1/nila/image-analyze` - Image analysis
- `GET /api/v1/nila/info` - Get Nila info
- `GET /api/v1/nila/health` - Health check

**Code Quality** (NEW):
- `POST /api/v1/quality/analyze` - Analyze Python code
- `POST /api/v1/quality/analyze-file` - Upload & analyze file
- `GET /api/v1/quality/health` - Health check

---

## 🔧 Configuration Guide

### API Key Priority
1. **Groq** (Fastest, FREE tier available)
   - No credit card required
   - Faster inference than OpenAI
   - Recommended for development

2. **OpenAI** (GPT-4, more capable)
   - Requires API key
   - Pay-as-you-go

3. **Eleven Labs** (Optional, for voice)
   - Text-to-speech service
   - Free tier available

### Database Options

**SQLite** (Default, for development):
```
DATABASE_URL=sqlite:///./tracking_ai.db
```

**PostgreSQL** (Production):
```
DATABASE_URL=postgresql://user:password@localhost:5432/tracking_ai

# Create database first:
psql -U postgres -c "CREATE DATABASE tracking_ai;"
```

---

## 📱 Using Nila Chatbot

### Text Chat Example
```bash
curl -X POST http://localhost:8000/api/v1/nila/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need system access",
    "user_id": "user123"
  }'
```

**Response**:
```json
{
  "reply": "I can help you with that! 📧 Would you like me to guide you through creating a system access request?",
  "intent": "CREATE_REQUEST",
  "suggested_action": {
    "screen": "Employee Dashboard",
    "element": "New Request Button",
    "hint": "Click 'Create Request' button"
  },
  "avatar_emotion": "happy"
}
```

### Image Analysis Example
```bash
# First, encode image to base64
base64 -i broken_keyboard.jpg > image_b64.txt

curl -X POST http://localhost:8000/api/v1/nila/image-analyze \
  -H "Content-Type: application/json" \
  -d "$(cat image_b64.txt | jq -R -s 'gsub("\n";"") | {image_base64: .}')"
```

---

## 🔍 Code Quality Checker

### Analyze Code String
```bash
curl -X POST http://localhost:8000/api/v1/quality/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code": "for i in range(len(mylist)):\n    print(mylist[i])",
    "file_name": "example.py"
  }'
```

**Response**:
```json
{
  "status": "success",
  "quality_score": 78,
  "issues_count": 2,
  "issues_critical": 0,
  "issues_major": 1,
  "issues_minor": 1,
  "issues": [
    {
      "type": "INEFFICIENT_LOOP",
      "severity": "MINOR",
      "message": "Inefficient loop using range(len())",
      "suggestion": "Use enumerate() or direct iteration instead"
    }
  ]
}
```

### Upload Python File
```bash
curl -X POST http://localhost:8000/api/v1/quality/analyze-file \
  -F "file=@app/main.py"
```

---

## 🧪 Testing

### Run Tests
```bash
cd workplace-ai/backend

# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=app
```

### Manual Testing

**1. Create Request** (Employee):
```bash
curl -X POST http://localhost:8000/api/v1/requests \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "System Access",
    "description": "Need email access",
    "justification": "New employee",
    "priority": "High",
    "requested_date": "2026-03-15"
  }'
```

**2. Approve Request** (Approver):
```bash
curl -X POST http://localhost:8000/api/v1/approvals \
  -H "Authorization: Bearer APPROVER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": 1,
    "status": "approved",
    "comments": "Looks good"
  }'
```

---

## 🐳 Docker Deployment

### Build & Run with Docker

```bash
# Build backend image
cd workplace-ai/backend
docker build -t workplace-backend .

# Run with Docker Compose
cd ../..
docker-compose up -d

# Check status
docker ps
docker-compose logs -f
```

**Docker Compose** (`docker-compose.yml`):
```yaml
version: '3.8'
services:
  backend:
    build: ./workplace-ai/backend
    ports:
      - "8000:8000"
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}
      - DATABASE_URL=postgresql://user:password@postgres:5432/tracking_ai
    depends_on:
      - postgres

  frontend:
    build: ./workplace-ai/frontend
    ports:
      - "8080:8080"

  postgres:
    image: postgres:15-alpine
    environment:
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=tracking_ai
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

---

## 📊 API Documentation

### Swagger UI
```
http://localhost:8000/docs
```

### ReDoc
```
http://localhost:8000/redoc
```

---

## 🐛 Troubleshooting

### "LLM API not configured"
**Solution**: Add `GROQ_API_KEY` or `OPENAI_API_KEY` to `.env`

### "Database connection error"
**Solution**: 
- Check `DATABASE_URL` in `.env`
- Ensure PostgreSQL is running (if used)
- For SQLite, ensure directory is writable

### "Port 8000 already in use"
**Solution**: 
```bash
# Run on different port
uvicorn app.main:app --port 8001
```

### Nila not responding
**Solution**:
1. Check API key is valid: `GET /api/v1/nila/health`
2. Verify API key has sufficient quota
3. Check token limit of code in your message

---

##📚 Next Steps

### Phase 2 - Complete Dashboards
- [ ] Build Employee Dashboard (create, track, export)
- [ ] Build Approver Dashboard (pending queue, approve/reject)
- [ ] Build Handler Dashboard (fulfill, close)
- [ ] Build Admin Dashboard (users, analytics)

### Phase 3 - Advanced Features
- [ ] Voice mode for Nila (Web Speech API + TTS)
- [ ] PDF/CSV export for requests
- [ ] Email notifications
- [ ] Advanced analytics
- [ ] Dark mode toggle

### Phase 4 - Deployment
- [ ] Setup CI/CD pipeline (GitHub Actions)
- [ ] Deploy to cloud (AWS/GCP/Azure)
- [ ] Setup monitoring & alerts
- [ ] User onboarding

---

## 📞 Support

For issues or questions:
1. Check API health: `/api/v1/nila/health`, `/api/v1/quality/health`
2. Review logs: `docker-compose logs -f`
3. Consult documentation: `PROJECT_PLAN.md`, `IMPLEMENTATION_GUIDE.md`

---

## 🎯 Performance & Best Practices

### Request Limits
- Max code size for analysis: 100KB
- Max image size for Nila: 5MB
- Chat message limit: 1000 chars
- API rate limit: 100 requests/minute (configurable)

### Optimization Tips
1. Use SQLite for dev, PostgreSQL for production
2. Enable GZIP compression (already configured)
3. Use async endpoints for long-running tasks
4. Cache frequently accessed data

### Security
- Never commit `.env` file
- Rotate API keys regularly
- Use HTTPS in production
- Implement CORS properly
- Validate all user inputs
- Use parameterized queries (SQLAlchemy ORM does this)

---

**Ready to start? Run the Quick Start commands above! 🚀**
