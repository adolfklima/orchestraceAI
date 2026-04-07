#!/usr/bin/env python3
"""
FastAPI Endpoint Validator
Spouští se přes !`python scripts/validate_endpoint.py` v SKILL.md
"""
import ast
import sys
from pathlib import Path

REQUIRED_PATTERNS = {
    "async_def": "Endpoint must be async (async def)",
    "depends_get_db": "Must use Depends(get_db) for database",
    "response_model": "Should specify response_model",
    "http_exception": "Should handle HTTPException for errors",
}

def validate_file(filepath: str) -> list[str]:
    """Validate a FastAPI router file."""
    issues = []
    
    try:
        with open(filepath) as f:
            content = f.read()
            tree = ast.parse(content)
    except Exception as e:
        return [f"Parse error: {e}"]
    
    for node in ast.walk(tree):
        if isinstance(node, ast.AsyncFunctionDef):
            # Check for Depends(get_db)
            if "get_db" not in content:
                issues.append("⚠️ No get_db dependency found")
            
            # Check for response_model in decorator
            for decorator in node.decorator_list:
                if isinstance(decorator, ast.Call):
                    has_response_model = any(
                        kw.arg == "response_model" 
                        for kw in decorator.keywords
                    )
                    if not has_response_model:
                        issues.append(f"⚠️ {node.name}: Missing response_model")
    
    if "HTTPException" not in content:
        issues.append("⚠️ No HTTPException import/usage found")
    
    if "AsyncSession" not in content and "Depends" in content:
        issues.append("⚠️ Should use AsyncSession, not sync Session")
    
    return issues

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python validate_endpoint.py <file.py>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    issues = validate_file(filepath)
    
    if issues:
        print("Validation issues found:")
        for issue in issues:
            print(f"  {issue}")
        sys.exit(1)
    else:
        print("✅ Endpoint validation passed")
        sys.exit(0)
