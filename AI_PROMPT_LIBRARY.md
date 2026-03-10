# AI Prompt Library - Quick Reference for Development

A curated collection of prompts optimized for GitHub Copilot, Claude, and ChatGPT to accelerate development of the Workplace Request Management System.

---

## 1. FastAPI Backend Prompts

### 1.1 Generate CRUD Endpoints

**Prompt**:
```
Generate FastAPI CRUD endpoints for the Request entity with these requirements:
- Model: Request(id, type, description, justification, priority, status, requester_id, created_at, due_date)
- Endpoints: POST (create), GET (list with filters), GET (by ID), PUT (update), DELETE
- Filters: status, requester_id, priority, created_date_range
- Auth: All endpoints require JWT token via Depends(verify_token)
- Validation: Use Pydantic RequestCreate, RequestUpdate schemas
- Error handling: Return appropriate HTTP status codes (201, 404, 403, 400)
Output as Python FastAPI route handler code with docstrings.
```

**Expected Output**: 150-200 lines of FastAPI code with:
- Route handlers
- Schema validation
- Error handling
- Documentation

### 1.2 Generate Authentication & Authorization Middleware

**Prompt**:
```
Create FastAPI middleware for JWT authentication with role-based authorization.
Requirements:
- Extract JWT token from Authorization header
- Verify token signature using secret key
- Extract user_id and role from token
- Create custom dependency: Depends(verify_token) for protected routes
- Support roles: Employee, Approver, Handler, Admin
- Return 401 if invalid token, 403 if insufficient permissions
- Add token refresh logic (optional)
Output as Python code with type hints and error messages.
```

### 1.3 Generate Database Query Functions

**Prompt**:
```
Generate SQLAlchemy query functions for the Request model.
Include:
1. get_request_by_id(session, request_id) → Request | None
2. get_requests_by_requester(session, requester_id, skip, limit) → List[Request]
3. get_requests_by_status(session, status, skip, limit) → List[Request]
4. get_requests_with_filters(session, filters: dict) → List[Request]
   - Filters: status, priority, requester_id, date_range
5. count_requests_by_status(session, requester_id) → dict
6. create_request(session, request_data: RequestCreate) → Request
7. update_request_status(session, request_id, new_status) → Request

Output as Python code with type hints and docstrings.
Include proper SQL joins for related entities (User, Approval).
```

### 1.4 Generate Request Status Flow Logic

**Prompt**:
```
Generate Python function to manage request status transitions.
Valid transitions:
- Submitted → Under Review (approver action)
- Under Review → Approved (approver action)
- Under Review → Rejected (approver action)
- Approved → Fulfilled (handler action)
- Fulfilled → Closed (admin action)
- Any status → Cancelled (special case)

Create:
1. is_valid_transition(current_status, new_status) → bool
2. update_status(request_id, new_status) → bool or raise exception
3. get_allowed_transitions(current_status) → List[str]
4. auto_calculate_due_date(request_type, priority) → date

Output as Python code with validation and error handling.
```

---

## 2. NiceGUI Frontend Prompts

### 2.1 Generate Dashboard Layout

**Prompt**:
```
Create NiceGUI page for Employee Request Dashboard with:
1. Header section with welcome message and user info
2. "Create New Request" button (prominent)
3. Request list table with columns: ID, Type, Status, Priority, Created, Due Date
4. Filters: Status dropdown, Priority checkbox group, Date range
5. Search box for request ID/description
6. Action buttons: View Details, Edit (if Submitted), Export PDF
7. Statistics cards: Total Requests, Pending, Approved, Fulfilled
8. Notification panel (sticky)

Layout requirements:
- Responsive grid layout
- Dark/light mode support
- Mobile-friendly

Output as NiceGUI Python code with proper class organization.
```

### 2.2 Generate Form Component

**Prompt**:
```
Create NiceGUI form component for creating a new request.
Fields:
1. Request Type (select: System Access, Equipment, Facilities, General Services)
2. Description (text area, 50-500 chars)
3. Justification (text area, required)
4. Priority (radio: Low, Medium, High, Critical)
5. Requested Date (date picker, default: today)
6. Additional Details (optional text area)

Features:
- Real-time validation (show error messages)
- Auto-format date
- Show character count for text areas
- Disable submit until required fields filled
- Show success message on submit
- Pre-fill type based on URL parameter (if provided)

Output as NiceGUI Python component class.
```

### 2.3 Generate Approval Workflow UI

**Prompt**:
```
Create NiceGUI interface for Approver Dashboard showing:
1. "Pending Approvals" table with: Request ID, Type, Requester, Date, Priority
2. Filter by priority or department
3. Approval detail panel (right side):
   - Request summary
   - Approval form: Status (Approve/Reject), Comments textarea
   - History of previous approvals (if any)
4. Bulk approval option (select multiple, approve all)
5. Notification for new pending approvals
6. Approval metrics: Total Pending, Approved Today, Avg Response Time

Layout:
- Two-pane layout (list + details)
- Auto-refresh pending list every 30 seconds
- Color-code by priority (Red=High, Yellow=Medium, Green=Low)

Output as NiceGUI Python code.
```

---

## 3. Database Schema Prompts

### 3.1 Generate ER Diagram & DDL

**Prompt**:
```
Design PostgreSQL schema for the request management system.
Entities:
- User: id (PK), name, email, role, password_hash, created_at, is_active
- Request: id (PK), type, description, justification, priority, status, requester_id (FK), created_at, due_date
- Approval: id (PK), request_id (FK), approver_id (FK), status, comments, date
- Fulfillment: id (PK), request_id (FK), fulfiller_id (FK), notes, date
- AuditLog: id (PK), request_id (FK), action, actor_id (FK), timestamp

Requirements:
1. Create DDL statements (CREATE TABLE)
2. Define appropriate indexes for queries:
   - requests filtered by status
   - requests filtered by requester
   - approvals by approver
3. Define foreign key constraints with CASCADE delete where appropriate
4. Create views:
   - pending_approvals (requests awaiting approval)
   - fulfilled_requests (grouped by month)
   - user_approval_queue (approvals per user)
5. Output as PostgreSQL SQL and SQLAlchemy ORM models

Include proper constraints (NOT NULL, UNIQUE, CHECK).
```

### 3.2 Generate Alembic Migration Scripts

**Prompt**:
```
Create Alembic migration script for adding a new field to Request table:
- Field: estimated_completion_date (DATE, nullable, default=NULL)
- Add index on this field for sorting

Requirements:
1. Generate down() migration for rollback
2. Include data migration if needed
3. Test backward compatibility
4. Output as Alembic migration Python file

Also provide pytest test case to validate migration.
```

---

## 4. Testing & QA Prompts

### 4.1 Generate Unit Test Cases

**Prompt**:
```
Generate pytest unit test cases for the Request service.
Test cases should cover:
1. Happy path: create_request with valid data
2. Validation errors: missing required fields, invalid priority
3. Authorization: user can only view own requests
4. Status transitions: valid and invalid transitions
5. Edge cases: empty description, future requested_date, same-day approval
6. Error handling: database errors, duplicate requests

Format:
- Use pytest fixtures for test data
- Mock external dependencies (email service, APIs)
- Include assertions for status codes, response data
- Test both happy path and exception paths

Output as Python pytest code with docstrings.
Include setup/teardown fixtures.
```

### 4.2 Generate Integration Test Cases

**Prompt**:
```
Create integration test suite for the full request workflow.
Scenarios:
1. Employee creates request → Approver approves → Handler fulfills → Admin closes
2. Employee creates request → Approver rejects → Employee sees rejection
3. Multiple approvers on same request
4. Request status transitions with audit logging

Test using:
- FastAPI TestClient for API calls
- Real SQLite database or PostgreSQL in-memory
- Fixtures for test users with different roles

Output as pytest code with proper test isolation.
Include database seeding and cleanup.
```

### 4.3 Generate API Integration Test

**Prompt**:
```
Generate pytest test cases for FastAPI endpoints:
- POST /api/v1/requests (create)
- GET /api/v1/requests (list with filters)
- GET /api/v1/requests/{id} (get one)
- PUT /api/v1/requests/{id} (update)
- DELETE /api/v1/requests/{id} (delete)
- POST /api/v1/approvals (approve/reject)

Tests should cover:
1. Valid requests with expected responses
2. Invalid input (validation errors)
3. Authentication failures (invalid/missing token)
4. Authorization failures (user lacks permission)
5. Not found errors (404)
6. Conflict errors (status transition violations)

Use:
- FastAPI TestClient
- Fixtures for auth tokens
- Parametrized tests for multiple scenarios

Output as pytest code.
```

---

## 5. NLP & AI Agent Prompts

### 5.1 Generate Chatbot Intent Classification

**Prompt**:
```
Create Python function to classify user messages into intents for Nila chatbot.
Intents:
1. CREATE_REQUEST: "I want to create a request", "How do I submit a ticket"
2. TRACK_REQUEST: "Where is my request", "Check status"
3. APPROVAL_ACTION: "Review my pending approvals", "Approve this"
4. REQUEST_TYPE_INQUIRY: "What is a system access request", "Types of requests"
5. HELP: "How do I...", "Can you help me"
6. GENERAL: Small talk, greetings

Create:
1. intent_classifier(message: str) → str (returns intent)
2. Confidence scoring (return confidence float 0-1)
3. Extract entities (requester_id, request_id if present in message)

Use keyword matching + optional ML (if using embeddings).
Output as Python code with examples.
```

### 5.2 Generate Nila Response Template

**Prompt**:
```
Create response templates for Nila chatbot for each intent.
Use placeholders {user_name}, {request_id}, {status}, etc.

Templates should:
1. Be friendly and encouraging
2. Use relevant emojis 📧 🎯 ✨
3. Provide clear next steps
4. Be concise (2-3 sentences)
5. Adapt tone based on request status (urgent/normal)

Example intents:
- CREATE_REQUEST: Guide user to form, suggest request type
- TRACK_REQUEST: Show request status, expected timeline
- APPROVAL_ACTION: List pending approvals, explain next step
- HELP: Provide step-by-step guidance with UI hints

Output as Python dict with templates.
```

### 5.3 Generate Image Recognition Prompt for Claude Vision

**Prompt**:
```
Create prompt for Claude Vision API to analyze workplace equipment images.
The prompt should ask Claude to:
1. Identify the equipment/issue in the image
2. Classify severity (Critical, High, Medium, Low)
3. Suggest request type from: System Access, Equipment Maintenance, Equipment Request, Facilities, General Services
4. Generate description text (30-100 chars)
5. Suggest priority level (High, Medium, Low)
6. Provide justification text (1-2 sentences)

Return response as JSON with keys:
- issue: str (what's wrong)
- equipment: str (what equipment)
- severity: str
- request_type: str
- description: str
- priority: str
- justification: str

Output as prompt string and example JSON response.
```

---

## 6. Documentation Prompts

### 6.1 Generate User Manual Section

**Prompt**:
```
Create end-user documentation for Employee Dashboard.
Include:
1. Overview (what it is, who uses it)
2. Step-by-step walkthrough of each feature:
   - Creating a request (with screenshot references)
   - Filtering requests
   - Exporting summary
   - Notifications
3. FAQ section (5-7 common questions)
4. Troubleshooting (common errors and solutions)
5. Tips & Tricks (keyboard shortcuts, quick actions)
6. Related links (approver dashboard, help contact)

Format:
- Clear, non-technical language
- Numbered steps
- Highlight clickable buttons as "Button Label"
- Include [Screenshot: Feature Name] placeholders

Output as Markdown document.
```

### 6.2 Generate API Documentation

**Prompt**:
```
Generate OpenAPI (Swagger) documentation for the Request API endpoints.
Include:
1. Endpoint: POST /api/v1/requests
   - Request body schema
   - Response schema (success + error cases)
   - Example curl command
   - Example response JSON
2. Endpoint: GET /api/v1/requests?status=Submitted&priority=High
   - Query parameters
   - Response schema (paginated list)
   - Filter examples
3. Endpoint: GET /api/v1/requests/{request_id}
   - Path parameters
   - Response schema
   - Error cases (404, 403)
4. Endpoint: PUT /api/v1/requests/{request_id}
   - Request body
   - Validation rules

Output as YAML for Swagger/OpenAPI.
```

### 6.3 Generate Architecture Decision Record (ADR)

**Prompt**:
```
Create an Architecture Decision Record (ADR) for a technical decision.
Example: "Why we chose FastAPI over Django for the backend"

ADR should include:
1. Title: Clear, concise statement
2. Status: Proposed/Accepted/Deprecated
3. Context: Why this decision matters, constraints, alternatives considered
4. Decision: What we chose and why
5. Consequences:
   - Positive outcomes
   - Risks/Trade-offs
6. Implementation Notes: How to proceed
7. References: Links to docs, examples

Output as Markdown.
```

---

## 7. Code Quality & Refactoring Prompts

### 7.1 Analyze Code Complexity

**Prompt**:
```
Analyze this Python function for complexity and suggest refactoring.
Function: [PASTE CODE HERE]

Evaluate:
1. McCabe cyclomatic complexity (target < 10)
2. Function length (target < 50 lines)
3. Number of parameters (target < 4)
4. Nested conditions (target < 3)
5. Type hints completeness
6. Docstring quality
7. Testability

Suggest:
1. Extract helper functions
2. Simplify conditions
3. Add missing type hints
4. Improve variable names
5. Alternative implementations

Output as:
1. Complexity metrics
2. Specific suggestions with line numbers
3. Refactored code with explanation
```

### 7.2 Identify Security Issues

**Prompt**:
```
Perform security review of this Python code.
Code: [PASTE CODE HERE]

Check for:
1. SQL Injection risks
2. Hardcoded credentials/secrets
3. Insecure password handling
4. Missing input validation
5. Unsafe deserialization
6. Missing authentication/authorization checks
7. Sensitive data exposure (logging, error messages)
8. Using unsafe functions (eval, exec, pickle with untrusted data)

Output as:
1. Security issues list (severity level)
2. Explanation of risk
3. Remediation code
4. Links to security best practices
```

### 7.3 Generate Type Hints

**Prompt**:
```
Add comprehensive type hints to this Python code.
Code: [PASTE CODE HERE]

Requirements:
1. Add type hints to all function parameters
2. Add return type hints to all functions
3. Use Optional[] for nullable types
4. Use List[], Dict[], Tuple[] for collections
5. Create TypedDict for complex dicts
6. Add forward references for classes
7. Preserve existing docstrings

Output as:
- Updated code with type hints
- Explain type choices where non-obvious
```

---

## 8. Prompt Engineering Best Practices

### Effective Prompt Structure:

**Template**:
```
[CONTEXT] I am building a [REQUEST MANAGEMENT SYSTEM]

[TASK] Generate [DELIVERABLE] with these requirements:
- Requirement 1: [SPECIFIC DETAIL]
- Requirement 2: [SPECIFIC DETAIL]
- Requirement 3: [SPECIFIC DETAIL]

[FORMAT] Output as:
- Format type: [PYTHON/SQL/MARKDOWN/JSON]
- Include: [EXAMPLES/TESTS/COMMENTS]
- Style: [FRAMEWORK/CONVENTIONS]

[CONSTRAINTS]
- Must support: [X/Y/Z]
- Cannot use: [OLD_LIB]
- Performance: [OPTIMIZATION GOAL]
```

### Tips for Better Results:

1. **Be Specific**: Instead of "generate code", say "generate a FastAPI route handler for POST /api/v1/requests"
2. **Provide Context**: Mention frameworks, libraries, patterns you're using
3. **Use Examples**: "For example, request type can be: System Access, Equipment, Facilities"
4. **Set Constraints**: "Must be < 50 lines", "Use SQLAlchemy ORM"
5. **Request Explanations**: Ask "Why" to understand trade-offs
6. **Iterative Refinement**: Ask follow-up questions: "Make it more secure", "Optimize performance"

---

## 9. Quick Command Reference

### Generate Code with Copilot:
```
// In VS Code, start typing:
"Generate function to"  // Copilot suggests completions
// Press Tab to accept, Edit to modify
```

### Generate with Claude:
```python
# In Claude interface:
prompt = """
I need a Python function that does X.
Requirements: [list]
Output format: [specify]
"""
# Send → Review → Copy to editor → Test
```

### Generate with ChatGPT:
```
1. Use Code Interpreter for testing
2. Ask for multiple versions
3. Request explanation of trade-offs
4. Ask "How would you improve this?"
```

---

## 10. Common Patterns & Templates

### FastAPI Pattern:
```python
@router.post("/api/v1/requests", response_model=RequestResponse)
async def create_request(
    request_data: RequestCreate,
    current_user: User = Depends(verify_token)
) -> RequestResponse:
    """Create new request"""
    # Validation
    # Business logic
    # Database operation
    # Return response
    pass
```

### NiceGUI Pattern:
```python
def request_dashboard_page():
    with ui.column().classes('w-full'):
        # Header
        # Filters
        # Data Table
        # Actions
```

### Test Pattern:
```python
def test_create_request_success():
    # Arrange: Setup test data
    # Act: Execute function/endpoint
    # Assert: Verify results
    pass
```

---

## Final Tips

1. **Create a Prompt Library**: Save effective prompts in a text file
2. **Version Control Prompts**: Track prompt evolution with Git
3. **Document Decisions**: Save ADRs explaining why certain approaches were chosen
4. **Iterate Quickly**: Use Copilot for first draft, review, refine
5. **Combine Tools**: Claude for design, Copilot for coding, ChatGPT for explanation
6. **Test Generated Code**: Always test AI-generated code thoroughly
7. **Learn from Results**: Note which prompts produce the best results
