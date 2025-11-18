# 📚 PENJELASAN LENGKAP ALUR CODING

## 🎯 RINGKASAN APLIKASI

Aplikasi ini adalah **Detektor Transformasi Linear** yang menggunakan **komputasi simbolik** (bukan numerik) untuk memverifikasi apakah suatu transformasi matematika adalah linear.

### **Teori Dasar:**
Transformasi F: V → W adalah **LINEAR** jika dan hanya jika:
1. **F(u + v) = F(u) + F(v)** [ADITIVITAS]
2. **F(k·u) = k·F(u)** [HOMOGENITAS]

---

## 📁 STRUKTUR FILE & FUNGSINYA

```
Project/
│
├── app.py                  ⭐ UI Frontend (Streamlit)
├── linear_checker.py       ⭐⭐⭐ OTAK - Logika perhitungan linear
├── utils.py                🔐 Keamanan & parsing
├── viz.py                  📊 Visualisasi 2D/3D
│
├── EXPLAINED_app.py        📝 Penjelasan app.py dengan comment lengkap
├── EXPLAINED_linear_checker.py  📝 Penjelasan linear_checker.py
├── EXPLAINED_utils.py      📝 Penjelasan utils.py
└── EXPLAINED_viz.py        📝 Penjelasan viz.py
```

---

## 🔄 ALUR LENGKAP APLIKASI (Step by Step)

### **FASE 0: STARTUP**
```
1. User jalankan: streamlit run app.py
2. Streamlit load app.py
3. Import semua dependencies:
   - linear_checker.py → check_linear_symbolic()
   - utils.py → parse_variables(), create_safe_namespace()
   - viz.py → visualize_2d(), visualize_3d()
4. Setup CSS styling
5. Initialize session state (untuk history)
6. Tampilkan landing page
```

---

### **FASE 1: INPUT (Sidebar)**

#### **1.1. User Input**
```python
# User mengisi:
- Variabel: "x, y, z"
- Transformasi: "(x + y, 2*x, z)"
- Jumlah sampel: 5 (slider)
```

#### **1.2. User Klik "Deteksi & Visualisasi"**
```python
detect_button = st.button("🚀 Deteksi & Visualisasi")
# Ketika diklik → detect_button = True
# Streamlit re-run seluruh script dengan detect_button = True
```

---

### **FASE 2: PARSING & VALIDASI**

#### **2.1. Parse Variabel**
```python
# File: utils.py, Fungsi: parse_variables()

INPUT: "x, y, z"
│
├─► sanitize_input("x, y, z")
│   └─► Cek: ada pattern berbahaya? (eval, import, dll)
│       └─► Aman! Return "x, y, z"
│
├─► Split by comma: ["x", "y", "z"]
│
├─► Validasi setiap variabel dengan regex:
│   ├─► "x" ✅ Valid (mulai huruf)
│   ├─► "y" ✅ Valid
│   └─► "z" ✅ Valid
│
OUTPUT: ["x", "y", "z"]
```

#### **2.2. Parse Transformasi**
```python
# File: linear_checker.py, Fungsi: parse_transformation()

INPUT: "(x + y, 2*x, z)", ["x", "y", "z"]
│
├─► parse_transformation_expr("(x + y, 2*x, z)")
│   │   # File: utils.py
│   │
│   ├─► Hapus kurung luar: "x + y, 2*x, z"
│   │
│   └─► Smart split dengan tracking kurung nested:
│       │   # Loop setiap karakter, tracking paren_depth
│       │   # Split hanya di koma level 0
│       │
│       OUTPUT: ["x + y", "2*x", "z"]
│
├─► create_safe_namespace(["x", "y", "z"])
│   │   # File: utils.py
│   │
│   ├─► Buat namespace dict
│   ├─► Tambah fungsi math: sin, cos, exp, dll
│   ├─► Tambah konstanta: pi, E
│   ├─► Tambah user variables (OVERRIDE constants!)
│   │   └─► Ini fix bug untuk variabel 'e'
│   │
│   OUTPUT: {
│       'sin': sp.sin,
│       'x': Symbol('x', real=True),
│       'y': Symbol('y', real=True),
│       'z': Symbol('z', real=True),
│       ...
│   }
│
├─► Loop setiap ekspresi string:
│   │
│   ├─► sp.sympify("x + y", locals=namespace)
│   │   └─► Convert string → SymPy expression
│   │   └─► x + y (SymPy Add object)
│   │
│   ├─► sp.sympify("2*x", locals=namespace)
│   │   └─► 2*x (SymPy Mul object)
│   │
│   └─► sp.sympify("z", locals=namespace)
│       └─► z (SymPy Symbol object)
│
└─► sp.Matrix([x + y, 2*x, z])
    │
    OUTPUT: Matrix([
        [x + y],
        [2*x],
        [z]
    ])
```

---

### **FASE 3: ⭐⭐⭐ CEK LINEARITAS (CORE!) ⭐⭐⭐**

```python
# File: linear_checker.py
# Fungsi: check_linear_symbolic()
# INI FUNGSI PALING PENTING DI SELURUH APLIKASI!

INPUT: F_expr = Matrix([[x+y], [2*x], [z]]), var_names = ["x", "y", "z"]
```

#### **3.1. Setup Vektor Simbolik**
```python
n = 3  # Jumlah variabel

# Buat simbol generic
u_symbols = [u0, u1, u2]  # sp.Symbol('u0'), sp.Symbol('u1'), ...
v_symbols = [v0, v1, v2]
k = Symbol('k')

# Matrix column vector
u = Matrix([[u0], [u1], [u2]])
v = Matrix([[v0], [v1], [v2]])

# Original variables
original_vars = [Symbol('x'), Symbol('y'), Symbol('z')]
```

#### **3.2. TEST 1 - ADITIVITAS**
```python
# F(u): Ganti x,y,z dengan u0,u1,u2
F(u) = F_expr.subs({x: u0, y: u1, z: u2})
     = Matrix([
         [u0 + u1],
         [2*u0],
         [u2]
       ])

# F(v): Ganti x,y,z dengan v0,v1,v2
F(v) = Matrix([
         [v0 + v1],
         [2*v0],
         [v2]
       ])

# F(u+v): Ganti x,y,z dengan (u0+v0, u1+v1, u2+v2)
F(u+v) = F_expr.subs({x: u0+v0, y: u1+v1, z: u2+v2})
       = Matrix([
           [(u0+v0) + (u1+v1)],  # = u0+v0+u1+v1
           [2*(u0+v0)],           # = 2*u0 + 2*v0
           [u2+v2]
         ])

# F(u) + F(v): Tambah dua matrix
F(u) + F(v) = Matrix([
                [u0+u1+v0+v1],
                [2*u0+2*v0],
                [u2+v2]
              ])

# RESIDUAL: F(u+v) - (F(u)+F(v))
residual_add = F(u+v) - (F(u)+F(v))
             = Matrix([
                 [(u0+v0+u1+v1) - (u0+u1+v0+v1)],
                 [(2*u0+2*v0) - (2*u0+2*v0)],
                 [(u2+v2) - (u2+v2)]
               ])

# SIMPLIFY dengan expand + simplify
residual_add = residual_add.applyfunc(lambda e: sp.simplify(sp.expand(e)))
             = Matrix([
                 [0],
                 [0],
                 [0]
               ])

# CEK: Semua entry = 0?
additivity_holds = all(r == 0 for r in residual_add)
                 = True  ✅
```

#### **3.3. TEST 2 - HOMOGENITAS**
```python
# F(k·u): Ganti x,y,z dengan (k*u0, k*u1, k*u2)
F(k·u) = F_expr.subs({x: k*u0, y: k*u1, z: k*u2})
       = Matrix([
           [k*u0 + k*u1],    # = k*(u0+u1)
           [2*k*u0],
           [k*u2]
         ])

# k·F(u): Kalikan skalar k dengan F(u)
k·F(u) = k * Matrix([[u0+u1], [2*u0], [u2]])
       = Matrix([
           [k*(u0+u1)],
           [2*k*u0],
           [k*u2]
         ])

# RESIDUAL: F(k·u) - k·F(u)
residual_scalar = F(k·u) - k·F(u)
                = Matrix([
                    [k*(u0+u1) - k*(u0+u1)],
                    [2*k*u0 - 2*k*u0],
                    [k*u2 - k*u2]
                  ])

# SIMPLIFY
residual_scalar = Matrix([[0], [0], [0]])

# CEK: Semua entry = 0?
homogeneity_holds = True  ✅
```

#### **3.4. KESIMPULAN**
```python
is_linear = additivity_holds AND homogeneity_holds
          = True AND True
          = True  ✅ LINEAR!

# Generate explanation
if is_linear:
    explanation = """
    ✅ Transformasi ini adalah LINEAR.
    
    Kedua properti terpenuhi:
    1. F(u + v) = F(u) + F(v) ✓
    2. F(k·u) = k·F(u) ✓
    """

# Return result dictionary
return {
    'is_linear': True,
    'additivity_holds': True,
    'homogeneity_holds': True,
    'residual_add': Matrix([[0], [0], [0]]),
    'residual_scalar': Matrix([[0], [0], [0]]),
    'explanation': "...",
    'symbolic_data': {
        'u': Matrix([[u0], [u1], [u2]]),
        'v': Matrix([[v0], [v1], [v2]]),
        'F_u': Matrix([[u0+u1], [2*u0], [u2]]),
        'F_v': Matrix([[v0+v1], [2*v0], [v2]]),
        # ... dan lainnya
    }
}
```

---

### **FASE 4: DISPLAY HASIL**

#### **4.1. Badge**
```python
# File: app.py

if result['is_linear']:
    # Display badge HIJAU
    st.markdown('<div class="linear-badge">✅ TRANSFORMASI LINEAR</div>')
else:
    # Display badge MERAH
    st.markdown('<div class="nonlinear-badge">❌ BUKAN LINEAR</div>')
```

#### **4.2. Explanation**
```python
st.info(result['explanation'])
# Output:
# ✅ Transformasi ini adalah LINEAR.
# Kedua properti terpenuhi:
# 1. F(u + v) = F(u) + F(v) ✓
# 2. F(k·u) = k·F(u) ✓
```

#### **4.3. Detail Bukti Simbolik (Expander)**
```python
with st.expander("🔍 Detail Bukti Simbolik"):
    # Display F(u), F(v), F(u+v), etc dengan LaTeX
    st.latex(sp.latex(symbolic['F_u']))
    st.latex(sp.latex(symbolic['F_v']))
    # ... dst
    
    # Display residuals
    st.latex(sp.latex(result['residual_add']))
    st.latex(sp.latex(result['residual_scalar']))
```

#### **4.4. Langkah-demi-Langkah (Expander)**
```python
with st.expander("📚 Langkah-demi-Langkah Pembuktian"):
    # Langkah 0: F asli
    st.markdown("### Langkah 0: Transformasi Asli F")
    st.latex(sp.latex(F_expr))
    
    # Langkah 1: Vektor simbolik (2 kolom)
    st.markdown("### Langkah 1: Definisikan Vektor Simbolik")
    col1, col2 = st.columns(2)
    with col1:
        st.latex(sp.latex(u))
    with col2:
        st.latex(sp.latex(v))
    
    # Langkah 2-9: F(u), F(v), tests, residuals, kesimpulan
    # Semua dengan LaTeX rendering
    # ...
```

---

### **FASE 5: VISUALISASI**

#### **5.1. 2D Visualization (jika 2D → 2D)**
```python
# File: viz.py, Fungsi: visualize_2d()

if len(var_names) == 2 and len(F_expr) == 2:
    # Convert SymPy → NumPy function
    F_func = sp.lambdify([x, y], F_expr, 'numpy')
    
    # Sample vectors
    vectors = [[1,0], [0,1], [1,1], [-1,1], ...]
    
    # Create figure dengan 2 subplots
    fig, (ax1, ax2) = plt.subplots(1, 2)
    
    # PLOT 1: Vector Transformation
    for vec in vectors:
        # Original vector (BIRU)
        ax1.arrow(0, 0, vec[0], vec[1], color='blue')
        
        # Transform
        transformed = F_func(vec[0], vec[1])
        
        # Transformed vector (MERAH)
        ax1.arrow(0, 0, transformed[0], transformed[1], 
                 color='red', linestyle='--')
    
    # PLOT 2: Grid Transformation
    # Buat grid -2 to 2
    grid = np.linspace(-2, 2, 9)
    
    # Plot original grid (BIRU)
    for x in grid:
        ax2.plot([x]*len(grid), grid, 'b-')
    for y in grid:
        ax2.plot(grid, [y]*len(grid), 'b-')
    
    # Transform & plot grid (MERAH)
    for x in grid:
        points = [F_func(x, y) for y in grid]
        ax2.plot(points[:,0], points[:,1], 'r-')
    for y in grid:
        points = [F_func(x, y) for x in grid]
        ax2.plot(points[:,0], points[:,1], 'r-')
    
    # Display
    st.pyplot(fig)
```

#### **5.2. 3D Visualization (jika 3D → 3D)**
```python
# File: viz.py, Fungsi: visualize_3d()

if len(var_names) == 3 and len(F_expr) == 3:
    # Convert SymPy → NumPy
    F_func = sp.lambdify([x, y, z], F_expr, 'numpy')
    
    # Sample vectors (basis + random)
    vectors = [[1,0,0], [0,1,0], [0,0,1], ...]
    
    # Transform all vectors
    orig = vectors
    trans = [F_func(v[0], v[1], v[2]) for v in vectors]
    
    # Create Plotly figure
    fig = go.Figure()
    
    # Add original points (BIRU)
    fig.add_trace(go.Scatter3d(
        x=orig[:,0], y=orig[:,1], z=orig[:,2],
        mode='markers', marker=dict(color='blue')
    ))
    
    # Add lines dari origin ke original points
    for p in orig:
        fig.add_trace(go.Scatter3d(
            x=[0, p[0]], y=[0, p[1]], z=[0, p[2]],
            mode='lines', line=dict(color='blue')
        ))
    
    # Add transformed points (MERAH)
    fig.add_trace(go.Scatter3d(
        x=trans[:,0], y=trans[:,1], z=trans[:,2],
        mode='markers', marker=dict(color='red', symbol='diamond')
    ))
    
    # Add lines dari origin ke transformed points
    for p in trans:
        fig.add_trace(go.Scatter3d(
            x=[0, p[0]], y=[0, p[1]], z=[0, p[2]],
            mode='lines', line=dict(color='red', dash='dash')
        ))
    
    # Display (INTERAKTIF! User bisa rotate/zoom)
    st.plotly_chart(fig)
```

---

### **FASE 6: SAVE HISTORY**

```python
# File: app.py, Fungsi: save_to_history()

# Get timestamp
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Create entry
entry = {
    'timestamp': '2025-11-17 14:30:00',
    'variables': 'x, y, z',
    'transformation': '(x + y, 2*x, z)',
    'is_linear': True
}

# Save to CSV
# data/history.csv
df = pd.DataFrame([entry])
df.to_csv('data/history.csv', mode='append')
```

---

## 🎯 POIN-POIN PENTING

### **1. Kenapa Symbolic Computation?**
```
❌ NUMERIK (salah):
   - Test dengan angka spesifik: F(1,2), F(3,4), dll
   - Tidak bisa buktikan untuk SEMUA kemungkinan vektor
   - Bisa false positive: kebetulan linear untuk sampel yang ditest

✅ SIMBOLIK (benar):
   - Test dengan simbol GENERIC: u0, u1, v0, v1, k
   - Represent SEMUA kemungkinan vektor
   - Bukti matematis yang rigorous
```

### **2. Kenapa Perlu expand() + simplify()?**
```python
# Contoh ekspresi:
expr = (u0+v0) + (u1+v1) - u0 - v0 - u1 - v1

# Hanya simplify() → mungkin tidak jadi 0
sp.simplify(expr)  # Mungkin masih kompleks

# expand() + simplify() → pasti 0 jika memang 0
sp.simplify(sp.expand(expr))
= sp.simplify(u0 + v0 + u1 + v1 - u0 - v0 - u1 - v1)
= 0  ✅
```

### **3. Kenapa User Variables Override Constants?**
```python
# Bug case: F(a, b, c, d, e) = (a + 4*b, 2*c + 2*e - b, ...)
#           Variable 'e' di sini adalah VARIABEL, bukan Euler constant!

# SALAH:
namespace = {'E': sp.E}  # E = 2.71828...
namespace['e'] = sp.E    # e juga = 2.71828...
# → 'e' jadi constant, bukan variabel!

# BENAR:
namespace = {'E': sp.E}            # Kapital E = constant
namespace['e'] = sp.Symbol('e')    # Lower e = variabel user
# → User variable OVERRIDE constant
```

### **4. LaTeX Rendering vs ASCII Art**
```python
# ASCII Art (st.code):
st.code(sp.pretty(F_expr))
# Output:
# ⎡x + y⎤
# ⎢     ⎥
# ⎣ 2⋅x ⎦

# LaTeX Rendering (st.latex):
st.latex(sp.latex(F_expr))
# Output:
# \begin{bmatrix}x + y\\2x\end{bmatrix}
# → Rendered as proper math equation
```

---

## 📊 CONTOH EXECUTION TRACE

### **Input:**
```
Variables: x, y
Transformation: (x*y, x + y)
```

### **Trace:**
```
1. Parse: F_expr = Matrix([[x*y], [x + y]])

2. Check Linearity:
   
   TEST 1 (Aditivitas):
   F(u) = Matrix([[u0*u1], [u0 + u1]])
   F(v) = Matrix([[v0*v1], [v0 + v1]])
   F(u+v) = Matrix([[(u0+v0)*(u1+v1)], [u0+v0+u1+v1]])
          = Matrix([[u0*u1 + u0*v1 + v0*u1 + v0*v1], [u0+v0+u1+v1]])
   F(u)+F(v) = Matrix([[u0*u1 + v0*v1], [u0+u1+v0+v1]])
   
   Residual = F(u+v) - (F(u)+F(v))
            = Matrix([[u0*v1 + v0*u1], [0]])
            ≠ 0  ❌
   
   additivity_holds = False

3. Result:
   is_linear = False
   explanation = "❌ BUKAN LINEAR - Aditivitas gagal"

4. Display: Badge MERAH ❌

5. Detect issues:
   - "Komponen 1: Mengandung perkalian x*y"

6. Visualize: 2D plot (grid distorted)

7. Save history
```

---

## 🎓 KESIMPULAN

Aplikasi ini menggunakan **komputasi simbolik** dengan **SymPy** untuk:
1. **Parse** ekspresi transformasi dengan **aman** (tanpa eval)
2. **Verifikasi** linearitas secara **matematis** (bukan numerik)
3. **Visualisasi** efek transformasi dalam **2D/3D**
4. **Tracking** history transformasi yang sudah dicek

**File EXPLAINED_*.py** berisi **penjelasan lengkap baris per baris** dengan comment detail untuk setiap bagian kode!

---

**🎉 Selamat Belajar! 🎉**

