"""
Core logic for parsing and checking linearity of transformations.
"""
from typing import Dict, List, Tuple
import sympy as sp
from utils import parse_transformation_expr, create_safe_namespace


def parse_transformation(expr_str: str, var_names: List[str]) -> sp.Matrix:
    """
    Parse transformation expression into SymPy Matrix.
    
    Args:
        expr_str: String like "(x, x+y, x-y)"
        var_names: List of variable names like ["x", "y"]
        
    Returns:
        SymPy Matrix representing the transformation
        
    Raises:
        ValueError: If parsing fails or expression is invalid
    """
    expressions = parse_transformation_expr(expr_str)
    namespace = create_safe_namespace(var_names)
    
    parsed_exprs = []
    for expr in expressions:
        try:
            # Use sympify with strict local_dict to prevent code injection
            parsed = sp.sympify(expr, locals=namespace, evaluate=True)
            parsed_exprs.append(parsed)
        except Exception as e:
            raise ValueError(f"Failed to parse expression '{expr}': {str(e)}")
    
    return sp.Matrix(parsed_exprs)


def check_linear_symbolic(F_expr: sp.Matrix, var_names: List[str]) -> Dict:
    """
    Check if transformation is linear using symbolic computation.
    
    Tests:
    1. F(u + v) = F(u) + F(v)  (Additivity)
    2. F(k * u) = k * F(u)      (Homogeneity/Scalar multiplication)
    
    A transformation is linear IFF BOTH conditions hold for ALL vectors u, v and scalars k.
    
    Args:
        F_expr: SymPy Matrix representing transformation F
        var_names: List of variable names
        
    Returns:
        Dictionary containing:
        - is_linear: bool
        - additivity_holds: bool
        - homogeneity_holds: bool
        - residual_add: Matrix of residuals for additivity
        - residual_scalar: Matrix of residuals for homogeneity
        - explanation: str
        - symbolic_data: dict with all symbolic expressions
    """
    n = len(var_names)
    
    # Create symbolic vectors u and v with generic symbols
    u_symbols = [sp.Symbol(f'u{i}', real=True) for i in range(n)]
    v_symbols = [sp.Symbol(f'v{i}', real=True) for i in range(n)]
    k = sp.Symbol('k', real=True)
    
    u = sp.Matrix(u_symbols)
    v = sp.Matrix(v_symbols)
    
    # Get the original variable symbols from F_expr
    original_vars = [sp.Symbol(var, real=True) for var in var_names]
    
    # === TEST 1: ADDITIVITY F(u+v) = F(u) + F(v) ===
    
    # Compute F(u): substitute original vars with u symbols
    F_u = F_expr.subs(list(zip(original_vars, u_symbols)))
    
    # Compute F(v): substitute original vars with v symbols
    F_v = F_expr.subs(list(zip(original_vars, v_symbols)))
    
    # Compute F(u + v): substitute original vars with (u + v)
    u_plus_v = [u_symbols[i] + v_symbols[i] for i in range(n)]
    F_u_plus_v = F_expr.subs(list(zip(original_vars, u_plus_v)))
    
    # Compute F(u) + F(v)
    F_u_add_F_v = F_u + F_v
    
    # Compute residual: R1 = F(u+v) - (F(u) + F(v))
    # Must be zero for linearity
    residual_add = F_u_plus_v - F_u_add_F_v
    
    # Apply expand first, then simplify for better symbolic manipulation
    residual_add = residual_add.applyfunc(lambda expr: sp.simplify(sp.expand(expr)))
    
    # === TEST 2: HOMOGENEITY F(k*u) = k*F(u) ===
    
    # Compute F(k*u): substitute original vars with k*u
    k_times_u = [k * u_symbols[i] for i in range(n)]
    F_ku = F_expr.subs(list(zip(original_vars, k_times_u)))
    
    # Compute k*F(u)
    k_F_u = k * F_u
    
    # Compute residual: R2 = F(k*u) - k*F(u)
    # Must be zero for linearity
    residual_scalar = F_ku - k_F_u
    
    # Apply expand first, then simplify
    residual_scalar = residual_scalar.applyfunc(lambda expr: sp.simplify(sp.expand(expr)))
    
    # === CHECK IF ALL RESIDUALS ARE EXACTLY ZERO ===
    
    # A function is linear IFF every entry in both residual matrices is exactly 0
    additivity_holds = all(sp.simplify(sp.expand(r)) == 0 for r in residual_add)
    homogeneity_holds = all(sp.simplify(sp.expand(r)) == 0 for r in residual_scalar)
    
    is_linear = additivity_holds and homogeneity_holds
    
    # Generate explanation (Bahasa Indonesia)
    explanation = []
    
    if is_linear:
        explanation.append("✅ Transformasi ini adalah LINEAR.")
        explanation.append("\nKedua properti terpenuhi:")
        explanation.append("1. F(u + v) = F(u) + F(v) ✓")
        explanation.append("2. F(k·u) = k·F(u) ✓")
    else:
        explanation.append("❌ Transformasi ini BUKAN LINEAR.")
        explanation.append("\nPelanggaran terdeteksi:")
        
        if not additivity_holds:
            explanation.append("1. F(u + v) ≠ F(u) + F(v) ✗")
            explanation.append(f"   Residu: {residual_add}")
        else:
            explanation.append("1. F(u + v) = F(u) + F(v) ✓")
        
        if not homogeneity_holds:
            explanation.append("2. F(k·u) ≠ k·F(u) ✗")
            explanation.append(f"   Residu: {residual_scalar}")
        else:
            explanation.append("2. F(k·u) = k·F(u) ✓")
    
    return {
        'is_linear': is_linear,
        'additivity_holds': additivity_holds,
        'homogeneity_holds': homogeneity_holds,
        'residual_add': residual_add,
        'residual_scalar': residual_scalar,
        'explanation': '\n'.join(explanation),
        'symbolic_data': {
            'u': u,
            'v': v,
            'k': k,
            'F_u': F_u,
            'F_v': F_v,
            'F_u_plus_v': F_u_plus_v,
            'F_u_add_F_v': F_u_add_F_v,
            'F_ku': F_ku,
            'k_F_u': k_F_u,
        }
    }


def generate_proof_steps(F_expr: sp.Matrix, var_names: List[str], result: Dict) -> List[Tuple[str, str]]:
    """
    Generate step-by-step proof for linearity check.
    
    Args:
        F_expr: Original transformation matrix
        var_names: List of variable names
        result: Result dictionary from check_linear_symbolic
        
    Returns:
        List of (step_title, step_content) tuples
    """
    steps = []
    
    # Step 0: Original transformation (Bahasa Indonesia)
    steps.append((
        "Langkah 0: Transformasi Asli F",
        f"F({', '.join(var_names)}) = {sp.pretty(F_expr)}"
    ))
    
    symbolic = result['symbolic_data']
    
    # Step 1: Define symbolic vectors
    steps.append((
        "Langkah 1: Definisikan Vektor Simbolik",
        f"u = {sp.pretty(symbolic['u'])}\n\nv = {sp.pretty(symbolic['v'])}\n\nk = konstanta skalar"
    ))
    
    # Step 2: Compute F(u)
    steps.append((
        "Langkah 2: Hitung F(u)",
        f"F(u) = {sp.pretty(symbolic['F_u'])}"
    ))
    
    # Step 3: Compute F(v)
    steps.append((
        "Langkah 3: Hitung F(v)",
        f"F(v) = {sp.pretty(symbolic['F_v'])}"
    ))
    
    # Step 4: Test Additivity
    steps.append((
        "Langkah 4: Uji Aditivitas - Hitung F(u + v)",
        f"F(u + v) = {sp.pretty(symbolic['F_u_plus_v'])}"
    ))
    
    steps.append((
        "Langkah 5: Hitung F(u) + F(v)",
        f"F(u) + F(v) = {sp.pretty(symbolic['F_u_add_F_v'])}"
    ))
    
    steps.append((
        "Langkah 6: Periksa apakah F(u + v) = F(u) + F(v)",
        f"Residu = F(u + v) - (F(u) + F(v)) = {sp.pretty(result['residual_add'])}\n\n"
        f"{'✅ Aditivitas terpenuhi (residu = 0)' if result['additivity_holds'] else '❌ Aditivitas GAGAL (residu ≠ 0)'}"
    ))
    
    # Step 7: Test Homogeneity
    steps.append((
        "Langkah 7: Uji Homogenitas - Hitung F(k·u)",
        f"F(k·u) = {sp.pretty(symbolic['F_ku'])}"
    ))
    
    steps.append((
        "Langkah 8: Hitung k·F(u)",
        f"k·F(u) = {sp.pretty(symbolic['k_F_u'])}"
    ))
    
    steps.append((
        "Langkah 9: Periksa apakah F(k·u) = k·F(u)",
        f"Residu = F(k·u) - k·F(u) = {sp.pretty(result['residual_scalar'])}\n\n"
        f"{'✅ Homogenitas terpenuhi (residu = 0)' if result['homogeneity_holds'] else '❌ Homogenitas GAGAL (residu ≠ 0)'}"
    ))
    
    # Final conclusion
    steps.append((
        "Kesimpulan",
        result['explanation']
    ))
    
    return steps


def detect_nonlinearity_reasons(F_expr: sp.Matrix, var_names: List[str]) -> List[str]:
    """
    Detect specific reasons why a transformation might be non-linear.
    
    Args:
        F_expr: Transformation matrix
        var_names: List of variable names
        
    Returns:
        List of detected issues
    """
    issues = []
    var_symbols = [sp.Symbol(var, real=True) for var in var_names]
    
    for i, expr in enumerate(F_expr):
        # Check for constant terms
        const_term = expr.as_independent(*var_symbols)[0]
        if const_term != 0:
            issues.append(f"Komponen {i+1}: Mengandung suku konstanta {const_term}")
        
        # Check for polynomial degree > 1
        if expr.is_polynomial(*var_symbols):
            poly = sp.Poly(expr, *var_symbols)
            if poly.total_degree() > 1:
                issues.append(f"Komponen {i+1}: Non-linear (derajat {poly.total_degree()})")
        
        # Check for products of different variables
        for var1 in var_symbols:
            for var2 in var_symbols:
                if var1 != var2:
                    if expr.has(var1 * var2):
                        issues.append(f"Komponen {i+1}: Mengandung perkalian {var1}*{var2}")
        
        # Check for transcendental functions
        if any(expr.has(func) for func in [sp.sin, sp.cos, sp.tan, sp.exp, sp.log]):
            issues.append(f"Komponen {i+1}: Mengandung fungsi transendental")
    
    return issues

