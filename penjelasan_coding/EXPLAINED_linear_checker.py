"""
=============================================================================
LINEAR_CHECKER.PY - CORE LOGIC PERHITUNGAN TRANSFORMASI LINEAR
=============================================================================
File ini adalah OTAK dari aplikasi!

Berisi:
1. parse_transformation() - Parse string → SymPy Matrix
2. check_linear_symbolic() - ⭐ FUNGSI INTI! Cek linearitas secara simbolik
3. generate_proof_steps() - Generate langkah-langkah pembuktian
4. detect_nonlinearity_reasons() - Deteksi alasan non-linear

TEORI TRANSFORMASI LINEAR:
Transformasi F: V → W adalah LINEAR jika dan hanya jika:
    1. F(u + v) = F(u) + F(v)  [ADITIVITAS]
    2. F(k·u) = k·F(u)         [HOMOGENITAS]

Jika salah satu TIDAK terpenuhi → NON-LINEAR
=============================================================================
"""

from typing import Dict, List, Tuple  # Type hints
import sympy as sp                     # Library matematika simbolik
from utils import parse_transformation_expr, create_safe_namespace


# =============================================================================
# FUNGSI 1: PARSE TRANSFORMATION - Parse string menjadi SymPy Matrix
# =============================================================================

def parse_transformation(expr_str: str, var_names: List[str]) -> sp.Matrix:
    """
    TUJUAN: Convert string transformasi → SymPy Matrix
    
    INPUT CONTOH:
        expr_str = "(x + 2*y, 3*x - y)"
        var_names = ["x", "y"]
    
    OUTPUT:
        Matrix([
            [x + 2*y],
            [3*x - y]
        ])
    
    ALUR:
    1. Parse string → list ekspresi
    2. Buat namespace aman
    3. Convert setiap ekspresi string → SymPy expression
    4. Gabung menjadi Matrix
    """
    
    # STEP 1: Parse string "(x, y)" → ["x", "y"]
    # Menggunakan helper function dari utils.py
    expressions = parse_transformation_expr(expr_str)
    # Hasil: ["x + 2*y", "3*x - y"]
    
    # STEP 2: Buat namespace aman untuk parsing
    # Namespace berisi: fungsi math (sin, cos), konstanta (pi), variabel user
    namespace = create_safe_namespace(var_names)
    # Hasil: {'x': Symbol('x'), 'y': Symbol('y'), 'sin': sp.sin, ...}
    
    # STEP 3: Convert setiap string expression → SymPy expression
    parsed_exprs = []  # List untuk simpan hasil parsing
    
    for expr in expressions:  # Loop setiap ekspresi
        try:
            # sp.sympify(): Fungsi KUNCI untuk parse string → SymPy
            # Parameter:
            #   - expr: String yang mau di-parse
            #   - locals=namespace: KEAMANAN! Hanya allow simbol di namespace
            #   - evaluate=True: Auto-simplify hasil
            #
            # Contoh: sympify("x + 2*y", locals=namespace)
            #         → Symbol('x') + 2*Symbol('y')
            #         → x + 2*y (SymPy expression)
            parsed = sp.sympify(expr, locals=namespace, evaluate=True)
            
            # Append ke list hasil
            parsed_exprs.append(parsed)
            
        except Exception as e:
            # Jika parsing gagal (syntax error, variabel unknown, dll)
            # → raise error dengan pesan yang jelas
            raise ValueError(f"Failed to parse expression '{expr}': {str(e)}")
    
    # STEP 4: Convert list expressions → Column Matrix
    # [x + 2*y, 3*x - y] → Matrix([[x + 2*y], [3*x - y]])
    return sp.Matrix(parsed_exprs)


# =============================================================================
# ⭐⭐⭐ FUNGSI 2: CHECK LINEAR SYMBOLIC - FUNGSI PALING PENTING! ⭐⭐⭐
# =============================================================================

def check_linear_symbolic(F_expr: sp.Matrix, var_names: List[str]) -> Dict:
    """
    ⭐⭐⭐ INI FUNGSI INTI APLIKASI! ⭐⭐⭐
    
    TUJUAN: Cek apakah transformasi LINEAR menggunakan PURE SYMBOLIC COMPUTATION
    
    CARA KERJA:
    1. Buat vektor simbolik u, v, dan skalar k
    2. TEST 1: Cek F(u+v) = F(u) + F(v)  [ADITIVITAS]
    3. TEST 2: Cek F(k·u) = k·F(u)       [HOMOGENITAS]
    4. Hitung residual (sisa) dari kedua test
    5. Jika residual = 0 → LINEAR, jika ≠ 0 → NON-LINEAR
    
    CONTOH:
    Input: F(x, y) = (x + y, 2*x)
    
    Proses:
    - Buat u = [u0, u1], v = [v0, v1]
    - F(u) = [u0 + u1, 2*u0]
    - F(v) = [v0 + v1, 2*v0]
    - F(u+v) = [(u0+v0) + (u1+v1), 2*(u0+v0)] = [u0+v0+u1+v1, 2*u0+2*v0]
    - F(u)+F(v) = [u0+u1+v0+v1, 2*u0+2*v0]
    - Residual = F(u+v) - (F(u)+F(v)) = [0, 0] ✅ LINEAR!
    
    INPUT:
        F_expr: Matrix transformasi, contoh Matrix([[x + y], [2*x]])
        var_names: List nama variabel, contoh ["x", "y"]
    
    OUTPUT:
        Dictionary berisi:
        - is_linear: True/False
        - additivity_holds: True/False (test 1)
        - homogeneity_holds: True/False (test 2)
        - residual_add: Matrix residual test 1
        - residual_scalar: Matrix residual test 2
        - explanation: String penjelasan
        - symbolic_data: Dict dengan semua ekspresi simbolik
    """
    
    # =========================================================================
    # SETUP: Buat Vektor Simbolik Generic
    # =========================================================================
    
    n = len(var_names)  # Jumlah variabel (dimensi input)
    # Contoh: var_names = ["x", "y"] → n = 2
    
    # Buat simbol GENERIC u0, u1, u2, ...
    # Kenapa generic? Karena kita mau test untuk SEMUA kemungkinan vektor
    # Bukan hanya untuk x, y spesifik
    u_symbols = [sp.Symbol(f'u{i}', real=True) for i in range(n)]
    # Contoh: n=2 → u_symbols = [u0, u1]
    # Contoh: n=3 → u_symbols = [u0, u1, u2]
    
    # Buat simbol generic v0, v1, v2, ...
    v_symbols = [sp.Symbol(f'v{i}', real=True) for i in range(n)]
    # Contoh: n=2 → v_symbols = [v0, v1]
    
    # Buat simbol untuk konstanta skalar
    k = sp.Symbol('k', real=True)
    # k bisa berisi SEMBARANG bilangan real
    
    # Convert list symbols → Column Matrix (vektor kolom)
    u = sp.Matrix(u_symbols)  # u = [u0, u1]ᵀ
    v = sp.Matrix(v_symbols)  # v = [v0, v1]ᵀ
    
    # Get simbol variabel ASLI dari F_expr
    # F_expr mengandung x, y → kita perlu simbol x, y untuk substitusi nanti
    original_vars = [sp.Symbol(var, real=True) for var in var_names]
    # Contoh: original_vars = [Symbol('x'), Symbol('y')]
    
    
    # =========================================================================
    # ⭐ TEST 1: ADITIVITAS - F(u + v) = F(u) + F(v) ⭐
    # =========================================================================
    
    # Langkah 1a: Hitung F(u)
    # Cara: Ganti variabel asli (x, y) dengan simbol u (u0, u1)
    # 
    # Contoh:
    #   F_expr = Matrix([[x + y], [2*x]])
    #   Ganti x → u0, y → u1
    #   F(u) = Matrix([[u0 + u1], [2*u0]])
    
    F_u = F_expr.subs(list(zip(original_vars, u_symbols)))
    # zip(original_vars, u_symbols) = [(x, u0), (y, u1)]
    # .subs() melakukan substitusi: x→u0, y→u1
    
    # Langkah 1b: Hitung F(v)
    # Sama seperti F(u), tapi dengan v
    # F(v) = Matrix([[v0 + v1], [2*v0]])
    F_v = F_expr.subs(list(zip(original_vars, v_symbols)))
    
    # Langkah 1c: Hitung F(u + v)
    # Trik: Buat list [u0+v0, u1+v1, ...] lalu substitusi
    # 
    # Contoh:
    #   u_plus_v = [u0+v0, u1+v1]
    #   Ganti x → (u0+v0), y → (u1+v1)
    #   F(u+v) = Matrix([[(u0+v0) + (u1+v1)], [2*(u0+v0)]])
    #          = Matrix([[u0 + v0 + u1 + v1], [2*u0 + 2*v0]])
    
    u_plus_v = [u_symbols[i] + v_symbols[i] for i in range(n)]
    F_u_plus_v = F_expr.subs(list(zip(original_vars, u_plus_v)))
    
    # Langkah 1d: Hitung F(u) + F(v)
    # Ini simple: tinggal tambah dua matrix
    # F(u) + F(v) = Matrix([[u0+u1], [2*u0]]) + Matrix([[v0+v1], [2*v0]])
    #             = Matrix([[u0+u1+v0+v1], [2*u0+2*v0]])
    F_u_add_F_v = F_u + F_v
    
    # Langkah 1e: Hitung RESIDUAL (sisa)
    # Residual = F(u+v) - (F(u) + F(v))
    # 
    # Jika LINEAR:
    #   F(u+v) = F(u) + F(v)
    #   Residual = 0
    # 
    # Jika NON-LINEAR:
    #   F(u+v) ≠ F(u) + F(v)
    #   Residual ≠ 0
    # 
    # Contoh (LINEAR):
    #   F(u+v) = [[u0+v0+u1+v1], [2*u0+2*v0]]
    #   F(u)+F(v) = [[u0+u1+v0+v1], [2*u0+2*v0]]
    #   Residual = [[0], [0]] ✅
    
    residual_add = F_u_plus_v - F_u_add_F_v
    
    # Langkah 1f: SIMPLIFY residual
    # Kenapa perlu simplify?
    # - SymPy tidak auto-simplify semua ekspresi
    # - Contoh: u0 + v0 - u0 - v0 mungkin tidak langsung jadi 0
    # - Kita perlu expand + simplify
    # 
    # .applyfunc(): Apply function ke setiap elemen matrix
    # sp.expand(): Buka kurung/distribusikan
    #   Contoh: (a+b)*(c+d) → ac + ad + bc + bd
    # sp.simplify(): Simplify ekspresi
    #   Contoh: x + x → 2*x, x - x → 0
    # 
    # PENTING: Urutan expand → simplify!
    # Beberapa ekspresi butuh expand dulu sebelum bisa simplify
    
    residual_add = residual_add.applyfunc(lambda expr: sp.simplify(sp.expand(expr)))
    
    
    # =========================================================================
    # ⭐ TEST 2: HOMOGENITAS - F(k·u) = k·F(u) ⭐
    # =========================================================================
    
    # Langkah 2a: Hitung F(k·u)
    # Cara: Ganti variabel asli (x, y) dengan (k*u0, k*u1)
    # 
    # Contoh:
    #   F_expr = Matrix([[x + y], [2*x]])
    #   Ganti x → k*u0, y → k*u1
    #   F(k·u) = Matrix([[k*u0 + k*u1], [2*k*u0]])
    #          = Matrix([[k*(u0 + u1)], [2*k*u0]]) (setelah factor)
    
    k_times_u = [k * u_symbols[i] for i in range(n)]  # [k*u0, k*u1, ...]
    F_ku = F_expr.subs(list(zip(original_vars, k_times_u)))
    
    # Langkah 2b: Hitung k·F(u)
    # Ini simple: kalikan skalar k dengan matrix F(u)
    # k·F(u) = k * Matrix([[u0+u1], [2*u0]])
    #        = Matrix([[k*(u0+u1)], [2*k*u0]])
    k_F_u = k * F_u
    
    # Langkah 2c: Hitung RESIDUAL
    # Residual = F(k·u) - k·F(u)
    # 
    # Jika LINEAR:
    #   F(k·u) = k·F(u)
    #   Residual = 0
    # 
    # Jika NON-LINEAR:
    #   F(k·u) ≠ k·F(u)
    #   Residual ≠ 0
    # 
    # Contoh LINEAR:
    #   F(k·u) = [[k*(u0+u1)], [2*k*u0]]
    #   k·F(u) = [[k*(u0+u1)], [2*k*u0]]
    #   Residual = [[0], [0]] ✅
    # 
    # Contoh NON-LINEAR (F(x,y) = (x², y)):
    #   F(k·u) = [[(k*u0)²], [k*u1]] = [[k²*u0²], [k*u1]]
    #   k·F(u) = k·[[u0²], [u1]] = [[k*u0²], [k*u1]]
    #   Residual = [[k²*u0² - k*u0²], [0]] = [[k*(k-1)*u0²], [0]] ≠ 0 ❌
    
    residual_scalar = F_ku - k_F_u
    
    # Langkah 2d: SIMPLIFY residual
    residual_scalar = residual_scalar.applyfunc(lambda expr: sp.simplify(sp.expand(expr)))
    
    
    # =========================================================================
    # ✅ CEK HASIL: Apakah residual = 0?
    # =========================================================================
    
    # Aditivitas terpenuhi jika SEMUA entry residual_add = 0
    # all(): Return True jika semua elemen True
    # for r in residual_add: Loop setiap elemen matrix
    # sp.simplify(sp.expand(r)) == 0: Cek apakah = 0 (dengan simplify lagi untuk jaga-jaga)
    additivity_holds = all(sp.simplify(sp.expand(r)) == 0 for r in residual_add)
    
    # Homogenitas terpenuhi jika SEMUA entry residual_scalar = 0
    homogeneity_holds = all(sp.simplify(sp.expand(r)) == 0 for r in residual_scalar)
    
    # Transformasi LINEAR jika KEDUA syarat terpenuhi
    # Jika salah satu gagal → NON-LINEAR
    is_linear = additivity_holds and homogeneity_holds
    
    
    # =========================================================================
    # 📝 GENERATE EXPLANATION (Bahasa Indonesia)
    # =========================================================================
    
    explanation = []  # List untuk simpan baris-baris penjelasan
    
    if is_linear:
        # Jika LINEAR → pesan sukses
        explanation.append("✅ Transformasi ini adalah LINEAR.")
        explanation.append("\nKedua properti terpenuhi:")
        explanation.append("1. F(u + v) = F(u) + F(v) ✓")
        explanation.append("2. F(k·u) = k·F(u) ✓")
    else:
        # Jika NON-LINEAR → jelaskan mana yang gagal
        explanation.append("❌ Transformasi ini BUKAN LINEAR.")
        explanation.append("\nPelanggaran terdeteksi:")
        
        # Cek test 1 (aditivitas)
        if not additivity_holds:
            explanation.append("1. F(u + v) ≠ F(u) + F(v) ✗")
            explanation.append(f"   Residu: {residual_add}")
        else:
            explanation.append("1. F(u + v) = F(u) + F(v) ✓")
        
        # Cek test 2 (homogenitas)
        if not homogeneity_holds:
            explanation.append("2. F(k·u) ≠ k·F(u) ✗")
            explanation.append(f"   Residu: {residual_scalar}")
        else:
            explanation.append("2. F(k·u) = k·F(u) ✓")
    
    
    # =========================================================================
    # 📦 RETURN RESULT (Dictionary lengkap)
    # =========================================================================
    
    return {
        # Hasil utama
        'is_linear': is_linear,                      # True/False: Apakah linear?
        'additivity_holds': additivity_holds,        # True/False: Test 1 lulus?
        'homogeneity_holds': homogeneity_holds,      # True/False: Test 2 lulus?
        
        # Residual (untuk debugging/display)
        'residual_add': residual_add,                # Matrix residual test 1
        'residual_scalar': residual_scalar,          # Matrix residual test 2
        
        # Penjelasan dalam Bahasa Indonesia
        'explanation': '\n'.join(explanation),       # String penjelasan lengkap
        
        # Data simbolik (untuk ditampilkan di UI)
        'symbolic_data': {
            'u': u,                        # Vektor u = [u0, u1, ...]
            'v': v,                        # Vektor v = [v0, v1, ...]
            'k': k,                        # Skalar k
            'F_u': F_u,                    # F(u)
            'F_v': F_v,                    # F(v)
            'F_u_plus_v': F_u_plus_v,      # F(u+v)
            'F_u_add_F_v': F_u_add_F_v,    # F(u) + F(v)
            'F_ku': F_ku,                  # F(k·u)
            'k_F_u': k_F_u,                # k·F(u)
        }
    }


# =============================================================================
# FUNGSI 3: GENERATE PROOF STEPS - Format langkah-langkah untuk UI
# =============================================================================

def generate_proof_steps(F_expr: sp.Matrix, var_names: List[str], result: Dict) -> List[Tuple[str, str]]:
    """
    TUJUAN: Generate langkah-langkah pembuktian untuk ditampilkan di UI
    
    FUNGSI INI HANYA FORMATTING, tidak ada perhitungan baru!
    Semua data sudah dihitung oleh check_linear_symbolic()
    
    OUTPUT: List of tuples (title, content)
    Contoh: [
        ("Langkah 0: Transformasi Asli F", "F(x, y) = ..."),
        ("Langkah 1: Definisikan Vektor Simbolik", "u = [u0, u1]..."),
        ...
    ]
    """
    
    steps = []  # List untuk simpan (title, content) tuples
    
    # Langkah 0: Transformasi asli
    steps.append((
        "Langkah 0: Transformasi Asli F",
        f"F({', '.join(var_names)}) = {sp.pretty(F_expr)}"
        # sp.pretty(): Format matrix sebagai ASCII art
    ))
    
    # Get symbolic data dari result
    symbolic = result['symbolic_data']
    
    # Langkah 1: Definisi vektor simbolik
    steps.append((
        "Langkah 1: Definisikan Vektor Simbolik",
        f"u = {sp.pretty(symbolic['u'])}\n\n"
        f"v = {sp.pretty(symbolic['v'])}\n\n"
        f"k = konstanta skalar"
    ))
    
    # Langkah 2: F(u)
    steps.append((
        "Langkah 2: Hitung F(u)",
        f"F(u) = {sp.pretty(symbolic['F_u'])}"
    ))
    
    # Langkah 3: F(v)
    steps.append((
        "Langkah 3: Hitung F(v)",
        f"F(v) = {sp.pretty(symbolic['F_v'])}"
    ))
    
    # Langkah 4: F(u+v)
    steps.append((
        "Langkah 4: Uji Aditivitas - Hitung F(u + v)",
        f"F(u + v) = {sp.pretty(symbolic['F_u_plus_v'])}"
    ))
    
    # Langkah 5: F(u) + F(v)
    steps.append((
        "Langkah 5: Hitung F(u) + F(v)",
        f"F(u) + F(v) = {sp.pretty(symbolic['F_u_add_F_v'])}"
    ))
    
    # Langkah 6: Cek aditivitas
    steps.append((
        "Langkah 6: Periksa apakah F(u + v) = F(u) + F(v)",
        f"Residu = F(u + v) - (F(u) + F(v)) = {sp.pretty(result['residual_add'])}\n\n"
        f"{'✅ Aditivitas terpenuhi (residu = 0)' if result['additivity_holds'] else '❌ Aditivitas GAGAL (residu ≠ 0)'}"
    ))
    
    # Langkah 7: F(k·u)
    steps.append((
        "Langkah 7: Uji Homogenitas - Hitung F(k·u)",
        f"F(k·u) = {sp.pretty(symbolic['F_ku'])}"
    ))
    
    # Langkah 8: k·F(u)
    steps.append((
        "Langkah 8: Hitung k·F(u)",
        f"k·F(u) = {sp.pretty(symbolic['k_F_u'])}"
    ))
    
    # Langkah 9: Cek homogenitas
    steps.append((
        "Langkah 9: Periksa apakah F(k·u) = k·F(u)",
        f"Residu = F(k·u) - k·F(u) = {sp.pretty(result['residual_scalar'])}\n\n"
        f"{'✅ Homogenitas terpenuhi (residu = 0)' if result['homogeneity_holds'] else '❌ Homogenitas GAGAL (residu ≠ 0)'}"
    ))
    
    # Kesimpulan
    steps.append((
        "Kesimpulan",
        result['explanation']  # Penjelasan yang sudah dibuat di check_linear_symbolic()
    ))
    
    return steps


# =============================================================================
# FUNGSI 4: DETECT NONLINEARITY REASONS - Deteksi alasan non-linear
# =============================================================================

def detect_nonlinearity_reasons(F_expr: sp.Matrix, var_names: List[str]) -> List[str]:
    """
    TUJUAN: Deteksi ALASAN SPESIFIK kenapa transformasi non-linear
    
    CEK 4 HAL:
    1. Konstanta (x + 1) → non-linear karena F(0) ≠ 0
    2. Derajat > 1 (x²) → non-linear
    3. Perkalian antar variabel (x*y) → non-linear
    4. Fungsi transendental (sin, cos, exp) → biasanya non-linear
    
    OUTPUT: List string alasan
    Contoh: ["Komponen 1: Mengandung suku konstanta 1",
             "Komponen 2: Non-linear (derajat 2)"]
    """
    
    issues = []  # List untuk simpan alasan
    var_symbols = [sp.Symbol(var, real=True) for var in var_names]
    
    # Loop setiap komponen transformasi
    for i, expr in enumerate(F_expr):
        # expr adalah satu komponen, misal: x² + y
        
        # =====================================================================
        # CEK 1: Konstanta
        # =====================================================================
        # Transformasi linear harus F(0) = 0
        # Jika ada konstanta → F(0) = konstanta ≠ 0 → non-linear
        # 
        # .as_independent(*var_symbols):
        #   Pisahkan ekspresi menjadi (konstanta, bagian_dengan_variabel)
        #   Contoh: 2*x + 3 → (3, 2*x)
        #   [0] = ambil bagian konstanta
        
        const_term = expr.as_independent(*var_symbols)[0]
        if const_term != 0:
            issues.append(f"Komponen {i+1}: Mengandung suku konstanta {const_term}")
        
        # =====================================================================
        # CEK 2: Derajat Polinomial > 1
        # =====================================================================
        # Linear: derajat maksimal 1 (x, 2*y, 3*x + 4*y)
        # Non-linear: derajat > 1 (x², x³, x²*y)
        
        if expr.is_polynomial(*var_symbols):  # Cek apakah polinomial
            poly = sp.Poly(expr, *var_symbols)  # Convert ke objek Poly
            
            # total_degree(): Derajat tertinggi
            # Contoh: x² → degree = 2
            #         x²*y → degree = 3 (2+1)
            #         3*x + 2*y → degree = 1
            if poly.total_degree() > 1:
                issues.append(f"Komponen {i+1}: Non-linear (derajat {poly.total_degree()})")
        
        # =====================================================================
        # CEK 3: Perkalian Antar Variabel Berbeda
        # =====================================================================
        # Linear: 2*x, 3*y (variabel sendiri)
        # Non-linear: x*y, y*z (perkalian antar variabel)
        
        for var1 in var_symbols:
            for var2 in var_symbols:
                if var1 != var2:  # Variabel berbeda
                    # .has(): Cek apakah ekspresi mengandung subexpression
                    if expr.has(var1 * var2):
                        issues.append(f"Komponen {i+1}: Mengandung perkalian {var1}*{var2}")
        
        # =====================================================================
        # CEK 4: Fungsi Transendental
        # =====================================================================
        # Fungsi transendental (sin, cos, exp, log) biasanya non-linear
        # Kecuali kasus khusus, tapi umumnya non-linear
        
        transcendental_funcs = [sp.sin, sp.cos, sp.tan, sp.exp, sp.log]
        if any(expr.has(func) for func in transcendental_funcs):
            issues.append(f"Komponen {i+1}: Mengandung fungsi transendental")
    
    return issues


# =============================================================================
# END OF LINEAR_CHECKER.PY
# =============================================================================

