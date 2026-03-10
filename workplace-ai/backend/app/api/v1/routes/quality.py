"""
Code Quality Checker API Routes
Analyze Python code for quality issues
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
from app.agents.code_quality_checker import get_analyzer

router = APIRouter(prefix="/quality", tags=["code-quality"])


class CodeAnalysisRequest(BaseModel):
    """Code analysis request"""
    code: str
    file_name: Optional[str] = "unknown.py"


@router.post("/analyze")
async def analyze_code(request: CodeAnalysisRequest) -> dict:
    """
    Analyze Python code for quality issues
    
    Checks:
    - Complexity (McCabe)
    - Security vulnerabilities
    - Performance issues
    - Documentation completeness
    - Style/PEP 8 compliance
    
    Returns quality score (0-100) and detailed issues
    """
    try:
        analyzer = get_analyzer()
        report = analyzer.analyze(request.code)
        return report
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze-file")
async def analyze_file(file: UploadFile = File(...)) -> dict:
    """
    Analyze Python file for quality issues
    
    Upload a .py file for analysis
    """
    try:
        # Read file content
        content = await file.read()
        code = content.decode('utf-8')
        
        analyzer = get_analyzer()
        report = analyzer.analyze(code)
        report['file_name'] = file.filename
        
        return report
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/health")
async def quality_checker_health() -> dict:
    """Health check for code quality checker"""
    try:
        analyzer = get_analyzer()
        return {
            "status": "healthy",
            "service": "Code Quality Checker",
            "version": "1.0.0"
        }
    except Exception as e:
        return {
            "status": "error",
            "service": "Code Quality Checker",
            "error": str(e)
        }
