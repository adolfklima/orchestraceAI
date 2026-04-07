#!/usr/bin/env python3
"""
Vulnerability Finding Validator

Validates security findings from Semgrep/CodeQL scans.
Reduces false positives through automated checks.
"""

import ast
import re
import sys
from pathlib import Path
from typing import Optional


def check_sql_injection(file_path: str, line_number: int) -> dict:
    """Check if SQL injection finding is valid."""
    with open(file_path) as f:
        lines = f.readlines()
    
    if line_number > len(lines):
        return {"valid": False, "reason": "Line number out of range"}
    
    line = lines[line_number - 1]
    context = "".join(lines[max(0, line_number-5):line_number+5])
    
    # Check for parameterized queries nearby
    if any(pattern in context for pattern in [
        "execute(", "%s", "?", ":param", "bindValue"
    ]):
        # Look for actual parameterization
        if re.search(r'execute\([^,]+,\s*[\(\[]', context):
            return {"valid": False, "reason": "Parameterized query detected"}
    
    # Check for ORM usage
    if any(orm in context for orm in [
        ".filter(", ".get(", "objects.", "Session.query"
    ]):
        if "raw(" not in context and "text(" not in context:
            return {"valid": False, "reason": "ORM query (likely safe)"}
    
    # Check for f-string or concatenation with user input
    if re.search(r'f["\'].*\{.*\}.*["\']|["\'].*\+.*["\']', line):
        return {"valid": True, "confidence": "HIGH", "reason": "String interpolation in query"}
    
    return {"valid": True, "confidence": "MEDIUM", "reason": "Manual review recommended"}


def check_xss(file_path: str, line_number: int) -> dict:
    """Check if XSS finding is valid."""
    with open(file_path) as f:
        lines = f.readlines()
    
    context = "".join(lines[max(0, line_number-10):line_number+5])
    
    # Check for encoding functions
    encoders = [
        "escape(", "html.escape(", "markupsafe", "bleach",
        "sanitize", "encode", "htmlspecialchars", "DOMPurify"
    ]
    
    if any(enc in context for enc in encoders):
        return {"valid": False, "reason": "Output encoding detected"}
    
    # Check for template auto-escaping
    if "{% autoescape" in context or "| safe" not in context:
        if ".html" in file_path or "template" in file_path.lower():
            return {"valid": False, "reason": "Template with auto-escaping"}
    
    return {"valid": True, "confidence": "MEDIUM"}


def check_command_injection(file_path: str, line_number: int) -> dict:
    """Check if command injection finding is valid."""
    with open(file_path) as f:
        lines = f.readlines()
    
    line = lines[line_number - 1]
    context = "".join(lines[max(0, line_number-5):line_number+5])
    
    # High confidence patterns
    dangerous = [
        "os.system(", "os.popen(", 
        "subprocess.call(", "subprocess.run(",
        "eval(", "exec("
    ]
    
    for pattern in dangerous:
        if pattern in line:
            # Check if shell=True
            if "subprocess" in pattern and "shell=True" not in context:
                if re.search(r'subprocess\.\w+\(\[', context):
                    return {"valid": False, "reason": "subprocess with list args (safe)"}
            
            # Check for hardcoded commands
            if re.search(r'(os\.system|subprocess\.\w+)\(["\'][^"\']*["\']', line):
                return {"valid": False, "reason": "Hardcoded command (no user input)"}
            
            return {"valid": True, "confidence": "HIGH"}
    
    return {"valid": True, "confidence": "MEDIUM"}


def check_path_traversal(file_path: str, line_number: int) -> dict:
    """Check if path traversal finding is valid."""
    with open(file_path) as f:
        lines = f.readlines()
    
    context = "".join(lines[max(0, line_number-5):line_number+5])
    
    # Check for path validation
    validators = [
        "os.path.realpath", "os.path.abspath", 
        "pathlib", "secure_filename", "startswith("
    ]
    
    if any(v in context for v in validators):
        return {"valid": False, "reason": "Path validation detected"}
    
    return {"valid": True, "confidence": "MEDIUM"}


def validate_finding(finding_type: str, file_path: str, line_number: int) -> dict:
    """Main validation function."""
    validators = {
        "sql-injection": check_sql_injection,
        "sqli": check_sql_injection,
        "xss": check_xss,
        "cross-site-scripting": check_xss,
        "command-injection": check_command_injection,
        "cmdi": check_command_injection,
        "path-traversal": check_path_traversal,
        "lfi": check_path_traversal,
    }
    
    validator = validators.get(finding_type.lower())
    if not validator:
        return {"valid": True, "confidence": "UNKNOWN", "reason": "No validator for this type"}
    
    try:
        return validator(file_path, line_number)
    except Exception as e:
        return {"valid": True, "confidence": "UNKNOWN", "reason": f"Validation error: {e}"}


def main():
    if len(sys.argv) < 4:
        print("Usage: validate_finding.py <type> <file> <line>")
        print("Types: sql-injection, xss, command-injection, path-traversal")
        sys.exit(1)
    
    finding_type = sys.argv[1]
    file_path = sys.argv[2]
    line_number = int(sys.argv[3])
    
    result = validate_finding(finding_type, file_path, line_number)
    
    if result["valid"]:
        print(f"✓ VALID ({result.get('confidence', 'MEDIUM')}): {result.get('reason', 'Confirmed')}")
        sys.exit(0)
    else:
        print(f"✗ FALSE POSITIVE: {result['reason']}")
        sys.exit(1)


if __name__ == "__main__":
    main()
