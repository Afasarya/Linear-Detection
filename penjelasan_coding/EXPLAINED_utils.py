"""
=============================================================================
UTILS.PY - UTILITY FUNCTIONS & SAFE PARSING
=============================================================================
File ini berisi fungsi-fungsi bantuan untuk:
1. Sanitasi input (keamanan)
2. Parsing variabel dan transformasi
3. Membuat namespace aman untuk SymPy
=============================================================================
"""

import re                # Library untuk regular expression (pattern matching)
from typing import List  # Type hints untuk dokumentasi kode
import sympy as sp       # Library matematika simbolik

# =============================================================================
# FUNGSI 1: SANITIZE INPUT - Keamanan input dari user
# =============================================================================

def sanitize_input(text: str) -> str:
    """
    TUJUAN: Mencegah code injection dari input user
    
    CARA KERJA:
    1. Cek apakah ada pattern berbahaya dalam input
    2. Jika ada → raise error
    3. Jika aman → return input yang sudah di-strip
    """
    
    # Daftar regex pattern yang BERBAHAYA dan harus ditolak
    dangerous_patterns = [
        r'__\w+__',      # Pattern: __nama__ (dunder methods seperti __import__)
                         # Kenapa berbahaya? Bisa akses internal Python
                         
        r'import\s+',    # Pattern: "import " (ada spasi setelahnya)
                         # Kenapa berbahaya? Bisa import library berbahaya
                         
        r'eval\s*\(',    # Pattern: "eval(" atau "eval  ("
                         # Kenapa berbahaya? Eval bisa eksekusi kode arbitrary
                         
        r'exec\s*\(',    # Pattern: "exec("
                         # Kenapa berbahaya? Exec bisa jalankan Python code
                         
        r'compile\s*\(', # Pattern: "compile("
                         # Kenapa berbahaya? Compile bisa kompilasi kode
                         
        r'open\s*\(',    # Pattern: "open("
                         # Kenapa berbahaya? Bisa baca file sistem
                         
        r'file\s*\(',    # Pattern: "file("
                         # Kenapa berbahaya? Bisa akses file
    ]
    
    # Loop setiap pattern dan cek apakah ada dalam input
    for pattern in dangerous_patterns:
        # re.search(): Cari pattern dalam text
        # re.IGNORECASE: Case insensitive (EVAL, eval, Eval semua terdeteksi)
        if re.search(pattern, text, re.IGNORECASE):
            # Jika ditemukan → TOLAK dengan raise error
            raise ValueError(f"Forbidden pattern detected: {pattern}")
    
    # Jika aman → return text yang sudah di-strip (hapus spasi di awal/akhir)
    return text.strip()


# =============================================================================
# FUNGSI 2: PARSE VARIABLES - Parse variabel dari string
# =============================================================================

def parse_variables(var_str: str) -> List[str]:
    """
    TUJUAN: Ubah string "x, y, z" menjadi list ["x", "y", "z"]
    
    INPUT CONTOH: "x, y, z"
    OUTPUT: ["x", "y", "z"]
    
    ALUR:
    1. Sanitasi input (cek keamanan)
    2. Split by comma
    3. Validasi setiap nama variabel
    4. Return list variabel
    """
    
    # STEP 1: Sanitasi input untuk keamanan
    var_str = sanitize_input(var_str)
    
    # STEP 2: Split string berdasarkan koma
    # Contoh: "x, y, z" → ["x", " y", " z"]
    # .strip() pada setiap elemen untuk hapus spasi
    # Hasil: ["x", "y", "z"]
    vars_list = [v.strip() for v in var_str.split(',')]
    
    # STEP 3: Validasi setiap nama variabel
    for var in vars_list:
        # Regex pattern untuk nama variabel yang VALID:
        # ^[a-zA-Z]       → Harus mulai dengan huruf (a-z atau A-Z)
        # [a-zA-Z0-9_]*   → Diikuti oleh huruf/angka/underscore (0 atau lebih)
        # $               → Akhir string
        #
        # VALID: x, y, var1, my_var, ABC
        # INVALID: 1x (mulai angka), x-y (ada dash), x+y (ada operator)
        
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', var):
            raise ValueError(f"Invalid variable name: {var}")
    
    # STEP 4: Return list variabel yang sudah valid
    return vars_list


# =============================================================================
# FUNGSI 3: PARSE TRANSFORMATION EXPR - Parse ekspresi transformasi
# =============================================================================

def parse_transformation_expr(expr_str: str) -> List[str]:
    """
    TUJUAN: Parse string transformasi menjadi list ekspresi
    
    INPUT CONTOH: "(x + y, 2*x - y, z)"
    OUTPUT: ["x + y", "2*x - y", "z"]
    
    FITUR SPECIAL: Handle nested parentheses!
    Contoh: "(sin(x, y), z)" → ["sin(x, y)", "z"]
    Bukan: ["sin(x", "y)", "z"] ← SALAH!
    
    ALUR:
    1. Sanitasi input
    2. Hapus kurung luar (jika ada)
    3. Split by comma DENGAN tracking kurung nested
    4. Return list ekspresi
    """
    
    # STEP 1: Sanitasi input
    expr_str = sanitize_input(expr_str)
    
    # STEP 2: Hapus kurung luar jika ada
    expr_str = expr_str.strip()  # Hapus spasi dulu
    
    # Cek apakah ada kurung luar
    # Contoh: "(x, y)" → "x, y"
    if expr_str.startswith('(') and expr_str.endswith(')'):
        expr_str = expr_str[1:-1]  # Slice: ambil dari index 1 sampai sebelum terakhir
    
    # STEP 3: Split by comma dengan tracking nested parentheses
    
    expressions = []        # List hasil akhir
    current_expr = ""       # Buffer untuk ekspresi saat ini
    paren_depth = 0         # Counter kedalaman kurung
    
    # Loop setiap karakter dalam string
    for char in expr_str:
        
        if char == '(':
            # Ketemu kurung buka → masuk lebih dalam
            paren_depth += 1          # Increment depth
            current_expr += char      # Tambah char ke buffer
            
        elif char == ')':
            # Ketemu kurung tutup → keluar satu level
            paren_depth -= 1          # Decrement depth
            current_expr += char      # Tambah char ke buffer
            
        elif char == ',' and paren_depth == 0:
            # Ketemu koma DAN kita di level 0 (tidak di dalam kurung)
            # Ini berarti ini adalah SEPARATOR antar ekspresi
            
            expressions.append(current_expr.strip())  # Simpan ekspresi saat ini
            current_expr = ""                         # Reset buffer
            
        else:
            # Karakter biasa → tambah ke buffer
            current_expr += char
    
    # STEP 4: Jangan lupa ekspresi terakhir (setelah koma terakhir)
    if current_expr.strip():  # Jika ada isinya
        expressions.append(current_expr.strip())
    
    # Return list ekspresi
    return expressions


# =============================================================================
# FUNGSI 4: CREATE SAFE NAMESPACE - Buat namespace aman untuk SymPy
# =============================================================================

def create_safe_namespace(var_names: List[str]) -> dict:
    """
    TUJUAN: Buat dictionary namespace untuk parsing SymPy yang AMAN
    
    NAMESPACE berisi:
    1. Fungsi matematika yang diperbolehkan (sin, cos, exp, dll)
    2. Konstanta matematika (pi, E)
    3. Simbol variabel dari user
    
    PENTING: User variables OVERRIDE constants!
    - Jika user define variabel 'e' → jadi Symbol('e'), BUKAN Euler constant
    - Ini fix bug: transformasi (a + 4*b, 2*c + 2*e - b, d + c + e, a + 2*b)
      Variable 'e' di sini adalah variabel, bukan e=2.71828...
    
    INPUT: ["x", "y", "z"]
    OUTPUT: {
        'sin': sp.sin,
        'cos': sp.cos,
        ...
        'pi': sp.pi,
        'E': sp.E,
        'x': Symbol('x', real=True),
        'y': Symbol('y', real=True),
        'z': Symbol('z', real=True)
    }
    """
    
    # Inisialisasi namespace kosong
    namespace = {}
    
    # STEP 1: Tambah fungsi matematika yang AMAN dan diperbolehkan
    namespace.update({
        'sin': sp.sin,    # Fungsi sinus: sin(x)
        'cos': sp.cos,    # Fungsi cosinus: cos(x)
        'tan': sp.tan,    # Fungsi tangen: tan(x)
        'exp': sp.exp,    # Fungsi eksponensial: exp(x) = e^x
        'log': sp.log,    # Fungsi logaritma natural: log(x) = ln(x)
        'sqrt': sp.sqrt,  # Fungsi akar kuadrat: sqrt(x) = √x
        'abs': sp.Abs,    # Fungsi absolut: abs(x) = |x|
        'pi': sp.pi,      # Konstanta π (pi) = 3.14159265...
        'E': sp.E,        # Konstanta e (Euler) = 2.71828... KAPITAL!
    })
    
    # CATATAN: Kenapa 'E' pakai kapital?
    # - Agar tidak konflik dengan variabel 'e' dari user
    # - User bisa pakai 'e' sebagai variabel
    # - Jika perlu Euler's constant → pakai 'E' (kapital)
    
    # STEP 2: Tambah variabel user - INI OVERRIDE CONSTANTS!
    # Loop setiap nama variabel
    for var in var_names:
        # Buat SymPy Symbol dengan properti:
        # - real=True: Bilangan real (bukan complex)
        # 
        # PENTING: Ini ditambahkan SETELAH constants
        # Jadi jika ada konflik, user variable MENANG!
        namespace[var] = sp.Symbol(var, real=True)
    
    # Return namespace yang siap dipakai
    return namespace


# =============================================================================
# FUNGSI 5 & 6: FORMAT MATRIX - Helper functions untuk format output
# =============================================================================

def format_matrix_latex(matrix: sp.Matrix) -> str:
    """
    TUJUAN: Convert SymPy Matrix → LaTeX string
    
    INPUT: Matrix([[x + y], [2*x]])
    OUTPUT: "\\begin{bmatrix}x + y\\\\2x\\end{bmatrix}"
    
    DIGUNAKAN: Untuk st.latex() di Streamlit
    """
    return sp.latex(matrix)  # SymPy built-in function


def format_matrix_pretty(matrix: sp.Matrix) -> str:
    """
    TUJUAN: Convert SymPy Matrix → ASCII art string
    
    INPUT: Matrix([[x + y], [2*x]])
    OUTPUT: 
    ⎡x + y⎤
    ⎢     ⎥
    ⎣ 2⋅x ⎦
    
    DIGUNAKAN: Untuk st.code() di Streamlit atau print di terminal
    """
    return sp.pretty(matrix)  # SymPy built-in function


# =============================================================================
# END OF UTILS.PY
# =============================================================================

