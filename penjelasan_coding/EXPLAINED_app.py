"""
=============================================================================
APP.PY - STREAMLIT UI (USER INTERFACE)
=============================================================================
File ini adalah FRONTEND aplikasi - yang user lihat dan interact

STRUKTUR:
1. Import & Page Config
2. Custom CSS Styling
3. Session State Init
4. Example Transformations
5. Helper Functions (save_to_history)
6. main() - FUNGSI UTAMA
   - Sidebar (input)
   - Main area (output, plots, results)
   - History

ALUR APLIKASI:
1. User input variabel & transformasi di sidebar
2. User klik tombol "Deteksi & Visualisasi"
3. Parse input → Check linearity → Display result → Visualize → Save history

FITUR UI:
- Badge berwarna (hijau/merah) untuk hasil
- Expanders untuk detail pembuktian
- LaTeX rendering untuk matrix
- Interactive 3D plots
- History tracking
=============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================

import streamlit as st          # Framework UI web
import sympy as sp              # Symbolic math
import pandas as pd             # Data manipulation (untuk history CSV)
from datetime import datetime   # Timestamp
import os
from pathlib import Path        # File path handling

# Import custom modules (file kita sendiri)
from linear_checker import (
    parse_transformation,          # Parse string → Matrix
    check_linear_symbolic,         # ⭐ CEK LINEARITAS
    generate_proof_steps,          # Generate langkah-langkah
    detect_nonlinearity_reasons    # Deteksi alasan non-linear
)
from viz import visualize_2d, visualize_3d, create_transformation_matrix_visual
from utils import parse_variables, format_matrix_pretty


# =============================================================================
# STREAMLIT PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Detektor Transformasi Linear",  # Tab title di browser
    page_icon="📐",                              # Icon di tab browser
    layout="wide",                               # Wide layout (gunakan full width)
    initial_sidebar_state="expanded"             # Sidebar terbuka saat load
)


# =============================================================================
# CUSTOM CSS STYLING
# =============================================================================
# Inject custom CSS ke Streamlit app

st.markdown("""
<style>
    /* Header utama aplikasi */
    .main-header {
        font-size: 3rem;          /* Ukuran font besar */
        font-weight: bold;
        text-align: center;       /* Center alignment */
        color: #1f77b4;          /* Biru */
        margin-bottom: 1rem;
    }
    
    /* Badge untuk hasil LINEAR (hijau) */
    .linear-badge {
        background-color: #28a745;  /* Hijau */
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;        /* Rounded corners */
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
        margin: 1rem 0;
    }
    
    /* Badge untuk hasil NON-LINEAR (merah) */
    .nonlinear-badge {
        background-color: #dc3545;  /* Merah */
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
        margin: 1rem 0;
    }
    
    /* Styling untuk step-by-step headers */
    .stExpander [data-testid="stMarkdownContainer"] h4 {
        color: #1f77b4;          /* Biru */
        font-weight: 600;
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
    }
    
    /* Code block di dalam expander */
    .stExpander code {
        background-color: #ffffff;
        color: #2c3e50;          /* Text color dark */
        font-family: 'Courier New', 'Consolas', 'Monaco', monospace;
        font-size: 0.9rem;
        line-height: 1.6;
    }
    
    /* Pre-formatted text (untuk matrix ASCII art) */
    .stExpander pre {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #dee2e6;  /* Light gray border */
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================
# Session state: Menyimpan data antar re-runs Streamlit
# (Streamlit re-run seluruh script setiap interaksi user)

if 'history' not in st.session_state:
    st.session_state.history = []  # List untuk simpan history transformasi


# =============================================================================
# EXAMPLE TRANSFORMATIONS
# =============================================================================
# Dictionary contoh transformasi untuk dropdown

EXAMPLES = {
    # Format: "Label": (variabel, transformasi)
    
    "Pilih contoh...": ("", ""),
    
    # Linear examples
    "Linear: Identitas (2D)": ("x, y", "(x, y)"),
    "Linear: Rotasi (2D)": ("x, y", "(x - y, x + y)"),
    "Linear: Skala (2D)": ("x, y", "(2*x, 3*y)"),
    "Linear: Proyeksi (3D)": ("x, y, z", "(x, y, 0)"),
    "Linear: Identitas 3D": ("x, y, z", "(x, y, z)"),
    "Linear: Campuran 3D": ("x, y, z", "(x + y, y + z, x + z)"),
    
    # Non-linear examples
    "Non-linear: Kuadrat": ("x, y", "(x**2, y)"),
    "Non-linear: Perkalian": ("x, y", "(x*y, x + y)"),
    "Non-linear: Konstanta": ("x, y", "(x + 1, 2*y)"),
    "Non-linear: Campuran (3D)": ("x, y, z", "(x*y, 2*x, z)"),
    "Non-linear: Polinomial": ("x, y", "(x**2 + y, x - y**2)"),
}


# =============================================================================
# HELPER FUNCTION: SAVE TO HISTORY
# =============================================================================

def save_to_history(vars_str, trans_str, is_linear, timestamp):
    """
    TUJUAN: Simpan transformation check ke CSV file
    
    ALUR:
    1. Buat folder 'data/' jika belum ada
    2. Buat entry baru (row) dengan timestamp, vars, transformation, result
    3. Append ke CSV (atau create baru jika belum ada)
    
    FILE: data/history.csv
    FORMAT: timestamp, variables, transformation, is_linear
    """
    
    # Buat Path object untuk folder data/
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)  # Create folder jika belum ada
    
    # Path ke file history.csv
    history_file = data_dir / "history.csv"
    
    # Buat DataFrame dengan 1 row (entry baru)
    new_entry = pd.DataFrame([{
        'timestamp': timestamp,
        'variables': vars_str,
        'transformation': trans_str,
        'is_linear': is_linear
    }])
    
    # Cek apakah file sudah ada
    if history_file.exists():
        # Jika ada: Baca file, append entry baru
        df = pd.read_csv(history_file)
        df = pd.concat([df, new_entry], ignore_index=True)
    else:
        # Jika belum ada: Pakai entry baru sebagai DataFrame
        df = new_entry
    
    # Save ke CSV
    df.to_csv(history_file, index=False)


# =============================================================================
# ⭐⭐⭐ MAIN FUNCTION - FUNGSI UTAMA APLIKASI ⭐⭐⭐
# =============================================================================

def main():
    """
    FUNGSI UTAMA aplikasi Streamlit
    
    STRUKTUR:
    1. Header
    2. Sidebar (input area)
    3. Main content (hasil & visualisasi)
    4. History section
    
    ALUR LOGIC:
    - Jika user klik "Deteksi & Visualisasi":
      1. Validasi input
      2. Parse variabel & transformasi
      3. Check linearity (CORE LOGIC!)
      4. Display results
      5. Visualize transformation
      6. Save to history
    - Jika belum klik:
      1. Show landing page dengan instruksi
    """
    
    # =========================================================================
    # HEADER
    # =========================================================================
    st.markdown('<div class="main-header">📐 Detektor Transformasi Linear</div>', 
                unsafe_allow_html=True)
    st.markdown("---")  # Horizontal line
    
    
    # =========================================================================
    # SIDEBAR - INPUT AREA
    # =========================================================================
    with st.sidebar:
        st.header("⚙️ Konfigurasi")
        
        # ---------------------------------------------------------------------
        # Example selector (dropdown)
        # ---------------------------------------------------------------------
        example_choice = st.selectbox(
            "📚 Muat Contoh",
            list(EXAMPLES.keys()),  # List dari semua keys di EXAMPLES dict
            index=0                  # Default: index 0 ("Pilih contoh...")
        )
        
        # Get default values from selected example
        if example_choice != "Pilih contoh...":
            default_vars, default_trans = EXAMPLES[example_choice]
        else:
            default_vars = "x, y"
            default_trans = ""
        
        # ---------------------------------------------------------------------
        # Variable input (text input)
        # ---------------------------------------------------------------------
        var_input = st.text_input(
            "🔤 Variabel (dipisah koma)",
            value=default_vars,
            help="Masukkan nama variabel dipisahkan dengan koma, misal: 'x, y' atau 'x, y, z'"
        )
        
        # ---------------------------------------------------------------------
        # Transformation input (text area - multi-line)
        # ---------------------------------------------------------------------
        trans_input = st.text_area(
            "🎯 Transformasi F",
            value=default_trans,
            height=100,
            help="Masukkan transformasi sebagai (expr1, expr2, ...), misal: '(x + y, x - y)'"
        )
        
        # ---------------------------------------------------------------------
        # Number of samples slider
        # ---------------------------------------------------------------------
        num_samples = st.slider(
            "📊 Sampel Visualisasi",
            min_value=3,    # Minimum 3 samples
            max_value=15,   # Maximum 15 samples
            value=5,        # Default 5 samples
            help="Jumlah vektor sampel untuk divisualisasikan"
        )
        
        # ---------------------------------------------------------------------
        # Detect button (PRIMARY ACTION)
        # ---------------------------------------------------------------------
        detect_button = st.button(
            "🚀 Deteksi & Visualisasi", 
            type="primary",              # Primary styling (biru)
            use_container_width=True     # Full width button
        )
        
        st.markdown("---")
        
        # ---------------------------------------------------------------------
        # Information expanders
        # ---------------------------------------------------------------------
        with st.expander("ℹ️ Tentang Transformasi Linear"):
            st.markdown("""
            Suatu transformasi **F: V → W** adalah **linear** jika dan hanya jika:
            
            1. **Aditivitas**: F(u + v) = F(u) + F(v)
            2. **Homogenitas**: F(k·u) = k·F(u)
            
            **Contoh Transformasi Linear:**
            - Skala: F(x, y) = (2x, 3y)
            - Rotasi: F(x, y) = (cos(θ)x - sin(θ)y, sin(θ)x + cos(θ)y)
            - Proyeksi: F(x, y, z) = (x, y, 0)
            
            **Contoh Transformasi Non-Linear:**
            - Translasi: F(x, y) = (x + 1, y)
            - Kuadrat: F(x, y) = (x², y)
            - Perkalian: F(x, y) = (xy, x)
            """)
        
        with st.expander("🔒 Fitur Keamanan"):
            st.markdown("""
            Aplikasi ini menggunakan **parsing aman** dengan SymPy:
            - ✅ Tidak ada `eval()` atau `exec()`
            - ✅ Namespace terbatas
            - ✅ Sanitasi input
            - ✅ Validasi ekspresi
            """)
    
    
    # =========================================================================
    # MAIN CONTENT - CEK APAKAH TOMBOL DIKLIK
    # =========================================================================
    if detect_button:
        # =====================================================================
        # BUTTON CLICKED! - PROSES INPUT
        # =====================================================================
        
        # -----------------------------------------------------------------
        # VALIDASI INPUT
        # -----------------------------------------------------------------
        if not var_input.strip():
            st.error("❌ Silakan masukkan variabel.")
            return  # Stop execution
        
        if not trans_input.strip():
            st.error("❌ Silakan masukkan transformasi.")
            return  # Stop execution
        
        # -----------------------------------------------------------------
        # PROSES DENGAN TRY-EXCEPT (handle errors)
        # -----------------------------------------------------------------
        try:
            # =============================================================
            # STEP 1: PARSE VARIABLES
            # =============================================================
            with st.spinner("Memproses variabel..."):  # Show spinner animation
                var_names = parse_variables(var_input)
                # var_names = ["x", "y", "z"]
                
                st.success(f"✅ Berhasil memproses {len(var_names)} variabel: {', '.join(var_names)}")
            
            # =============================================================
            # STEP 2: PARSE TRANSFORMATION
            # =============================================================
            with st.spinner("Memproses transformasi..."):
                F_expr = parse_transformation(trans_input, var_names)
                # F_expr = Matrix([[x + y], [2*x]])
                
                st.success(f"✅ Berhasil memproses transformasi dengan {len(F_expr)} komponen")
            
            # =============================================================
            # DISPLAY TRANSFORMATION
            # =============================================================
            st.subheader("📝 Definisi Transformasi")
            
            # 2 kolom: Text format & LaTeX format
            col1, col2 = st.columns([1, 1])  # Equal width columns
            
            with col1:
                st.markdown("**Format Teks:**")
                # Display sebagai ASCII art dalam code block
                st.code(format_matrix_pretty(F_expr), language=None)
            
            with col2:
                st.markdown("**Format LaTeX:**")
                # Display sebagai LaTeX (rendered math)
                st.latex(sp.latex(F_expr))
            
            # =============================================================
            # ⭐⭐⭐ STEP 3: CHECK LINEARITY - CORE COMPUTATION! ⭐⭐⭐
            # =============================================================
            with st.spinner("Memeriksa linearitas secara simbolik..."):
                # INI FUNGSI PALING PENTING!
                # Melakukan perhitungan simbolik untuk cek linearitas
                result = check_linear_symbolic(F_expr, var_names)
                # result = {
                #     'is_linear': True/False,
                #     'additivity_holds': True/False,
                #     'homogeneity_holds': True/False,
                #     'residual_add': Matrix(...),
                #     'residual_scalar': Matrix(...),
                #     'explanation': "...",
                #     'symbolic_data': {...}
                # }
            
            # =============================================================
            # DISPLAY RESULT BADGE (Hijau/Merah)
            # =============================================================
            st.markdown("---")
            if result['is_linear']:
                # LINEAR → Badge hijau
                st.markdown(
                    '<div class="linear-badge">✅ TRANSFORMASI LINEAR</div>', 
                    unsafe_allow_html=True
                )
            else:
                # NON-LINEAR → Badge merah
                st.markdown(
                    '<div class="nonlinear-badge">❌ BUKAN LINEAR</div>', 
                    unsafe_allow_html=True
                )
            
            # =============================================================
            # EXPLANATION SUMMARY
            # =============================================================
            st.subheader("📋 Ringkasan")
            st.info(result['explanation'])  # Info box dengan penjelasan
            
            # =============================================================
            # DETECT SPECIFIC ISSUES (jika non-linear)
            # =============================================================
            if not result['is_linear']:
                issues = detect_nonlinearity_reasons(F_expr, var_names)
                if issues:
                    # Display warning box dengan list issues
                    st.warning("**Masalah yang Terdeteksi:**\n" + 
                              "\n".join(f"- {issue}" for issue in issues))
            
            # =============================================================
            # SYMBOLIC PROOF DETAILS (Expander)
            # =============================================================
            with st.expander("🔍 Detail Bukti Simbolik", expanded=False):
                symbolic = result['symbolic_data']
                
                # --- Uji 1: Aditivitas ---
                st.markdown("### Uji 1: Aditivitas")
                
                st.markdown(f"**F(u):**")
                st.latex(sp.latex(symbolic['F_u']))
                
                st.markdown(f"**F(v):**")
                st.latex(sp.latex(symbolic['F_v']))
                
                st.markdown(f"**F(u + v):**")
                st.latex(sp.latex(symbolic['F_u_plus_v']))
                
                st.markdown(f"**F(u) + F(v):**")
                st.latex(sp.latex(symbolic['F_u_add_F_v']))
                
                st.markdown(f"**Residu (harus 0):**")
                st.latex(sp.latex(result['residual_add']))
                
                # Status aditivitas
                if result['additivity_holds']:
                    st.success("✅ Kondisi aditivitas terpenuhi!")
                else:
                    st.error("❌ Kondisi aditivitas tidak terpenuhi!")
                
                st.markdown("---")
                
                # --- Uji 2: Homogenitas ---
                st.markdown("### Uji 2: Homogenitas")
                
                st.markdown(f"**F(k·u):**")
                st.latex(sp.latex(symbolic['F_ku']))
                
                st.markdown(f"**k·F(u):**")
                st.latex(sp.latex(symbolic['k_F_u']))
                
                st.markdown(f"**Residu (harus 0):**")
                st.latex(sp.latex(result['residual_scalar']))
                
                # Status homogenitas
                if result['homogeneity_holds']:
                    st.success("✅ Kondisi homogenitas terpenuhi!")
                else:
                    st.error("❌ Kondisi homogenitas tidak terpenuhi!")
            
            # =============================================================
            # STEP-BY-STEP PROOF (Expander dengan LaTeX rendering)
            # =============================================================
            with st.expander("📚 Langkah-demi-Langkah Pembuktian", expanded=False):
                symbolic = result['symbolic_data']
                
                # --- Langkah 0: Transformasi Asli ---
                st.markdown("### Langkah 0: Transformasi Asli F")
                st.markdown(f"**F({', '.join(var_names)}):**")
                st.latex(sp.latex(F_expr))
                st.markdown("---")
                
                # --- Langkah 1: Vektor Simbolik (2 kolom) ---
                st.markdown("### Langkah 1: Definisikan Vektor Simbolik")
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Vektor u:**")
                    st.latex(sp.latex(symbolic['u']))
                with col2:
                    st.markdown("**Vektor v:**")
                    st.latex(sp.latex(symbolic['v']))
                st.markdown("**k** = konstanta skalar")
                st.markdown("---")
                
                # --- Langkah 2: F(u) ---
                st.markdown("### Langkah 2: Hitung F(u)")
                st.latex(sp.latex(symbolic['F_u']))
                st.markdown("---")
                
                # --- Langkah 3: F(v) ---
                st.markdown("### Langkah 3: Hitung F(v)")
                st.latex(sp.latex(symbolic['F_v']))
                st.markdown("---")
                
                # --- Langkah 4: Uji Aditivitas ---
                st.markdown("### Langkah 4: Uji Aditivitas")
                
                st.markdown("**F(u + v):**")
                st.latex(sp.latex(symbolic['F_u_plus_v']))
                
                st.markdown("**F(u) + F(v):**")
                st.latex(sp.latex(symbolic['F_u_add_F_v']))
                
                st.markdown("**Residu = F(u + v) - (F(u) + F(v)):**")
                st.latex(sp.latex(result['residual_add']))
                
                # Status box
                if result['additivity_holds']:
                    st.success("✅ Aditivitas terpenuhi (residu = 0)")
                else:
                    st.error("❌ Aditivitas GAGAL (residu ≠ 0)")
                st.markdown("---")
                
                # --- Langkah 7: Uji Homogenitas ---
                st.markdown("### Langkah 7: Uji Homogenitas")
                
                st.markdown("**F(k·u):**")
                st.latex(sp.latex(symbolic['F_ku']))
                
                st.markdown("**k·F(u):**")
                st.latex(sp.latex(symbolic['k_F_u']))
                
                st.markdown("**Residu = F(k·u) - k·F(u):**")
                st.latex(sp.latex(result['residual_scalar']))
                
                # Status box
                if result['homogeneity_holds']:
                    st.success("✅ Homogenitas terpenuhi (residu = 0)")
                else:
                    st.error("❌ Homogenitas GAGAL (residu ≠ 0)")
                st.markdown("---")
                
                # --- Kesimpulan ---
                st.markdown("### Kesimpulan")
                if result['is_linear']:
                    st.success("""
                    ✅ **Transformasi ini adalah LINEAR**
                    
                    Kedua properti terpenuhi:
                    1. F(u + v) = F(u) + F(v) ✓
                    2. F(k·u) = k·F(u) ✓
                    """)
                else:
                    st.error("""
                    ❌ **Transformasi ini BUKAN LINEAR**
                    
                    Setidaknya satu properti tidak terpenuhi.
                    """)
            
            # =============================================================
            # VISUALIZATION
            # =============================================================
            st.markdown("---")
            st.subheader("📊 Visualisasi")
            
            # --- 2D Visualization ---
            if len(var_names) == 2 and len(F_expr) == 2:
                try:
                    with st.spinner("Membuat visualisasi 2D..."):
                        # Call visualize_2d dari viz.py
                        fig = visualize_2d(F_expr, var_names, num_samples)
                        # Display matplotlib figure
                        st.pyplot(fig)
                except Exception as e:
                    st.error(f"Kesalahan visualisasi: {str(e)}")
            
            # --- 3D Visualization ---
            elif len(var_names) == 3 and len(F_expr) == 3:
                try:
                    with st.spinner("Membuat visualisasi 3D..."):
                        # Call visualize_3d dari viz.py
                        fig = visualize_3d(F_expr, var_names, num_samples)
                        # Display plotly figure (interactive!)
                        st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Kesalahan visualisasi: {str(e)}")
            
            # --- Unsupported dimensions ---
            else:
                st.warning(
                    f"⚠️ Visualisasi tidak tersedia untuk transformasi "
                    f"{len(var_names)}D → {len(F_expr)}D. "
                    f"Hanya mendukung 2D→2D dan 3D→3D."
                )
            
            # =============================================================
            # SAVE TO HISTORY
            # =============================================================
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_to_history(var_input, trans_input, result['is_linear'], timestamp)
            
        except Exception as e:
            # =================================================================
            # ERROR HANDLING
            # =================================================================
            st.error(f"❌ Error: {str(e)}")
            st.exception(e)  # Show full traceback (untuk debugging)
    
    else:
        # =====================================================================
        # BUTTON NOT CLICKED - LANDING PAGE
        # =====================================================================
        st.markdown("""
        ## 👋 Selamat Datang di Detektor Transformasi Linear!
        
        Alat ini membantu Anda:
        - ✅ Memeriksa apakah transformasi linear menggunakan **komputasi simbolik**
        - 📊 Memvisualisasikan transformasi dalam **2D** dan **3D**
        - 📚 Mendapatkan **bukti langkah-demi-langkah** linearitas
        - 🔒 Mem-parsing transformasi dengan **aman** tanpa `eval()`
        
        ### 🚀 Cara Memulai:
        1. Pilih contoh dari sidebar atau masukkan sendiri
        2. Tentukan variabel (misal: `x, y` atau `x, y, z`)
        3. Masukkan transformasi (misal: `(x + y, x - y)`)
        4. Klik **"Deteksi & Visualisasi"**
        
        ### 📖 Teori:
        Suatu transformasi **F: V → W** adalah linear jika:
        - **F(u + v) = F(u) + F(v)** (Aditivitas)
        - **F(k·u) = k·F(u)** (Homogenitas)
        
        Aplikasi ini melakukan **verifikasi simbolik** menggunakan SymPy untuk membuktikan properti-properti ini secara aljabar.
        """)
        
        # 3 kolom untuk fitur highlights
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info("**🔍 Pemeriksaan Simbolik**\n\nVerifikasi aljabar dari properti linearitas")
        
        with col2:
            st.success("**📊 Visualisasi 2D/3D**\n\nRepresentasi visual dari transformasi")
        
        with col3:
            st.warning("**📚 Langkah Pembuktian**\n\nPenjelasan detail langkah-demi-langkah")
    
    
    # =========================================================================
    # HISTORY SECTION (always shown at bottom)
    # =========================================================================
    st.markdown("---")
    with st.expander("📜 Riwayat"):
        history_file = Path("data/history.csv")
        
        if history_file.exists():
            # Read CSV file
            df = pd.read_csv(history_file)
            
            if not df.empty:
                # Format is_linear column untuk display
                df['is_linear'] = df['is_linear'].map({
                    True: '✅ Linear', 
                    False: '❌ Non-linear'
                })
                
                # Display as interactive table
                st.dataframe(df, use_container_width=True)
                
                # Download button
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Unduh Riwayat",
                    data=csv,
                    file_name="riwayat_transformasi_linear.csv",
                    mime="text/csv"
                )
            else:
                st.info("Belum ada riwayat. Mulai deteksi transformasi!")
        else:
            st.info("Belum ada riwayat. Mulai deteksi transformasi!")


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    # Ketika file di-run langsung (bukan di-import)
    # Jalankan fungsi main()
    main()


# =============================================================================
# END OF APP.PY
# =============================================================================

# ALUR LENGKAP APLIKASI:
# 
# 1. User buka app → Landing page ditampilkan
# 2. User pilih example atau input sendiri di sidebar
# 3. User klik "Deteksi & Visualisasi"
# 4. App parse variabel (utils.py::parse_variables)
# 5. App parse transformasi (linear_checker.py::parse_transformation)
#    → Gunakan safe namespace (utils.py::create_safe_namespace)
# 6. ⭐ App cek linearitas (linear_checker.py::check_linear_symbolic)
#    → Buat vektor simbolik u, v, k
#    → Test 1: F(u+v) = F(u) + F(v)?
#    → Test 2: F(k·u) = k·F(u)?
#    → Hitung residual
#    → Simplify dengan expand + simplify
#    → Return result dict
# 7. App display result (badge hijau/merah)
# 8. App display detail pembuktian (expanders)
# 9. App visualisasi:
#    → 2D: viz.py::visualize_2d (matplotlib)
#    → 3D: viz.py::visualize_3d (plotly)
# 10. App save ke history CSV
# 11. DONE! User bisa coba lagi dengan input berbeda

