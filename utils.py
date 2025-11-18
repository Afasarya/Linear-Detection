"""
Utility functions for safe parsing and input sanitization.
"""
import re
from typing import List
import sympy as sp


def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent injection attacks.
    
    Args:
        text: Raw input string
        
    Returns:
        Sanitized string
    """
    # Remove dangerous patterns
    dangerous_patterns = [
        r'__\w+__',  # dunder methods
        r'import\s+',
        r'eval\s*\(',
        r'exec\s*\(',
        r'compile\s*\(',
        r'open\s*\(',
        r'file\s*\(',
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            raise ValueError(f"Forbidden pattern detected: {pattern}")
    
    return text.strip()


def parse_variables(var_str: str) -> List[str]:
    """
    Parse comma-separated variable names.
    
    Args:
        var_str: String like "x,y" or "x, y, z"
        
    Returns:
        List of variable names
    """
    var_str = sanitize_input(var_str)
    vars_list = [v.strip() for v in var_str.split(',')]
    
    # Validate variable names (only letters, no numbers at start)
    for var in vars_list:
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', var):
            raise ValueError(f"Invalid variable name: {var}")
    
    return vars_list


def parse_transformation_expr(expr_str: str) -> List[str]:
    """
    Parse transformation expression like "(x, x+y, x-y)" into list of expressions.
    
    Args:
        expr_str: String representation of transformation
        
    Returns:
        List of expression strings
    """
    expr_str = sanitize_input(expr_str)
    
    # Remove outer parentheses if present
    expr_str = expr_str.strip()
    if expr_str.startswith('(') and expr_str.endswith(')'):
        expr_str = expr_str[1:-1]
    
    # Split by comma, but be careful with nested parentheses
    expressions = []
    current_expr = ""
    paren_depth = 0
    
    for char in expr_str:
        if char == '(':
            paren_depth += 1
            current_expr += char
        elif char == ')':
            paren_depth -= 1
            current_expr += char
        elif char == ',' and paren_depth == 0:
            expressions.append(current_expr.strip())
            current_expr = ""
        else:
            current_expr += char
    
    if current_expr.strip():
        expressions.append(current_expr.strip())
    
    return expressions


def create_safe_namespace(var_names: List[str]) -> dict:
    """
    Create a safe namespace for sympy parsing.
    User-defined variables take precedence over mathematical constants.
    
    Args:
        var_names: List of allowed variable names
        
    Returns:
        Dictionary with safe symbols
    """
    namespace = {}
    
    # First, add safe mathematical functions and constants
    namespace.update({
        'sin': sp.sin,
        'cos': sp.cos,
        'tan': sp.tan,
        'exp': sp.exp,
        'log': sp.log,
        'sqrt': sp.sqrt,
        'abs': sp.Abs,
        'pi': sp.pi,
        'E': sp.E,  # Use capital E for Euler's number to avoid conflict
    })
    
    # Then add user variables - these OVERRIDE any constants with the same name
    # This is CRITICAL: if user defines variable 'e', it should be a variable, not Euler's constant
    for var in var_names:
        namespace[var] = sp.Symbol(var, real=True)
    
    return namespace


def format_matrix_latex(matrix: sp.Matrix) -> str:
    """
    Format a SymPy matrix as LaTeX string.
    
    Args:
        matrix: SymPy Matrix
        
    Returns:
        LaTeX string
    """
    return sp.latex(matrix)


def format_matrix_pretty(matrix: sp.Matrix) -> str:
    """
    Format a SymPy matrix as pretty-printed string.
    
    Args:
        matrix: SymPy Matrix
        
    Returns:
        Pretty-printed string
    """
    return sp.pretty(matrix)

