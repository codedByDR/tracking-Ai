# API Quick Reference Card

**Print this page and keep it handy!** 📋

---

## 🚀 Getting Started (30 seconds)

```bash
# 1. Get FREE Groq API key
# Visit: https://console.groq.com/keys (no credit card needed)
# Copy your API key

# 2. Setup backend
cd workplace-ai/backend
cp .env.example .env
# Edit .env and paste: GROQ_API_KEY=gsk_...your_key...

# 3. Install & run
pip install -e .
uvicorn app.main:app --reload

# 4. Run frontend (new terminal)
cd workplace-ai/frontend
pip install nicegui
python main.py
```

**Opening Browser**:
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:8080
- Nila Chat: http://localhost:8080/nila

---

## 🤖 Nila Chatbot API

### Text Chat
```bash
curl -X POST http://localhost:8000/api/v1/nila/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I create a request?"}'
```

**Response**:
```json
{
  "reply": "I can help! Click Create Request...",
  "intent": "CREATE_REQUEST",
  "avatar_emotion": "happy",
  "suggested_action": {...}
}
```

### Image Analysis
```bash
curl -X POST http://localhost:8000/api/v1/nila/image-analyze \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "base64_encoded_image_here"}'
```

### Health Check
```bash
curl http://localhost:8000/api/v1/nila/health
```

### Info
```bash
curl http://localhost:8000/api/v1/nila/info
```

---

## 📊 Code Quality Checker API

### Analyze Code String
```bash
curl -X POST http://localhost:8000/api/v1/quality/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code": "for i in range(len(x)):\n    print(x[i])",
    "file_name": "test.py"
  }'
```

**Returns Quality Score (0-100)**:
- 80-100: Excellent
- 60-79: Good
- 40-59: Fair
- Below 40: Poor

### Upload Python File
```bash
curl -X POST http://localhost:8000/api/v1/quality/analyze-file \
  -F "file=@your_file.py"
```

### Health Check
```bash
curl http://localhost:8000/api/v1/quality/health
```

---

## 📝 Request Management API

### Create Request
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

### List All Requests
```bash
curl -X GET "http://localhost:8000/api/v1/requests?status=Submitted&priority=High" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Get Request Detail
```bash
curl -X GET http://localhost:8000/api/v1/requests/1 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Update Request
```bash
curl -X PUT http://localhost:8000/api/v1/requests/1 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"description": "Updated description"}'
```

### Delete Request
```bash
curl -X DELETE http://localhost:8000/api/v1/requests/1 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## ✅ Approval Workflow API

### Create Approval (Approve/Reject)
```bash
curl -X POST http://localhost:8000/api/v1/approvals \
  -H "Authorization: Bearer APPROVER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": 1,
    "status": "approved",
    "comments": "Looks good, approved!"
  }'
```

### List Pending Approvals
```bash
curl -X GET http://localhost:8000/api/v1/approvals?status=pending \
  -H "Authorization: Bearer APPROVER_TOKEN"
```

### Get Approval Detail
```bash
curl -X GET http://localhost:8000/api/v1/approvals/1 \
  -H "Authorization: Bearer APPROVER_TOKEN"
```

---

## 🔶 Fulfillment API

### Create Fulfillment
```bash
curl -X POST http://localhost:8000/api/v1/fulfillments \
  -H "Authorization: Bearer HANDLER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": 1,
    "notes": "Email setup complete, VPN access granted"
  }'
```

### Update Fulfillment
```bash
curl -X PUT http://localhost:8000/api/v1/fulfillments/1 \
  -H "Authorization: Bearer HANDLER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "fulfilled"}'
```

---

## 📊 Reports API

### Request Summary
```bash
curl http://localhost:8000/api/v1/reports/summary
```

### Requests by Status
```bash
curl http://localhost:8000/api/v1/reports/by-status
```

### Requests by Priority
```bash
curl http://localhost:8000/api/v1/reports/by-priority
```

---

## 📚 Available Variables

### Request Types
- System Access
- Equipment
- Facilities
- General Services

### Statuses
- Submitted
- Under Review
- Approved
- Rejected
- Fulfilled
- Closed
- Cancelled

### Priorities
- Low
- Medium
- High
- Critical

### User Roles
- Employee
- Approver
- Handler
- Admin

### Intents (Nila)
- CREATE_REQUEST
- TRACK_REQUEST
- APPROVAL_ACTION
- REQUEST_TYPE_INQUIRY
- HELP
- GENERAL

---

## ⚙️ Environment Variables

```env
# REQUIRED: At least one API key
GROQ_API_KEY=gsk_...  # FREE, Recommended
OPENAI_API_KEY=sk_...  # Alternative

# OPTIONAL
ELEVEN_LABS_API_KEY=...  # For voice

# Database
DATABASE_URL=sqlite:///./tracking_ai.db
# OR: postgresql://user:pass@localhost:5432/tracking_ai

# Settings
DEBUG=True
SECRET_KEY=your_secret_key
```

---

## 🔗 Useful Links

| Resource | URL |
|----------|-----|
| **Groq Console** | https://console.groq.com/keys |
| **API Docs** | http://localhost:8000/docs |
| **FastAPI** | https://fastapi.tiangolo.com |
| **NiceGUI** | https://nicegui.io |
| **Anthropic** | https://www.anthropic.com |

---

## 🆘 Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success ✅ |
| 201 | Created ✅ |
| 400 | Bad Request (check your data) |
| 401 | Unauthorized (missing/invalid token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found (resource doesn't exist) |
| 500 | Server Error |

---

## 💡 Pro Tips

1. **Save your token** after login (lasts 30 min)
   ```bash
   TOKEN=$(curl ... | jq -r '.access_token')
   # Use: -H "Authorization: Bearer $TOKEN"
   ```

2. **Pretty print JSON** responses
   ```bash
   curl ... | jq '.'
   ```

3. **Watch requests in real-time**
   ```bash
   curl -v http://localhost:8000/api/v1/...
   ```

4. **Test with files**
   ```bash
   curl -F "file=@mycode.py" http://localhost:8000/api/v1/quality/analyze-file
   ```

5. **Use environment variables** for BASE_URL
   ```bash
   BASE_URL="http://localhost:8000"
   curl $BASE_URL/api/v1/nila/health
   ```

---

## 🔓 Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `Connection refused :8000` | Start backend: `uvicorn app.main:app --reload` |
| `Path /api/v1/... not found` | Check typo in URL or API path |
| `401 Unauthorized` | Add `-H "Authorization: Bearer TOKEN"` |
| `LLM API not configured` | Add `GROQ_API_KEY` to `.env` |
| `Port already in use` | Use different port: `--port 8001` |

---

## 📞 Need Help?

1. **Check Docs**: http://localhost:8000/docs
2. **Read QUICK_START.md** in project root
3. **Review examples.py** for working code
4. **Check health endpoints**:
   ```bash
   curl http://localhost:8000/api/v1/nila/health
   curl http://localhost:8000/api/v1/quality/health
   ```

---

**Keep this card handy! Print and stick to your monitor 🖥️**

*Version 1.0.0 | Last Updated: March 10, 2026*
