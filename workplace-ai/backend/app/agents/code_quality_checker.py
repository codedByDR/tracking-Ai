"""
Code Quality Checker Agent - Analyzes Python code quality
Using multi-dimensional analysis: complexity, security, performance, docs, style
"""

import ast
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class QualityIssue:
    """Represents a code quality issue"""
    type: str
    severity: str  # CRITICAL, MAJOR, MINOR
    message: str
    line: Optional[int] = None
    suggestion: Optional[str] = None


class CodeQualityAnalyzer:
    """Comprehensive code quality analyzer"""
    
    COMPLEXITY_THRESHOLDS = {
        'LOW': 5,
        'MEDIUM': 10,
        'HIGH': 15,
        'CRITICAL': 20
    }
    
    def __init__(self):
        self.issues: List[QualityIssue] = []
        self.metrics: Dict[str, Any] = {}
    
    def analyze(self, code: str) -> Dict[str, Any]:
        """Run full analysis on code"""
        self.issues = []
        self.metrics = {
            'timestamp': datetime.now().isoformat(),
            'total_lines': len(code.split('\n')),
        }
        
        try:
            tree = ast.parse(code)
            self._analyze_complexity(tree, code)
            self._analyze_security(code)
            self._analyze_performance(code)
            self._analyze_documentation(tree)
            self._analyze_style(code)
            self._calculate_quality_score()
        except SyntaxError as e:
            self.issues.append(QualityIssue(
                type='SYNTAX_ERROR',
                severity='CRITICAL',
                message=f'Syntax error: {e}',
                line=e.lineno
            ))
        
        return self._generate_report()
    
    def _analyze_complexity(self, tree: ast.AST, code: str):
        """Analyze code complexity (McCabe)"""
        functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        
        for func in functions:
            complexity = self._calculate_complexity(func)
            
            # Determine severity
            if complexity > self.COMPLEXITY_THRESHOLDS['CRITICAL']:
                severity = 'CRITICAL'
            elif complexity > self.COMPLEXITY_THRESHOLDS['HIGH']:
                severity = 'MAJOR'
            elif complexity > self.COMPLEXITY_THRESHOLDS['MEDIUM']:
                severity = 'MINOR'
            else:
                severity = None
            
            if severity:
                self.issues.append(QualityIssue(
                    type='HIGH_COMPLEXITY',
                    severity=severity,
                    message=f'Function {func.name} has complexity of {complexity}',
                    line=func.lineno,
                    suggestion=f'Consider breaking down {func.name} into smaller functions'
                ))
            
            self.metrics.setdefault('functions', []).append({
                'name': func.name,
                'complexity': complexity,
                'lines': len(code.split('\n')[func.lineno-1:func.end_lineno]) if func.end_lineno else 0
            })
    
    def _calculate_complexity(self, node) -> int:
        """Calculate McCabe complexity (simplified)"""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With, ast.BoolOp)):
                complexity += 1
        return complexity
    
    def _analyze_security(self, code: str):
        """Analyze security issues"""
        
        # Hardcoded secrets
        secret_patterns = {
            'PASSWORD': r"password\s*=\s*['\"].*['\"]",
            'API_KEY': r"api_key\s*=\s*['\"].*['\"]",
            'SECRET': r"secret\s*=\s*['\"].*['\"]",
            'TOKEN': r"token\s*=\s*['\"].*['\"]",
        }
        
        for issue_type, pattern in secret_patterns.items():
            if re.search(pattern, code, re.IGNORECASE):
                self.issues.append(QualityIssue(
                    type='HARDCODED_SECRET',
                    severity='CRITICAL',
                    message=f'Hardcoded {issue_type} detected',
                    suggestion='Move sensitive data to environment variables or secrets manager'
                ))
        
        # SQL Injection risks
        if re.search(r"f['\"].*SELECT.*%", code) or re.search(r"f['\"].*INSERT.*%", code):
            self.issues.append(QualityIssue(
                type='SQL_INJECTION',
                severity='CRITICAL',
                message='Potential SQL injection via f-string',
                suggestion='Use parameterized queries (ORM or prepared statements)'
            ))
        
        # eval/exec usage
        if 'eval(' in code or 'exec(' in code:
            self.issues.append(QualityIssue(
                type='CODE_INJECTION',
                severity='CRITICAL',
                message='Dangerous eval() or exec() usage',
                suggestion='Never use eval/exec with user input - use safer alternatives'
            ))
        
        # Pickle with untrusted data
        if 'pickle.loads' in code:
            self.issues.append(QualityIssue(
                type='PICKLE_UNSAFE',
                severity='MAJOR',
                message='Unsafe pickle.loads() with potentially untrusted data',
                suggestion='Use json or use restricted pickle.Unpickler with safe_load'
            ))
    
    def _analyze_performance(self, code: str):
        """Analyze performance issues"""
        
        # N+1 query pattern
        if re.search(r'for .* in .*(\.all\(\)|\.filter\(\)):', code):
            self.issues.append(QualityIssue(
                type='N_PLUS_ONE',
                severity='MAJOR',
                message='Potential N+1 query pattern detected',
                suggestion='Use eager loading (joinedload, selectinload) or batch queries'
            ))
        
        # Inefficient loops
        if re.search(r'for .* in range\(len\(.*\)\):', code):
            self.issues.append(QualityIssue(
                type='INEFFICIENT_LOOP',
                severity='MINOR',
                message='Inefficient loop using range(len())',
                suggestion='Use enumerate() or direct iteration instead'
            ))
        
        # Blocking I/O in async context
        if 'async def' in code and ('requests.get' in code or 'requests.post' in code):
            self.issues.append(QualityIssue(
                type='BLOCKING_IO',
                severity='MAJOR',
                message='Blocking I/O detected in async function',
                suggestion='Use httpx.AsyncClient or aiohttp for async HTTP requests'
            ))
    
    def _analyze_documentation(self, tree: ast.AST):
        """Analyze documentation completeness"""
        functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        
        missing_docstrings = []
        missing_type_hints = []
        
        for func in functions:
            docstring = ast.get_docstring(func)
            if not docstring and func.name not in ['__init__', '__str__', '__repr__']:
                missing_docstrings.append(func.name)
            
            # Check type hints
            has_return = func.returns is not None
            missing_args = [arg.arg for arg in func.args.args if arg.annotation is None]
            
            if missing_args or not has_return:
                missing_type_hints.append({
                    'function': func.name,
                    'missing_args': missing_args,
                    'missing_return': not has_return
                })
        
        if missing_docstrings:
            self.issues.append(QualityIssue(
                type='MISSING_DOCSTRING',
                severity='MINOR',
                message=f'Missing docstrings in {len(missing_docstrings)} functions',
                suggestion=f'Add docstrings to: {", ".join(missing_docstrings[:3])}'
            ))
        
        if missing_type_hints:
            self.issues.append(QualityIssue(
                type='MISSING_TYPE_HINTS',
                severity='MINOR',
                message=f'Missing type hints in {len(missing_type_hints)} functions',
                suggestion='Add type hints for better IDE support and runtime validation'
            ))
    
    def _analyze_style(self, code: str):
        """Analyze PEP 8 style compliance"""
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Line length
            if len(line) > 120:
                self.issues.append(QualityIssue(
                    type='LINE_TOO_LONG',
                    severity='MINOR',
                    message=f'Line {i} is too long ({len(line)} > 120 chars)',
                    line=i
                ))
            
            # Trailing whitespace
            if line != line.rstrip() and line.strip():
                self.issues.append(QualityIssue(
                    type='TRAILING_WHITESPACE',
                    severity='MINOR',
                    message=f'Trailing whitespace on line {i}',
                    line=i
                ))
    
    def _calculate_quality_score(self):
        """Calculate overall quality score (0-100)"""
        score = 100
        
        for issue in self.issues:
            if issue.severity == 'CRITICAL':
                score -= 10
            elif issue.severity == 'MAJOR':
                score -= 5
            elif issue.severity == 'MINOR':
                score -= 2
        
        self.metrics['quality_score'] = max(0, score)
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generate analysis report"""
        
        # Sort issues by severity
        severity_order = {'CRITICAL': 0, 'MAJOR': 1, 'MINOR': 2}
        sorted_issues = sorted(
            self.issues,
            key=lambda x: severity_order.get(x.severity, 99)
        )
        
        return {
            'status': 'success',
            'metrics': self.metrics,
            'quality_score': self.metrics.get('quality_score', 100),
            'issues_count': len(self.issues),
            'issues_critical': len([i for i in self.issues if i.severity == 'CRITICAL']),
            'issues_major': len([i for i in self.issues if i.severity == 'MAJOR']),
            'issues_minor': len([i for i in self.issues if i.severity == 'MINOR']),
            'issues': [
                {
                    'type': issue.type,
                    'severity': issue.severity,
                    'message': issue.message,
                    'line': issue.line,
                    'suggestion': issue.suggestion
                }
                for issue in sorted_issues
            ]
        }


# Singleton instance
_analyzer_instance = None


def get_analyzer() -> CodeQualityAnalyzer:
    """Get or create analyzer instance"""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = CodeQualityAnalyzer()
    return _analyzer_instance
