# 📖 DOKUMENTASI LENGKAP - DETEKTOR TRANSFORMASI LINEAR

## 📚 File Penjelasan yang Tersedia

Saya telah membuat **5 file penjelasan lengkap** dengan comment baris per baris:

### 1️⃣ **EXPLAINED_utils.py**
   - ✅ Penjelasan fungsi sanitasi input (keamanan)
   - ✅ Parsing variabel dan transformasi
   - ✅ Membuat safe namespace untuk SymPy
   - ✅ Setiap baris diberi comment lengkap

### 2️⃣ **EXPLAINED_linear_checker.py** ⭐⭐⭐ PALING PENTING!
   - ✅ Parse string → SymPy Matrix
   - ✅ **check_linear_symbolic()** - OTAK APLIKASI
     - Detail perhitungan vektor simbolik
     - Test aditivitas: F(u+v) = F(u) + F(v)
     - Test homogenitas: F(k·u) = k·F(u)
     - Perhitungan residual
     - Logika simplification
   - ✅ Generate proof steps
   - ✅ Deteksi alasan non-linear
   - ✅ **Comment SANGAT DETAIL** baris per baris!

### 3️⃣ **EXPLAINED_viz.py**
   - ✅ Visualisasi 2D (Matplotlib)
     - Vector transformation
     - Grid transformation
   - ✅ Visualisasi 3D (Plotly - interaktif)
     - Scatter points
     - Lines dari origin
   - ✅ Penjelasan lambdify (SymPy → NumPy)

### 4️⃣ **EXPLAINED_app.py**
   - ✅ Streamlit UI setup
   - ✅ Custom CSS styling
   - ✅ Sidebar input handling
   - ✅ Main logic flow
   - ✅ Display results (badges, expanders, LaTeX)
   - ✅ History tracking
   - ✅ Error handling

### 5️⃣ **PENJELASAN_LENGKAP_ALUR.md**
   - ✅ Alur lengkap dari startup sampai selesai
   - ✅ Diagram execution trace
   - ✅ Contoh step-by-step
   - ✅ Poin-poin penting (kenapa symbolic, dll)

---

## 🎯 CARA MEMBACA FILE PENJELASAN

### **Untuk Pemula:**
1. Mulai dari **PENJELASAN_LENGKAP_ALUR.md**
   - Baca overview aplikasi
   - Pahami alur besar (startup → input → parsing → check → display)
   
2. Lalu baca **EXPLAINED_utils.py**
   - Paling sederhana
   - Fungsi-fungsi bantuan

3. Lanjut **EXPLAINED_linear_checker.py**
   - **BACA PELAN-PELAN!**
   - Ini bagian paling kompleks tapi paling penting
   - Pahami TEST 1 (aditivitas) dan TEST 2 (homogenitas)

4. Baca **EXPLAINED_viz.py**
   - Visualisasi (optional, tidak affect logic)

5. Terakhir **EXPLAINED_app.py**
   - UI/UX (frontend)

### **Untuk yang Sudah Paham Linear Algebra:**
1. **EXPLAINED_linear_checker.py** → Langsung ke sini!
   - Fokus pada fungsi `check_linear_symbolic()`
   - Pahami bagian:
     - Setup vektor simbolik (line 62-73)
     - Test aditivitas (line 75-95)
     - Test homogenitas (line 97-111)
     - Simplification logic (line 95, 111)

2. **PENJELASAN_LENGKAP_ALUR.md** → Lihat execution trace

3. File lain → Skim saja untuk context

---

## 🔑 KONSEP KUNCI

### **1. Symbolic Computation vs Numeric**

#### ❌ **Numeric (SALAH untuk proof):**
```python
# Test dengan nilai spesifik
F = lambda x, y: (x + y, 2*x)

# Test beberapa kasus
F(1, 2) = (3, 2)
F(3, 4) = (7, 6)
F(5, 6) = (11, 10)

# Kesimpulan: "Sepertinya linear" ← TIDAK RIGOROUS!
# Tidak bisa buktikan untuk SEMUA kemungkinan input!
```

#### ✅ **Symbolic (BENAR untuk proof):**
```python
# Test dengan simbol GENERIC
u = Matrix([u0, u1])  # Represents ANY vector
v = Matrix([v0, v1])  # Represents ANY vector

F(u) = Matrix([u0 + u1, 2*u0])
F(v) = Matrix([v0 + v1, 2*v0])
F(u+v) = Matrix([u0+v0+u1+v1, 2*(u0+v0)])

# Check: F(u+v) == F(u) + F(v)?
residual = F(u+v) - (F(u) + F(v))
         = Matrix([0, 0])  ← Exactly zero!

# Kesimpulan: "Terbukti linear untuk SEMUA vektor u, v"
```

---

### **2. Kenapa Perlu expand() + simplify()?**

```python
# Ekspresi kompleks
expr = (a+b)*(c+d) - (a*c + a*d + b*c + b*d)

# Hanya simplify() → Mungkin tidak recognize sebagai 0
sp.simplify(expr)  # Bisa return ekspresi yang masih panjang

# expand() dulu → buka kurung
sp.expand(expr) 
# = a*c + a*d + b*c + b*d - a*c - a*d - b*c - b*d

# Lalu simplify()
sp.simplify(sp.expand(expr))
# = 0  ✅

# JADI: expand() + simplify() lebih robust!
```

---

### **3. Substitusi Simbolik**

```python
# F(x, y) = (x + y, 2*x)
F_expr = Matrix([x + y, 2*x])

# Substitusi x → u0, y → u1
F_u = F_expr.subs({x: u0, y: u1})
# = Matrix([u0 + u1, 2*u0])

# Substitusi x → (u0+v0), y → (u1+v1)
F_u_plus_v = F_expr.subs({x: u0+v0, y: u1+v1})
# = Matrix([(u0+v0) + (u1+v1), 2*(u0+v0)])
# = Matrix([u0+v0+u1+v1, 2*u0+2*v0])

# Ini adalah TRIK KUNCI untuk test linearitas!
```

---

## 📊 DIAGRAM ALUR SINGKAT

```
USER INPUT
    │
    ├─► "x, y"                 (variabel)
    └─► "(x + y, 2*x)"         (transformasi)
    
    │
    ▼
    
PARSING (utils.py)
    │
    ├─► parse_variables("x, y")
    │   └─► ["x", "y"]
    │
    ├─► parse_transformation("(x + y, 2*x)", ["x", "y"])
    │   └─► Matrix([[x + y], [2*x]])
    
    │
    ▼
    
CHECK LINEARITY (linear_checker.py) ⭐⭐⭐
    │
    ├─► Buat vektor simbolik: u=[u0,u1], v=[v0,v1], k
    │
    ├─► TEST 1: F(u+v) = F(u) + F(v)?
    │   ├─► F(u) = [u0+u1, 2*u0]
    │   ├─► F(v) = [v0+v1, 2*v0]
    │   ├─► F(u+v) = [u0+v0+u1+v1, 2*u0+2*v0]
    │   ├─► F(u)+F(v) = [u0+u1+v0+v1, 2*u0+2*v0]
    │   ├─► Residual = [0, 0]
    │   └─► ✅ PASS!
    │
    ├─► TEST 2: F(k·u) = k·F(u)?
    │   ├─► F(k·u) = [k*(u0+u1), 2*k*u0]
    │   ├─► k·F(u) = [k*(u0+u1), 2*k*u0]
    │   ├─► Residual = [0, 0]
    │   └─► ✅ PASS!
    │
    └─► RESULT: is_linear = True
    
    │
    ▼
    
DISPLAY (app.py)
    │
    ├─► Badge: ✅ TRANSFORMASI LINEAR
    ├─► Explanation: "Kedua properti terpenuhi..."
    ├─► Detail Bukti (expander with LaTeX)
    ├─► Langkah-demi-Langkah (expander)
    └─► Visualisasi 2D/3D
    
    │
    ▼
    
SAVE HISTORY
    │
    └─► data/history.csv
```

---

## 🧪 CONTOH KASUS

### **Case 1: LINEAR**
```
Input: F(x, y) = (x + y, 2*x)

Proses:
1. F(u) = (u0+u1, 2*u0)
2. F(v) = (v0+v1, 2*v0)
3. F(u+v) = (u0+v0+u1+v1, 2*u0+2*v0)
4. F(u)+F(v) = (u0+u1+v0+v1, 2*u0+2*v0)
5. Residual = (0, 0) ✅

Result: ✅ LINEAR
```

### **Case 2: NON-LINEAR (konstanta)**
```
Input: F(x, y) = (x + 1, 2*y)

Proses:
1. F(u) = (u0+1, 2*u1)
2. F(v) = (v0+1, 2*v1)
3. F(u+v) = (u0+v0+1, 2*(u1+v1))
4. F(u)+F(v) = (u0+1+v0+1, 2*u1+2*v1) = (u0+v0+2, 2*u1+2*v1)
5. Residual = (1-2, 0) = (-1, 0) ≠ 0 ❌

Result: ❌ NON-LINEAR
Alasan: "Mengandung suku konstanta 1"
```

### **Case 3: NON-LINEAR (kuadrat)**
```
Input: F(x, y) = (x², y)

Proses:
1. F(k·u) = ((k*u0)², k*u1) = (k²*u0², k*u1)
2. k·F(u) = k*(u0², u1) = (k*u0², k*u1)
3. Residual = (k²*u0² - k*u0², 0) = (k*(k-1)*u0², 0) ≠ 0 ❌

Result: ❌ NON-LINEAR
Alasan: "Non-linear (derajat 2)"
```

---

## 💡 TIPS MEMBACA CODE

### **1. Mulai dari Tipe Data**
```python
# Pahami struktur data:
F_expr: sp.Matrix           # Matrix simbolik SymPy
var_names: List[str]        # ["x", "y", "z"]
result: Dict                # {'is_linear': bool, ...}
```

### **2. Ikuti Substitusi**
```python
# Tracking substitusi adalah KUNCI!
# Original: F(x, y) = x + y
# Substitusi: x → u0, y → u1
# Result: F(u) = u0 + u1

# Ini terjadi di line:
F_u = F_expr.subs(list(zip(original_vars, u_symbols)))
```

### **3. Perhatikan .applyfunc()**
```python
# .applyfunc() = apply function ke setiap entry matrix
residual.applyfunc(lambda e: sp.simplify(sp.expand(e)))

# Equivalent:
for i in range(len(residual)):
    residual[i] = sp.simplify(sp.expand(residual[i]))
```

### **4. Cek all() Logic**
```python
# all() return True jika SEMUA True
all([True, True, True])   # → True
all([True, False, True])  # → False

# Digunakan untuk:
additivity_holds = all(r == 0 for r in residual_add)
# Jika ADA SATU r ≠ 0 → False
```

---

## 🎓 LEARNING PATH

### **Level 1: Pemula Python**
1. Pahami basic Python (list, dict, loop, function)
2. Baca **EXPLAINED_utils.py** (paling simple)
3. Pahami regex basics untuk sanitize_input()

### **Level 2: Intermediate Python + Math**
1. Pahami Linear Algebra (vector, matrix, linear transformation)
2. Baca **EXPLAINED_linear_checker.py** bagian demi bagian
3. Fokus: substitusi simbolik, residual calculation

### **Level 3: Advanced (Full Understanding)**
1. Pahami SymPy API (Matrix, Symbol, subs, simplify)
2. Trace execution dengan debugger
3. Experiment: modifikasi test cases
4. Baca **EXPLAINED_app.py** dan **EXPLAINED_viz.py**

---

## ✅ CHECKLIST PEMAHAMAN

Centang jika sudah paham:

### **Konsep Dasar:**
- [ ] Apa itu transformasi linear?
- [ ] Kenapa perlu 2 syarat (aditivitas + homogenitas)?
- [ ] Bedanya symbolic vs numeric computation

### **Utils.py:**
- [ ] Sanitasi input (kenapa penting?)
- [ ] Parse variabel dengan regex
- [ ] Parse transformasi dengan tracking kurung nested
- [ ] Safe namespace (user variables override constants)

### **Linear_checker.py:**
- [ ] Parse string → SymPy Matrix
- [ ] Setup vektor simbolik u, v, k
- [ ] Substitusi: F_expr.subs({x: u0, y: u1})
- [ ] Test aditivitas: F(u+v) vs F(u)+F(v)
- [ ] Test homogenitas: F(k·u) vs k·F(u)
- [ ] Residual calculation
- [ ] Simplification logic (expand + simplify)
- [ ] Result dictionary structure

### **Viz.py:**
- [ ] Lambdify (SymPy → NumPy function)
- [ ] Matplotlib subplots (2D)
- [ ] Arrow plotting untuk vektor
- [ ] Grid transformation visualization
- [ ] Plotly 3D interaktif

### **App.py:**
- [ ] Streamlit basics (sidebar, columns, expander)
- [ ] Custom CSS injection
- [ ] Session state untuk history
- [ ] Error handling (try-except)
- [ ] LaTeX rendering (st.latex)
- [ ] History CSV save/load

---

## 🚀 NEXT STEPS

Setelah membaca semua file penjelasan:

1. **Run aplikasi:**
   ```bash
   streamlit run app.py
   ```

2. **Test dengan contoh:**
   - Linear: `(x + y, 2*x)`
   - Non-linear: `(x*y, x + y)`
   - Non-linear: `(x**2, y)`

3. **Debugging:**
   - Tambah `print()` statement di `check_linear_symbolic()`
   - Print F_u, F_v, residuals
   - Trace execution step by step

4. **Modifikasi:**
   - Tambah test case sendiri
   - Modifikasi visualisasi (warna, style)
   - Tambah fitur (export PDF, dll)

---

## 📞 RINGKASAN FILE

| File | Fungsi Utama | Kompleksitas |
|------|-------------|--------------|
| `utils.py` | Parsing & keamanan | ⭐ Simple |
| `linear_checker.py` | **CORE LOGIC** | ⭐⭐⭐ Complex |
| `viz.py` | Visualisasi | ⭐⭐ Medium |
| `app.py` | UI Frontend | ⭐⭐ Medium |

**Focus pada `linear_checker.py` → Ini otak aplikasi!**

---

**Selamat belajar! 📚✨**

Jika ada yang tidak jelas, baca ulang file **EXPLAINED_linear_checker.py** pada bagian `check_linear_symbolic()` - ini adalah fungsi paling penting!

