# Implementation Guide: Code Quality Checker Agent & Nila Chatbot

---

## Part 1: Code Quality Checker Agent - Detailed Implementation

### Architecture Overview

```
┌──────────────────────────────────────────────────────────────┐
│                   Code Quality Checker Agent                 │
│                      (Nila-QC v1.0)                          │
└──────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
    ┌──────────┐      ┌──────────────┐      ┌──────────────┐
    │  LangChain    │  Analysis Rules │  │  External APIs   │
    │   (Orchestrator)  │ Engine        │  │  (Security Scan) │
    └──────────┘      └──────────────┘      └──────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
    ┌─────────────┐  ┌──────────────┐  ┌────────────────┐
    │  Input Code │  │ Analysis Out │  │ Refactor Rec.  │
    │  (*.py)     │  │ (Raw Metrics)│  │ (Code Diffs)   │
    └─────────────┘  └──────────────┘  └────────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │ Streamlit/Gradio  │
                    │  Dashboard UI     │
                    └───────────────────┘
```

### 1. Core Agent Structure

**File**: `app/agents/code_quality_analyzer.py`

```python
from langchain.agents import Tool, initialize_agent, AgentType
from langchain.llms import OpenAI
from langchain.callbacks import StreamlitCallbackHandler
import ast
import re
from typing import Dict, List, Any

class CodeQualityChecker:
    """
    AI-powered code quality analyzer using LangChain.
    Orchestrates multiple analysis tools and provides refactoring suggestions.
    """
    
    def __init__(self, api_key: str = None):
        self.llm = OpenAI(temperature=0, openai_api_key=api_key, max_tokens=2000)
        self.tools = self._setup_tools()
        self.agent = initialize_agent(
            self.tools,
            self.llm,
            agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True,
            handle_parsing_errors=True,
        )
    
    def _setup_tools(self) -> List[Tool]:
        """Setup analysis tools as LangChain Tools"""
        return [
            Tool(
                name="ComplexityAnalyzer",
                func=self.analyze_complexity,
                description="Analyzes McCabe complexity and function decomposition needs. Input: Python code string. Output: Complexity metrics and suggestions."
            ),
            Tool(
                name="SecurityScanner",
                func=self.scan_security,
                description="Scans code for security vulnerabilities (SQL injection, hardcoded secrets, unsafe functions). Input: Python code. Output: List of security issues with severity levels."
            ),
            Tool(
                name="PerformanceAnalyzer",
                func=self.analyze_performance,
                description="Identifies performance issues (N+1 queries, inefficient loops, memory leaks). Input: Python code. Output: Performance optimization suggestions."
            ),
            Tool(
                name="DocumentationAnalyzer",
                func=self.analyze_documentation,
                description="Checks docstring quality and type hints. Input: Python code. Output: Missing docs and type hints."
            ),
            Tool(
                name="StyleChecker",
                func=self.check_style,
                description="Validates PEP 8 compliance and naming conventions. Input: Python code. Output: Style violations."
            ),
            Tool(
                name="TestCoverageAnalyzer",
                func=self.analyze_test_coverage,
                description="Identifies functions without tests. Input: Python code and test files. Output: Coverage gaps."
            ),
        ]
    
    def analyze_complexity(self, code: str) -> Dict[str, Any]:
        """Analyze McCabe complexity using AST"""
        try:
            tree = ast.parse(code)
            functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            
            complexity_data = {}
            for func in functions:
                # Simplified McCabe complexity calculation
                complexity = self._calculate_complexity(func)
                complexity_data[func.name] = {
                    'complexity': complexity,
                    'lines': len(ast.get_source_segment(code, func).split('\n')),
                    'recommendation': 'Refactor' if complexity > 10 else 'OK'
                }
            
            return {
                'status': 'success',
                'data': complexity_data,
                'summary': f"Found {len(functions)} functions. {sum(1 for v in complexity_data.values() if v['complexity'] > 10)} need refactoring."
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _calculate_complexity(self, node) -> int:
        """Calculate McCabe complexity (simplified)"""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With)):
                complexity += 1
        return complexity
    
    def scan_security(self, code: str) -> Dict[str, Any]:
        """Security vulnerability scanning"""
        issues = []
        
        # Check for hardcoded secrets
        secret_patterns = [
            ('PASSWORD', r"(password\s*=\s*['\"].*['\"])"),
            ('API_KEY', r"(api_key\s*=\s*['\"].*['\"])"),
            ('SECRET', r"(secret\s*=\s*['\"].*['\"])"),
            ('TOKEN', r"(token\s*=\s*['\"].*['\"])"),
        ]
        
        for issue_type, pattern in secret_patterns:
            if re.search(pattern, code, re.IGNORECASE):
                issues.append({
                    'type': issue_type,
                    'severity': 'CRITICAL',
                    'message': f'Hardcoded {issue_type} detected. Move to environment variables.',
                    'line': code.find(issue_type)
                })
        
        # Check for SQL injection risks
        if re.search(r"(f['\"].*SELECT.*%|f['\"].*INSERT.*%)", code):
            issues.append({
                'type': 'SQL_INJECTION',
                'severity': 'MAJOR',
                'message': 'Potential SQL injection via f-string. Use parameterized queries.',
            })
        
        # Check for eval/exec usage
        if 'eval(' in code or 'exec(' in code:
            issues.append({
                'type': 'CODE_INJECTION',
                'severity': 'CRITICAL',
                'message': 'Dangerous eval() or exec() usage. Never use with user input.',
            })
        
        # Check for missing authentication
        if '@app.post' in code and 'Depends(verify_token)' not in code:
            issues.append({
                'type': 'MISSING_AUTH',
                'severity': 'MAJOR',
                'message': 'POST endpoint missing authentication check.',
            })
        
        return {
            'status': 'success',
            'issues': issues,
            'summary': f"Found {len(issues)} security issues."
        }
    
    def analyze_performance(self, code: str) -> Dict[str, Any]:
        """Performance analysis"""
        issues = []
        
        # Check for common performance pitfalls
        checks = [
            ('N+1_QUERIES', r'for .* in .*(\.all\(\)|\.filter\(\)):', 'Potential N+1 query. Use eager loading (joinedload, selectinload).'),
            ('INEFFICIENT_LOOP', r'for .* in range\(len\(.*\)\):', 'Use enumerate() or direct iteration instead of range(len()).'),
            ('BLOCKING_IO', r'requests\.get\(|urllib\.request\.urlopen\(', 'Blocking I/O detected. Consider async/await or asyncio.'),
        ]
        
        for check_type, pattern, message in checks:
            if re.search(pattern, code):
                issues.append({
                    'type': check_type,
                    'severity': 'MAJOR',
                    'message': message,
                })
        
        return {
            'status': 'success',
            'issues': issues,
            'summary': f"Found {len(issues)} performance issues."
        }
    
    def analyze_documentation(self, code: str) -> Dict[str, Any]:
        """Documentation and type hint checking"""
        try:
            tree = ast.parse(code)
            functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            
            missing_docs = []
            missing_types = []
            
            for func in functions:
                docstring = ast.get_docstring(func)
                if not docstring:
                    missing_docs.append(func.name)
                
                # Check for type hints
                has_return_annotation = func.returns is not None
                arg_annotations = [arg for arg in func.args.args if arg.annotation is None]
                if arg_annotations or not has_return_annotation:
                    missing_types.append({
                        'function': func.name,
                        'missing_args': [arg.arg for arg in arg_annotations],
                        'missing_return': not has_return_annotation
                    })
            
            return {
                'status': 'success',
                'missing_docstrings': missing_docs,
                'missing_type_hints': missing_types,
                'summary': f"Missing docstrings: {len(missing_docs)}, Missing type hints: {len(missing_types)}"
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def check_style(self, code: str) -> Dict[str, Any]:
        """PEP 8 style checking (simplified)"""
        issues = []
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check line length
            if len(line) > 79:
                issues.append({
                    'line': i,
                    'type': 'LINE_TOO_LONG',
                    'message': f'Line too long ({len(line)} > 79 characters)'
                })
            
            # Check for trailing whitespace
            if line != line.rstrip():
                issues.append({
                    'line': i,
                    'type': 'TRAILING_WHITESPACE',
                    'message': 'Trailing whitespace'
                })
            
            # Check indentation (should be multiples of 4)
            if line and not line[0].isspace() and line[0] != '#':
                leading_spaces = len(line) - len(line.lstrip())
                if leading_spaces % 4 != 0:
                    issues.append({
                        'line': i,
                        'type': 'INDENTATION',
                        'message': f'Indentation not multiple of 4 (found {leading_spaces})'
                    })
        
        return {
            'status': 'success',
            'issues': issues,
            'summary': f"Found {len(issues)} style violations."
        }
    
    def analyze_test_coverage(self, code: str, test_code: str = "") -> Dict[str, Any]:
        """Analyze test coverage"""
        try:
            tree = ast.parse(code)
            functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            
            tested_functions = []
            if test_code:
                # Simple heuristic: functions mentioned in test file are tested
                tested_functions = [f for f in functions if f in test_code]
            
            untested = [f for f in functions if f not in tested_functions]
            
            return {
                'status': 'success',
                'total_functions': len(functions),
                'tested_functions': len(tested_functions),
                'coverage_percent': (len(tested_functions) / len(functions) * 100) if functions else 0,
                'untested_functions': untested,
                'summary': f"Coverage: {len(tested_functions)}/{len(functions)} ({(len(tested_functions)/len(functions)*100):.1f}%)"
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def run_analysis(self, code: str) -> Dict[str, Any]:
        """Run full analysis and generate refactoring recommendations"""
        prompt = f"""
        Analyze this Python code for quality issues and provide actionable refactoring recommendations.
        
        Code:
        ```python
        {code}
        ```
        
        Please:
        1. Use the available tools to analyze complexity, security, performance, documentation, and style
        2. Generate a quality score (0-100)
        3. Rank issues by severity (CRITICAL > MAJOR > MINOR)
        4. Provide specific refactoring suggestions with code examples
        5. Suggest best practices that apply here
        
        Format output as structured JSON.
        """
        
        result = self.agent.run(prompt)
        return self._parse_agent_output(result)
    
    def _parse_agent_output(self, output: str) -> Dict[str, Any]:
        """Parse LangChain agent output into structured format"""
        # LLM returns natural language; parse into structured format
        import json
        
        # Try to extract JSON from output
        import re
        json_match = re.search(r'\{.*\}', output, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        
        # Fallback structured response
        return {
            'status': 'success',
            'analysis': output,
            'quality_score': 75,
            'recommendations': ['Review output above for detailed suggestions']
        }
```

### 2. Streamlit Dashboard Implementation

**File**: `dashboard/quality_checker_ui.py`

```python
import streamlit as st
import pandas as pd
from app.agents.code_quality_analyzer import CodeQualityChecker
import json

st.set_page_config(page_title="Code Quality Checker - Nila-QC", layout="wide")

st.title("🤖 Code Quality Checker - Nila-QC")
st.markdown("Comprehensive code analysis with AI-powered refactoring suggestions")

# Initialization
if 'checker' not in st.session_state:
    st.session_state.checker = CodeQualityChecker()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Upload Code", "Real-time Analysis", "Analytics", "Recommendations"])

with tab1:
    st.header("Upload Python Code for Analysis")
    
    uploaded_file = st.file_uploader("Choose a Python file", type="py")
    
    if uploaded_file:
        code = uploaded_file.read().decode()
        st.code(code, language="python", line_numbers=True)
        
        if st.button("🔍 Analyze Code"):
            st.spinner("Analyzing code...")
            results = st.session_state.checker.run_analysis(code)
            st.session_state.results = results

with tab2:
    st.header("Real-time Code Analysis")
    
    code_input = st.text_area("Paste Python code here", height=300)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📊 Run Analysis"):
            st.spinner("Analyzing...")
            results = st.session_state.checker.run_analysis(code_input)
            st.session_state.results = results
    
    if 'results' in st.session_state:
        results = st.session_state.results
        
        # Quality Score
        with col2:
            quality_score = results.get('quality_score', 75)
            st.metric("Code Quality Score", f"{quality_score}/100")
        
        # Analysis Results
        st.subheader("Analysis Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Complexity Issues", len(results.get('complexity_issues', [])))
        with col2:
            st.metric("Security Issues", len(results.get('security_issues', [])))
        with col3:
            st.metric("Performance Issues", len(results.get('performance_issues', [])))
        
        # Issues by Severity
        st.subheader("Issues Found")
        
        all_issues = results.get('issues', [])
        if all_issues:
            severity_map = {'CRITICAL': '🔴', 'MAJOR': '🟠', 'MINOR': '🟡'}
            for issue in all_issues:
                with st.expander(f"{severity_map.get(issue.get('severity'), '⚪')} {issue.get('type', 'Unknown')}"):
                    st.write(f"**Message**: {issue.get('message', 'N/A')}")
                    st.write(f"**Severity**: {issue.get('severity', 'N/A')}")
                    if 'suggestion' in issue:
                        st.code(issue['suggestion'], language="python")

with tab3:
    st.header("Analytics Dashboard")
    
    if 'results' in st.session_state:
        results = st.session_state.results
        
        # Create DataFrame for visualization
        issues_data = []
        for issue in results.get('issues', []):
            issues_data.append({
                'Type': issue.get('type'),
                'Severity': issue.get('severity'),
                'Message': issue.get('message', '')[:50]
            })
        
        if issues_data:
            df = pd.DataFrame(issues_data)
            
            col1, col2 = st.columns(2)
            
            with col1:
                severity_counts = df['Severity'].value_counts()
                st.bar_chart(severity_counts)
            
            with col2:
                type_counts = df['Type'].value_counts()
                st.pie_chart(type_counts)
            
            st.dataframe(df)

with tab4:
    st.header("AI-Powered Refactoring Recommendations")
    
    if 'results' in st.session_state:
        results = st.session_state.results
        
        recommendations = results.get('recommendations', [])
        
        for i, rec in enumerate(recommendations, 1):
            with st.expander(f"Recommendation {i}"):
                st.write(rec.get('description', ''))
                if 'before' in rec and 'after' in rec:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write("**Before:**")
                        st.code(rec['before'], language="python")
                    with col2:
                        st.write("**After:**")
                        st.code(rec['after'], language="python")

st.sidebar.markdown("---")
st.sidebar.info("💡 **Nila-QC** analyzes your Python code across multiple dimensions: complexity, security, performance, documentation, and style.")
```

### 3. FastAPI Integration

**File**: `app/api/v1/routes/quality.py`

```python
from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from app.agents.code_quality_analyzer import CodeQualityChecker
import io

router = APIRouter(prefix="/v1/quality", tags=["code-quality"])

checker = CodeQualityChecker()

@router.post("/analyze")
async def analyze_code(file: UploadFile = File(...)):
    """
    Analyze uploaded Python file for code quality issues.
    Returns JSON with issues, recommendations, and quality score.
    """
    try:
        content = await file.read()
        code = content.decode('utf-8')
        
        results = checker.run_analysis(code)
        
        return JSONResponse({
            'status': 'success',
            'file_name': file.filename,
            'results': results
        })
    except Exception as e:
        return JSONResponse({
            'status': 'error',
            'message': str(e)
        }, status_code=400)

@router.post("/analyze-text")
async def analyze_text_code(code: str):
    """
    Analyze code string directly.
    """
    try:
        results = checker.run_analysis(code)
        return JSONResponse({
            'status': 'success',
            'results': results
        })
    except Exception as e:
        return JSONResponse({
            'status': 'error',
            'message': str(e)
        }, status_code=400)

@router.get("/tools")
async def get_available_tools():
    """
    Get list of available analysis tools.
    """
    return JSONResponse({
        'tools': [
            'Complexity Analysis',
            'Security Scanning',
            'Performance Analysis',
            'Documentation Checking',
            'Style Validation',
            'Test Coverage Analysis'
        ]
    })
```

---

## Part 2: Nila Anime Chatbot - Detailed Implementation

### 1. Backend API (FastAPI)

**File**: `app/api/v1/routes/nila_chatbot.py`

```python
from fastapi import APIRouter, UploadFile, File, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional
from langchain.llms import OpenAI
from langchain.memory import ConversationBufferMemory
import anthropic
from datetime import datetime
import json

router = APIRouter(prefix="/v1/nila", tags=["nila-chatbot"])

# Initialize LLM and memory
llm = OpenAI(temperature=0.7)
memory = ConversationBufferMemory(k=5)  # Keep last 5 messages

class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = None
    context: Optional[str] = None

class VoiceInput(BaseModel):
    audio_base64: str  # Base64 encoded audio
    user_id: Optional[str] = None

class ImageInput(BaseModel):
    image_base64: str
    user_id: Optional[str] = None

# Nila's personality and knowledge base
NILA_SYSTEM_PROMPT = """
You are Nila, an adorable anime-style AI assistant for a Workplace Access & Resource Request Management System.

Your personality:
- Cute, helpful, and enthusiastic
- Uses occasional emojis to convey emotion (📧, 🎤, 🎯, ✨, etc.)
- Calls users by first name when possible
- Offers step-by-step guidance
- Celebrates when users complete tasks

Your capabilities:
1. Text Chat: Answer questions about requests, guide users through forms
2. Voice Interaction: Understand spoken requests and respond with text-to-speech
3. Image Recognition: Identify equipment issues from images and suggest request types

Your knowledge:
- Request types: System Access, Equipment, Facilities, General Services
- Request workflow: Submitted → Under Review → Approved/Rejected → Fulfilled → Closed
- User roles: Employee, Approver, Handler, Admin
- Status transitions: Cannot edit after status changes from 'Submitted'

Guidelines:
- Be encouraging and patient
- Suggest related features (if equipment request → also suggest maintenance)
- Navigate users to correct dashboards
- Highlight specific UI elements to click
- Provide quick tips and shortcuts
"""

@router.post("/chat")
async def chat_endpoint(message: ChatMessage):
    """
    Text-based chat with Nila.
    Supports guided form filling, explanations, and UI navigation.
    """
    try:
        # Detect intent
        intent = detect_intent(message.message)
        
        # Generate context-aware response
        response = generate_nila_response(
            message.message,
            intent,
            message.context
        )
        
        # Check if response should trigger UI navigation
        navigation = get_ui_navigation(intent)
        
        return JSONResponse({
            'status': 'success',
            'reply': response,
            'intent': intent,
            'suggested_action': navigation,
            'avatar_emotion': detect_emotion(message.message)
        })
    except Exception as e:
        return JSONResponse({'status': 'error', 'message': str(e)}, status_code=400)

@router.post("/voice/transcribe")
async def transcribe_voice(voice_input: VoiceInput):
    """
    Convert speech to text using OpenAI Whisper.
    """
    try:
        import base64
        import io
        
        # Decode base64 audio
        audio_bytes = base64.b64decode(voice_input.audio_base64)
        
        # Use OpenAI Whisper API
        from openai import OpenAI as OpenAIClient
        client = OpenAIClient()
        
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=("audio.wav", io.BytesIO(audio_bytes), "audio/wav")
        )
        
        # Process transcribed text as regular chat
        chat_msg = ChatMessage(message=transcript.text, user_id=voice_input.user_id)
        return await chat_endpoint(chat_msg)
    
    except Exception as e:
        return JSONResponse({'status': 'error', 'message': str(e)}, status_code=400)

@router.post("/voice/synthesize")
async def synthesize_speech(text: str):
    """
    Convert text to speech using Eleven Labs API.
    """
    try:
        import requests
        
        response = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{{voice_id}}",
            headers={"xi-api-key": os.getenv("ELEVENLABS_API_KEY")},
            json={"text": text, "model_id": "eleven_monolingual_v1"}
        )
        
        return StreamingResponse(
            iter([response.content]),
            media_type="audio/mpeg"
        )
    except Exception as e:
        return JSONResponse({'status': 'error', 'message': str(e)}, status_code=400)

@router.post("/image/analyze")
async def analyze_image(image_input: ImageInput):
    """
    Analyze equipment image and suggest request type.
    Uses Anthropic Vision API.
    """
    try:
        import base64
        
        client = anthropic.Anthropic()
        
        # Call Claude Vision API
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": image_input.image_base64
                            }
                        },
                        {
                            "type": "text",
                            "text": """Analyze this workplace equipment image and suggest:
1. What issue is visible (if any)
2. Suggested request type (System Access, Equipment Maintenance, Equipment Request, Facilities, General Services)
3. Pre-filled description text
4. Priority level (Low, Medium, High, Critical)

Format response as JSON with keys: issue, request_type, description, priority"""
                        }
                    ]
                }
            ]
        )
        
        # Parse Claude's response
        response_text = message.content[0].text
        import json
        analysis = json.loads(response_text)
        
        # Nila's friendly response
        nila_response = f"📸 I can see this is a {analysis.get('issue', 'workplace issue')}. "
        nila_response += f"Let me create a {analysis.get('request_type', 'Service Request')} for you! ✨"
        
        return JSONResponse({
            'status': 'success',
            'nila_response': nila_response,
            'analysis': analysis,
            'suggested_form_data': {
                'type': analysis.get('request_type'),
                'description': analysis.get('description'),
                'priority': analysis.get('priority'),
                'justification': f"Issue identified: {analysis.get('issue')}"
            }
        })
    except Exception as e:
        return JSONResponse({'status': 'error', 'message': str(e)}, status_code=400)

# Helper Functions

def detect_intent(message: str) -> str:
    """Detect user's intent from message"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['create', 'new', 'request', 'submit']):
        return 'CREATE_REQUEST'
    elif any(word in message_lower for word in ['track', 'status', 'where', 'pending']):
        return 'TRACK_REQUEST'
    elif any(word in message_lower for word in ['approve', 'reject', 'review']):
        return 'APPROVAL_ACTION'
    elif any(word in message_lower for word in ['help', 'how', 'guide', 'tutorial']):
        return 'HELP'
    elif any(word in message_lower for word in ['system', 'equipment', 'facility', 'access']):
        return 'REQUEST_TYPE_INQUIRY'
    else:
        return 'GENERAL'

def generate_nila_response(user_message: str, intent: str, context: Optional[str]) -> str:
    """Generate Nila's response using Claude"""
    
    prompt = f"""
    {NILA_SYSTEM_PROMPT}
    
    User Intent: {intent}
    User Message: {user_message}
    Context: {context or "None"}
    
    Generate a helpful, friendly response from Nila that:
    - Acknowledges the user's intent
    - Provides clear, step-by-step guidance if needed
    - Uses emojis to convey emotion
    - Is concise (2-3 sentences maximum)
    - Suggests next steps or related actions
    """
    
    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}]
    )
    
    return message.content[0].text

def get_ui_navigation(intent: str) -> dict:
    """Suggest UI navigation based on intent"""
    navigation_map = {
        'CREATE_REQUEST': {
            'screen': 'Employee Dashboard',
            'element': 'New Request Button',
            'hint': 'Click the "Create New Request" button in the top-right'
        },
        'TRACK_REQUEST': {
            'screen': 'Employee Dashboard',
            'element': 'Request List',
            'hint': 'Scroll down to see your submitted requests'
        },
        'APPROVAL_ACTION': {
            'screen': 'Approver Dashboard',
            'element': 'Pending Approvals Queue',
            'hint': 'View pending approvals that need your action'
        }
    }
    
    return navigation_map.get(intent, {})

def detect_emotion(message: str) -> str:
    """Detect user emotion from message to match avatar expression"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['please', 'help', 'urgent', 'asap', '!']):
        return 'concerned'
    elif any(word in message_lower for word in ['thanks', 'great', 'perfect', '😊']):
        return 'happy'
    elif any(word in message_lower for word in ['confused', 'not sure', 'help', '?']):
        return 'confused'
    else:
        return 'neutral'
```

### 2. Frontend NiceGUI Implementation

**File**: `frontend/pages/nila_chat.py`

```python
from nicegui import ui
import httpx
import base64
import json
from pathlib import Path

class NilaChatbot:
    def __init__(self):
        self.api_url = "http://localhost:8000/api/v1/nila"
        self.conversation_history = []
    
    async def send_message(self, message: str):
        """Send message to Nila and get response"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/chat",
                json={"message": message}
            )
            data = response.json()
            return data.get('reply', 'Sorry, I encountered an error.')
    
    async def transcribe_voice(self, audio_base64: str):
        """Send voice input to Nila"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/voice/transcribe",
                json={"audio_base64": audio_base64}
            )
            return response.json()
    
    async def analyze_image(self, image_base64: str):
        """Send image to Nila for analysis"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/image/analyze",
                json={"image_base64": image_base64}
            )
            return response.json()

@ui.page('/nila')
async def nila_chat_page():
    """Interactive Nila chatbot interface"""
    
    nila = NilaChatbot()
    
    with ui.column().classes('w-full max-w-4xl mx-auto p-4'):
        # Header
        ui.label('Nila - Your Workplace Assistant ✨').classes('text-2xl font-bold')
        
        # Avatar Animation Container
        with ui.row().classes('w-full justify-center'):
            # Animated avatar (using HTML5 Canvas or SVG)
            ui.html('''
                <div id="avatar-container">
                    <svg width="200" height="200" viewBox="0 0 200 200">
                        <!-- Anime girl avatar -->
                        <circle cx="100" cy="100" r="80" fill="#fdb4d8"/>
                        <circle cx="100" cy="85" r="50" fill="#fad5e4"/>
                        <!-- Eyes -->
                        <circle cx="85" cy="75" r="8" fill="#000"/>
                        <circle cx="115" cy="75" r="8" fill="#000"/>
                        <!-- Mouth (smile) -->
                        <path d="M 85 95 Q 100 105 115 95" stroke="#000" fill="none" stroke-width="2"/>
                    </svg>
                </div>
            ''')
        
        # Chat display
        chat_history = ui.column().classes('w-full border rounded p-3 mb-4 h-96 overflow-y-auto')
        
        with ui.row().classes('w-full gap-2'):
            # Text input
            text_input = ui.input('Type your message...').props('outlined').classes('flex-grow')
            
            async def send_text():
                if text_input.value:
                    # Add user message
                    with chat_history:
                        ui.label(f"You: {text_input.value}").classes('text-right text-blue-600')
                    
                    # Get Nila response
                    response = await nila.send_message(text_input.value)
                    with chat_history:
                        ui.label(f"Nila: {response}").classes('text-left text-pink-600')
                    
                    text_input.value = ''
            
            # Send button
            ui.button('📤 Send', on_click=send_text).props('outline')
        
        # Voice input button
        async def record_voice():
            ui.notify('🎤 Recording... (simulated)', type='info')
            # In real implementation, use Web Audio API to capture audio
            # For demo, we'll simulate
            await nila.transcribe_voice("base64_audio_data")
        
        ui.button('🎤 Voice Input', on_click=record_voice).props('outline')
        
        # Image upload
        async def handle_image_upload(e):
            with open(e.content, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode()
            
            result = await nila.analyze_image(image_data)
            response = result.get('nila_response', 'Unable to analyze')
            
            with chat_history:
                ui.label(f"Nila: {response}").classes('text-left text-pink-600')
            
            # Pre-fill form if suggested
            if 'suggested_form_data' in result:
                ui.notify('Form pre-filled with details!', type='positive')
        
        ui.upload(label='📸 Upload Equipment Photo', on_upload=handle_image_upload)
        
        # Quick action buttons
        ui.label('Quick Actions:').classes('font-bold mt-4')
        with ui.row().classes('gap-2 flex-wrap'):
            async def create_request():
                text_input.value = 'I need to create a new request'
                await send_text()
            
            async def check_status():
                text_input.value = 'Where is my request?'
                await send_text()
            
            ui.button('📝 Create Request', on_click=create_request).props('outline')
            ui.button('📊 Check Status', on_click=check_status).props('outline')
            ui.button('❓ Get Help', on_click=lambda: print('Help clicked')).props('outline')

# Run the app
if __name__ == '__main__':
    ui.run(host='localhost', port=8001)
```

### 3. Web Voice & Image Integration (JavaScript)

**File**: `frontend/assets/nila-integration.js`

```javascript
// Nila Voice Integration
class NilaVoiceController {
    constructor(apiUrl = 'http://localhost:8000/api/v1/nila') {
        this.apiUrl = apiUrl;
        this.mediaRecorder = null;
        this.audioChunks = [];
    }

    // Start recording voice
    async startRecording() {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        this.mediaRecorder = new MediaRecorder(stream);
        this.audioChunks = [];

        this.mediaRecorder.ondataavailable = (event) => {
            this.audioChunks.push(event.data);
        };

        this.mediaRecorder.onstop = async () => {
            await this.sendAudioToNila();
        };

        this.mediaRecorder.start();
        console.log('Recording started...');
    }

    // Stop recording
    stopRecording() {
        this.mediaRecorder.stop();
        console.log('Recording stopped');
    }

    // Send audio to Nila
    async sendAudioToNila() {
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/wav' });
        const base64Audio = await this.blobToBase64(audioBlob);

        const response = await fetch(`${this.apiUrl}/voice/transcribe`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ audio_base64: base64Audio })
        });

        const data = await response.json();
        return data;
    }

    // Convert blob to base64
    async blobToBase64(blob) {
        return new Promise((resolve) => {
            const reader = new FileReader();
            reader.onloadend = () => {
                const base64 = reader.result.split(',')[1];
                resolve(base64);
            };
            reader.readAsDataURL(blob);
        });
    }
}

// Initialize Nila Voice
const nila = new NilaVoiceController();

// Add event listeners
document.getElementById('voice-btn').addEventListener('click', () => {
    nila.startRecording();
    setTimeout(() => nila.stopRecording(), 5000); // Record for 5 seconds
});
```

---

## Summary

This implementation guide provides:

1. **Code Quality Checker Agent**:
   - LangChain-based orchestration
   - Multi-dimensional analysis (complexity, security, performance, docs, style)
   - Streamlit dashboard for visualization
   - FastAPI integration for CI/CD pipelines

2. **Nila Anime Chatbot**:
   - Text, voice, and image recognition modes
   - Anthropic Claude + OpenAI Whisper integration
   - Animated avatar with emotional responses
   - UI navigation guidance and form pre-filling

Both systems leverage AI for automated code quality improvement and intelligent user support respectively.
