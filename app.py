"""
Streamlit UI for Linear Transformation Detector.
"""
import streamlit as st
import sympy as sp
import pandas as pd
from datetime import datetime
import os
from pathlib import Path

# Import custom modules
from linear_checker import (
    parse_transformation,
    check_linear_symbolic,
    generate_proof_steps,
    detect_nonlinearity_reasons
)
from viz import visualize_2d, visualize_3d, create_transformation_matrix_visual
from utils import parse_variables, format_matrix_pretty


# Page configuration
st.set_page_config(
    page_title="Detektor Transformasi Linear",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS dengan styling untuk matrix yang rapi
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .linear-badge {
        background-color: #28a745;
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
        margin: 1rem 0;
    }
    .nonlinear-badge {
        background-color: #dc3545;
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
        margin: 1rem 0;
    }
    /* Step-by-step styling */
    .stExpander [data-testid="stMarkdownContainer"] h4 {
        color: #1f77b4;
        font-weight: 600;
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
    }
    
    /* Code block dalam expander */
    .stExpander code {
        background-color: #ffffff;
        color: #2c3e50;
        font-family: 'Courier New', 'Consolas', 'Monaco', monospace;
        font-size: 0.9rem;
        line-height: 1.6;
    }
    
    .stExpander pre {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []

# Contoh transformasi
EXAMPLES = {
    "Pilih contoh...": ("", ""),
    "Linear: Identitas (2D)": ("x, y", "(x, y)"),
    "Linear: Rotasi (2D)": ("x, y", "(x - y, x + y)"),
    "Linear: Skala (2D)": ("x, y", "(2*x, 3*y)"),
    "Linear: Proyeksi (3D)": ("x, y, z", "(x, y, 0)"),
    "Linear: Identitas 3D": ("x, y, z", "(x, y, z)"),
    "Linear: Campuran 3D": ("x, y, z", "(x + y, y + z, x + z)"),
    "Non-linear: Kuadrat": ("x, y", "(x**2, y)"),
    "Non-linear: Perkalian": ("x, y", "(x*y, x + y)"),
    "Non-linear: Konstanta": ("x, y", "(x + 1, 2*y)"),
    "Non-linear: Campuran (3D)": ("x, y, z", "(x*y, 2*x, z)"),
    "Non-linear: Polinomial": ("x, y", "(x**2 + y, x - y**2)"),
}


def save_to_history(vars_str, trans_str, is_linear, timestamp):
    """Save transformation check to history CSV."""
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    history_file = data_dir / "history.csv"
    
    new_entry = pd.DataFrame([{
        'timestamp': timestamp,
        'variables': vars_str,
        'transformation': trans_str,
        'is_linear': is_linear
    }])
    
    if history_file.exists():
        df = pd.read_csv(history_file)
        df = pd.concat([df, new_entry], ignore_index=True)
    else:
        df = new_entry
    
    df.to_csv(history_file, index=False)


def main():
    # Header
    st.markdown('<div class="main-header">📐 Detektor Transformasi Linear</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Konfigurasi")
        
        # Example selector
        example_choice = st.selectbox(
            "📚 Muat Contoh",
            list(EXAMPLES.keys()),
            index=0
        )
        
        # Variable input
        if example_choice != "Pilih contoh...":
            default_vars, default_trans = EXAMPLES[example_choice]
        else:
            default_vars = "x, y"
            default_trans = ""
        
        var_input = st.text_input(
            "🔤 Variabel (dipisah koma)",
            value=default_vars,
            help="Masukkan nama variabel dipisahkan dengan koma, misal: 'x, y' atau 'x, y, z'"
        )
        
        # Transformation input
        trans_input = st.text_area(
            "🎯 Transformasi F",
            value=default_trans,
            height=100,
            help="Masukkan transformasi sebagai (expr1, expr2, ...), misal: '(x + y, x - y)'"
        )
        
        # Number of samples for visualization
        num_samples = st.slider(
            "📊 Sampel Visualisasi",
            min_value=3,
            max_value=15,
            value=5,
            help="Jumlah vektor sampel untuk divisualisasikan"
        )
        
        # Detect button
        detect_button = st.button("🚀 Deteksi & Visualisasi", type="primary", use_container_width=True)
        
        st.markdown("---")
        
        # Information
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
    
    # Main content
    if detect_button:
        if not var_input.strip():
            st.error("❌ Silakan masukkan variabel.")
            return
        
        if not trans_input.strip():
            st.error("❌ Silakan masukkan transformasi.")
            return
        
        try:
            # Parse variables
            with st.spinner("Memproses variabel..."):
                var_names = parse_variables(var_input)
                st.success(f"✅ Berhasil memproses {len(var_names)} variabel: {', '.join(var_names)}")
            
            # Parse transformation
            with st.spinner("Memproses transformasi..."):
                F_expr = parse_transformation(trans_input, var_names)
                st.success(f"✅ Berhasil memproses transformasi dengan {len(F_expr)} komponen")
            
            # Display transformation
            st.subheader("📝 Definisi Transformasi")
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("**Format Teks:**")
                st.code(format_matrix_pretty(F_expr), language=None)
            
            with col2:
                st.markdown("**Format LaTeX:**")
                st.latex(sp.latex(F_expr))
            
            # Check linearity
            with st.spinner("Memeriksa linearitas secara simbolik..."):
                result = check_linear_symbolic(F_expr, var_names)
            
            # Display result badge
            st.markdown("---")
            if result['is_linear']:
                st.markdown('<div class="linear-badge">✅ TRANSFORMASI LINEAR</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="nonlinear-badge">❌ BUKAN LINEAR</div>', unsafe_allow_html=True)
            
            # Explanation
            st.subheader("📋 Ringkasan")
            st.info(result['explanation'])
            
            # Detect specific issues if non-linear
            if not result['is_linear']:
                issues = detect_nonlinearity_reasons(F_expr, var_names)
                if issues:
                    st.warning("**Masalah yang Terdeteksi:**\n" + "\n".join(f"- {issue}" for issue in issues))
            
            # Symbolic proof
            with st.expander("🔍 Detail Bukti Simbolik", expanded=False):
                symbolic = result['symbolic_data']
                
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
                
                if result['additivity_holds']:
                    st.success("✅ Kondisi aditivitas terpenuhi!")
                else:
                    st.error("❌ Kondisi aditivitas tidak terpenuhi!")
                
                st.markdown("---")
                st.markdown("### Uji 2: Homogenitas")
                
                st.markdown(f"**F(k·u):**")
                st.latex(sp.latex(symbolic['F_ku']))
                
                st.markdown(f"**k·F(u):**")
                st.latex(sp.latex(symbolic['k_F_u']))
                
                st.markdown(f"**Residu (harus 0):**")
                st.latex(sp.latex(result['residual_scalar']))
                
                if result['homogeneity_holds']:
                    st.success("✅ Kondisi homogenitas terpenuhi!")
                else:
                    st.error("❌ Kondisi homogenitas tidak terpenuhi!")
            
            # Step-by-step proof dengan LaTeX rendering (seperti Detail Bukti Simbolik)
            with st.expander("📚 Langkah-demi-Langkah Pembuktian", expanded=False):
                symbolic = result['symbolic_data']
                
                # Langkah 0: Transformasi Asli F
                st.markdown("### Langkah 0: Transformasi Asli F")
                st.markdown(f"**F({', '.join(var_names)}):**")
                st.latex(sp.latex(F_expr))
                st.markdown("---")
                
                # Langkah 1: Definisikan Vektor Simbolik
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
                
                # Langkah 2-3: F(u) dan F(v)
                st.markdown("### Langkah 2: Hitung F(u)")
                st.latex(sp.latex(symbolic['F_u']))
                st.markdown("---")
                
                st.markdown("### Langkah 3: Hitung F(v)")
                st.latex(sp.latex(symbolic['F_v']))
                st.markdown("---")
                
                # Langkah 4-6: Uji Aditivitas
                st.markdown("### Langkah 4: Uji Aditivitas")
                st.markdown("**F(u + v):**")
                st.latex(sp.latex(symbolic['F_u_plus_v']))
                
                st.markdown("**F(u) + F(v):**")
                st.latex(sp.latex(symbolic['F_u_add_F_v']))
                
                st.markdown("**Residu = F(u + v) - (F(u) + F(v)):**")
                st.latex(sp.latex(result['residual_add']))
                
                if result['additivity_holds']:
                    st.success("✅ Aditivitas terpenuhi (residu = 0)")
                else:
                    st.error("❌ Aditivitas GAGAL (residu ≠ 0)")
                st.markdown("---")
                
                # Langkah 7-9: Uji Homogenitas
                st.markdown("### Langkah 7: Uji Homogenitas")
                st.markdown("**F(k·u):**")
                st.latex(sp.latex(symbolic['F_ku']))
                
                st.markdown("**k·F(u):**")
                st.latex(sp.latex(symbolic['k_F_u']))
                
                st.markdown("**Residu = F(k·u) - k·F(u):**")
                st.latex(sp.latex(result['residual_scalar']))
                
                if result['homogeneity_holds']:
                    st.success("✅ Homogenitas terpenuhi (residu = 0)")
                else:
                    st.error("❌ Homogenitas GAGAL (residu ≠ 0)")
                st.markdown("---")
                
                # Kesimpulan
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
            
            # Visualization
            st.markdown("---")
            st.subheader("📊 Visualisasi")
            
            if len(var_names) == 2 and len(F_expr) == 2:
                try:
                    with st.spinner("Membuat visualisasi 2D..."):
                        fig = visualize_2d(F_expr, var_names, num_samples)
                        st.pyplot(fig)
                except Exception as e:
                    st.error(f"Kesalahan visualisasi: {str(e)}")
            
            elif len(var_names) == 3 and len(F_expr) == 3:
                try:
                    with st.spinner("Membuat visualisasi 3D..."):
                        fig = visualize_3d(F_expr, var_names, num_samples)
                        st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Kesalahan visualisasi: {str(e)}")
            
            else:
                st.warning(f"⚠️ Visualisasi tidak tersedia untuk transformasi {len(var_names)}D → {len(F_expr)}D. "
                          f"Hanya mendukung 2D→2D dan 3D→3D.")
            
            # Save to history
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_to_history(var_input, trans_input, result['is_linear'], timestamp)
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.exception(e)
    
    else:
        # Landing page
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
        
        # Show example image placeholder
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info("**🔍 Pemeriksaan Simbolik**\n\nVerifikasi aljabar dari properti linearitas")
        
        with col2:
            st.success("**📊 Visualisasi 2D/3D**\n\nRepresentasi visual dari transformasi")
        
        with col3:
            st.warning("**📚 Langkah Pembuktian**\n\nPenjelasan detail langkah-demi-langkah")
    
    # History section
    st.markdown("---")
    with st.expander("📜 Riwayat"):
        history_file = Path("data/history.csv")
        if history_file.exists():
            df = pd.read_csv(history_file)
            if not df.empty:
                # Format the dataframe
                df['is_linear'] = df['is_linear'].map({True: '✅ Linear', False: '❌ Non-linear'})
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


if __name__ == "__main__":
    main()

