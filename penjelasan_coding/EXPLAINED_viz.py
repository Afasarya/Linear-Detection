"""
=============================================================================
VIZ.PY - VISUALIZATION FUNCTIONS (2D & 3D)
=============================================================================
File ini berisi fungsi-fungsi untuk visualisasi transformasi:

1. visualize_2d() - Visualisasi 2D dengan Matplotlib
   - Plot vektor asli vs transformed
   - Plot grid transformation
   
2. visualize_3d() - Visualisasi 3D dengan Plotly (interaktif)
   - Scatter points asli vs transformed
   - Lines dari origin ke setiap vektor
   
3. create_transformation_matrix_visual() - Visual representasi matrix

TUJUAN:
Membantu user MELIHAT efek transformasi secara visual
=============================================================================
"""

import numpy as np                      # Numerical computation
import matplotlib.pyplot as plt         # 2D plotting
import matplotlib.patches as mpatches   # Untuk legend patches
from matplotlib.figure import Figure    # Type hint
import plotly.graph_objects as go       # 3D interactive plotting
import sympy as sp                      # Symbolic math
from typing import List                 # Type hints


# =============================================================================
# FUNGSI 1: VISUALIZE 2D - Plot transformasi dalam 2D
# =============================================================================

def visualize_2d(F_expr: sp.Matrix, var_names: List[str], num_samples: int = 5) -> Figure:
    """
    TUJUAN: Visualisasi transformasi 2D → 2D
    
    MEMBUAT 2 PLOT:
    1. Vector Transformation: Panah vektor asli (biru) vs transformed (merah)
    2. Grid Transformation: Grid asli (biru) vs grid transformed (merah)
    
    INPUT:
        F_expr: Matrix transformasi, contoh Matrix([[x + y], [2*x]])
        var_names: ["x", "y"]
        num_samples: Jumlah vektor sampel (default 5)
    
    OUTPUT:
        Matplotlib Figure dengan 2 subplots
    
    CARA KERJA:
    1. Convert SymPy expression → NumPy function (untuk evaluasi numerik)
    2. Buat sample vectors
    3. Plot 1: Vektor asli & transformed
    4. Plot 2: Grid asli & transformed
    """
    
    # =========================================================================
    # VALIDASI INPUT
    # =========================================================================
    if len(var_names) != 2:
        raise ValueError("2D visualization requires exactly 2 input variables")
    
    
    # =========================================================================
    # STEP 1: Convert SymPy → NumPy Function
    # =========================================================================
    
    # Buat SymPy symbols untuk variabel
    var_symbols = [sp.Symbol(var, real=True) for var in var_names]
    # Contoh: var_symbols = [Symbol('x'), Symbol('y')]
    
    # sp.lambdify(): Convert SymPy expression → Python/NumPy function
    # 
    # Contoh:
    #   F_expr = Matrix([[x + y], [2*x]])
    #   F_func = lambdify([x, y], F_expr, 'numpy')
    #   
    #   Sekarang bisa call: F_func(1, 2) → array([[3], [2]])
    # 
    # Parameter:
    #   - var_symbols: Input variables [x, y]
    #   - F_expr: Expression to convert
    #   - 'numpy': Use NumPy functions (fast numerical computation)
    
    F_func = sp.lambdify(var_symbols, F_expr, 'numpy')
    
    
    # =========================================================================
    # STEP 2: Buat Sample Vectors
    # =========================================================================
    
    # List vektor-vektor untuk di-plot
    sample_vectors = [
        np.array([1, 0]),    # Basis e₁ (sumbu x)
        np.array([0, 1]),    # Basis e₂ (sumbu y)
        np.array([1, 1]),    # Diagonal (45°)
        np.array([-1, 1]),   # Kuadran II
        np.array([1, -1]),   # Kuadran IV
        np.array([-1, -1]),  # Kuadran III
        np.array([2, 1]),    # Sample arbitrary
        np.array([1, 2]),    # Sample arbitrary
    ]
    
    
    # =========================================================================
    # STEP 3: Create Figure dengan 2 Subplots
    # =========================================================================
    
    # Create 1 row, 2 columns of subplots
    # figsize=(14, 6): Width 14 inch, height 6 inch
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    
    # =========================================================================
    # PLOT 1: VECTOR TRANSFORMATION
    # =========================================================================
    
    # Setup plot 1
    ax1.set_title('Vector Transformation', fontsize=14, fontweight='bold')
    ax1.axhline(y=0, color='k', linewidth=0.5, alpha=0.3)  # Garis horizontal y=0
    ax1.axvline(x=0, color='k', linewidth=0.5, alpha=0.3)  # Garis vertikal x=0
    ax1.grid(True, alpha=0.3)  # Grid dengan transparansi
    ax1.set_xlabel('x', fontsize=12)
    ax1.set_ylabel('y', fontsize=12)
    ax1.set_aspect('equal')  # Aspect ratio 1:1 (agar tidak distorted)
    
    # Loop setiap sample vector dan plot
    for vec in sample_vectors[:num_samples]:  # Ambil hanya num_samples pertama
        
        # Plot ORIGINAL vector (BIRU)
        # ax1.arrow(): Draw arrow from (0,0) to (vec[0], vec[1])
        # Parameter:
        #   - x, y: Starting point (0, 0)
        #   - dx, dy: Direction & length (vec[0], vec[1])
        #   - head_width, head_length: Arrow head size
        #   - fc, ec: Face color & edge color
        #   - alpha: Transparency (0.6 = 60% opaque)
        #   - linewidth: Thickness
        #   - label: For legend (only first vector gets label)
        
        ax1.arrow(0, 0, vec[0], vec[1], 
                 head_width=0.15, head_length=0.15,
                 fc='blue', ec='blue', alpha=0.6, linewidth=2, 
                 label='Original' if vec is sample_vectors[0] else '')
        
        # Transform vector menggunakan F_func
        try:
            # Call function: F_func(x, y) → transformed vector
            result = F_func(vec[0], vec[1])
            
            # Convert hasil ke NumPy array (jaga-jaga berbagai format output)
            if isinstance(result, np.ndarray):
                transformed = result.flatten()  # [[3], [2]] → [3, 2]
            else:
                # Jika result adalah list atau tuple
                transformed = np.array([float(result[0]), float(result[1])])
            
            # Plot TRANSFORMED vector (MERAH)
            ax1.arrow(0, 0, transformed[0], transformed[1], 
                     head_width=0.15, head_length=0.15,
                     fc='red', ec='red', alpha=0.6, linewidth=2, 
                     linestyle='--',  # Dashed line
                     label='Transformed' if vec is sample_vectors[0] else '')
            
        except Exception as e:
            # Jika error (misal: division by zero, overflow)
            # Skip vector ini dan lanjut ke berikutnya
            print(f"Error transforming vector {vec}: {e}")
            continue
    
    # Add legend (agar tidak duplicate, gunakan dict trick)
    handles, labels = ax1.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))  # Remove duplicates
    ax1.legend(by_label.values(), by_label.keys(), loc='upper right')
    
    # Auto-scale dengan padding
    ax1.autoscale()
    ax1.margins(0.1)  # 10% margin around data
    
    
    # =========================================================================
    # PLOT 2: GRID TRANSFORMATION
    # =========================================================================
    
    # Setup plot 2
    ax2.set_title('Grid Transformation', fontsize=14, fontweight='bold')
    ax2.axhline(y=0, color='k', linewidth=0.5, alpha=0.3)
    ax2.axvline(x=0, color='k', linewidth=0.5, alpha=0.3)
    ax2.grid(True, alpha=0.3)
    ax2.set_xlabel('x', fontsize=12)
    ax2.set_ylabel('y', fontsize=12)
    ax2.set_aspect('equal')
    
    # Buat grid: dari -2 sampai 2, 9 points
    # grid_range = [-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2]
    grid_range = np.linspace(-2, 2, 9)
    
    # Plot ORIGINAL grid (garis vertikal - light blue)
    for x in grid_range:  # Loop setiap x
        y_vals = grid_range  # y dari -2 sampai 2
        # Plot garis vertikal pada x tetap
        ax2.plot([x]*len(y_vals), y_vals, 'b-', alpha=0.3, linewidth=1)
    
    # Plot ORIGINAL grid (garis horizontal - light blue)
    for y in grid_range:  # Loop setiap y
        x_vals = grid_range  # x dari -2 sampai 2
        # Plot garis horizontal pada y tetap
        ax2.plot(x_vals, [y]*len(x_vals), 'b-', alpha=0.3, linewidth=1)
    
    # Plot TRANSFORMED grid (garis vertikal - merah)
    # Untuk setiap garis vertikal asli (x tetap), transform semua pointnya
    for x in grid_range:
        y_vals = grid_range
        transformed_points = []  # List untuk simpan points setelah transform
        
        for y in y_vals:
            try:
                # Transform point (x, y)
                result = F_func(x, y)
                
                # Convert ke array
                if isinstance(result, np.ndarray):
                    transformed = result.flatten()
                else:
                    transformed = np.array([float(result[0]), float(result[1])])
                
                transformed_points.append(transformed)
            except:
                # Skip jika error
                continue
        
        # Plot garis yang menghubungkan transformed points
        if transformed_points:
            transformed_points = np.array(transformed_points)  # Convert list → array
            # Plot: x-coordinates, y-coordinates
            ax2.plot(transformed_points[:, 0], transformed_points[:, 1], 
                    'r-', alpha=0.6, linewidth=1.5)
    
    # Plot TRANSFORMED grid (garis horizontal - merah)
    # Untuk setiap garis horizontal asli (y tetap), transform semua pointnya
    for y in grid_range:
        x_vals = grid_range
        transformed_points = []
        
        for x in x_vals:
            try:
                result = F_func(x, y)
                if isinstance(result, np.ndarray):
                    transformed = result.flatten()
                else:
                    transformed = np.array([float(result[0]), float(result[1])])
                transformed_points.append(transformed)
            except:
                continue
        
        if transformed_points:
            transformed_points = np.array(transformed_points)
            ax2.plot(transformed_points[:, 0], transformed_points[:, 1], 
                    'r-', alpha=0.6, linewidth=1.5)
    
    # Add legend untuk grid
    # Menggunakan Patch karena kita plot banyak lines (susah manual legend)
    original_patch = mpatches.Patch(color='blue', alpha=0.3, label='Original Grid')
    transformed_patch = mpatches.Patch(color='red', alpha=0.6, label='Transformed Grid')
    ax2.legend(handles=[original_patch, transformed_patch], loc='upper right')
    
    ax2.autoscale()
    ax2.margins(0.1)
    
    # Finalize layout
    plt.tight_layout()  # Adjust spacing agar tidak overlap
    
    return fig


# =============================================================================
# FUNGSI 2: VISUALIZE 3D - Plot transformasi dalam 3D (interaktif)
# =============================================================================

def visualize_3d(F_expr: sp.Matrix, var_names: List[str], num_samples: int = 10) -> go.Figure:
    """
    TUJUAN: Visualisasi transformasi 3D → 3D menggunakan Plotly (INTERAKTIF!)
    
    FITUR:
    - Scatter points: Vektor asli (biru) & transformed (merah)
    - Lines: Dari origin ke setiap vektor
    - Hover: Info koordinat saat mouse hover
    - Rotasi: User bisa rotate/zoom plot
    
    INPUT:
        F_expr: Matrix transformasi 3x1
        var_names: ["x", "y", "z"]
        num_samples: Jumlah vektor sampel
    
    OUTPUT:
        Plotly Figure (interaktif)
    """
    
    # =========================================================================
    # VALIDASI
    # =========================================================================
    if len(var_names) != 3:
        raise ValueError("3D visualization requires exactly 3 input variables")
    
    
    # =========================================================================
    # STEP 1: Convert SymPy → NumPy Function
    # =========================================================================
    var_symbols = [sp.Symbol(var, real=True) for var in var_names]
    F_func = sp.lambdify(var_symbols, F_expr, 'numpy')
    
    
    # =========================================================================
    # STEP 2: Buat Sample Vectors
    # =========================================================================
    
    # Set random seed untuk reproducibility (hasil sama setiap run)
    np.random.seed(42)
    sample_vectors = []
    
    # Tambah basis vectors & kombinasinya
    sample_vectors.extend([
        np.array([1, 0, 0]),    # e₁ (sumbu x)
        np.array([0, 1, 0]),    # e₂ (sumbu y)
        np.array([0, 0, 1]),    # e₃ (sumbu z)
        np.array([1, 1, 0]),    # Diagonal xy
        np.array([1, 0, 1]),    # Diagonal xz
        np.array([0, 1, 1]),    # Diagonal yz
        np.array([1, 1, 1]),    # Diagonal space
    ])
    
    # Tambah random vectors
    # Loop: num_samples - 7 kali (karena sudah ada 7 vectors di atas)
    for _ in range(num_samples - 7):
        # np.random.randn(3): Generate 3 random numbers dari distribusi normal
        # * 1.5: Scale up (agar tidak terlalu dekat origin)
        vec = np.random.randn(3) * 1.5
        sample_vectors.append(vec)
    
    
    # =========================================================================
    # STEP 3: Transform Semua Vectors
    # =========================================================================
    
    orig_points = []   # List untuk simpan vektor asli
    trans_points = []  # List untuk simpan vektor transformed
    
    for vec in sample_vectors[:num_samples]:  # Ambil hanya num_samples vectors
        try:
            # Transform vector
            result = F_func(vec[0], vec[1], vec[2])
            
            # Convert ke array
            if isinstance(result, np.ndarray):
                transformed = result.flatten()
            else:
                transformed = np.array([float(result[0]), float(result[1]), float(result[2])])
            
            # Simpan ke list
            orig_points.append(vec)
            trans_points.append(transformed)
            
        except Exception as e:
            print(f"Error transforming vector {vec}: {e}")
            continue
    
    # Convert lists ke NumPy arrays (untuk indexing lebih mudah)
    orig_points = np.array(orig_points)      # Shape: (num_samples, 3)
    trans_points = np.array(trans_points)    # Shape: (num_samples, 3)
    
    
    # =========================================================================
    # STEP 4: Create Plotly Figure
    # =========================================================================
    
    fig = go.Figure()  # Inisialisasi figure kosong
    
    # -------------------------------------------------------------------------
    # Trace 1: ORIGINAL VECTORS (scatter points - biru)
    # -------------------------------------------------------------------------
    fig.add_trace(go.Scatter3d(
        x=orig_points[:, 0],  # x-coordinates
        y=orig_points[:, 1],  # y-coordinates
        z=orig_points[:, 2],  # z-coordinates
        mode='markers',       # Display as points (bukan lines)
        name='Original',      # Legend label
        marker=dict(
            size=6,           # Point size
            color='blue',     # Color
            opacity=0.7       # Transparency
        ),
        # Hover text: Tampil saat mouse hover
        text=[f'Original: ({v[0]:.2f}, {v[1]:.2f}, {v[2]:.2f})' for v in orig_points],
        hoverinfo='text'      # Show custom text on hover
    ))
    
    # -------------------------------------------------------------------------
    # Trace 2-N: LINES dari origin ke original vectors (biru)
    # -------------------------------------------------------------------------
    # Loop setiap point dan draw line dari (0,0,0) ke point
    for point in orig_points:
        fig.add_trace(go.Scatter3d(
            x=[0, point[0]],      # Line dari 0 ke point[0]
            y=[0, point[1]],
            z=[0, point[2]],
            mode='lines',         # Display as line
            line=dict(
                color='blue',
                width=2
            ),
            opacity=0.4,
            showlegend=False,     # Don't show in legend (terlalu banyak)
            hoverinfo='skip'      # Don't show hover info
        ))
    
    # -------------------------------------------------------------------------
    # Trace: TRANSFORMED VECTORS (scatter points - merah)
    # -------------------------------------------------------------------------
    fig.add_trace(go.Scatter3d(
        x=trans_points[:, 0],
        y=trans_points[:, 1],
        z=trans_points[:, 2],
        mode='markers',
        name='Transformed',
        marker=dict(
            size=6,
            color='red',
            opacity=0.7,
            symbol='diamond'      # Simbol berbeda (diamond vs circle)
        ),
        text=[f'Transformed: ({v[0]:.2f}, {v[1]:.2f}, {v[2]:.2f})' for v in trans_points],
        hoverinfo='text'
    ))
    
    # -------------------------------------------------------------------------
    # Trace: LINES dari origin ke transformed vectors (merah dashed)
    # -------------------------------------------------------------------------
    for point in trans_points:
        fig.add_trace(go.Scatter3d(
            x=[0, point[0]],
            y=[0, point[1]],
            z=[0, point[2]],
            mode='lines',
            line=dict(
                color='red',
                width=2,
                dash='dash'       # Dashed line
            ),
            opacity=0.4,
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # -------------------------------------------------------------------------
    # Trace: ORIGIN marker (hitam cross)
    # -------------------------------------------------------------------------
    fig.add_trace(go.Scatter3d(
        x=[0], y=[0], z=[0],  # Point at origin
        mode='markers',
        name='Origin',
        marker=dict(
            size=8,
            color='black',
            symbol='cross'        # Symbol: cross/plus
        ),
        hoverinfo='text',
        text='Origin (0,0,0)'
    ))
    
    
    # =========================================================================
    # STEP 5: Update Layout (styling, axes, title)
    # =========================================================================
    
    fig.update_layout(
        title='3D Vector Transformation',
        
        # Scene: 3D plot settings
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z',
            aspectmode='cube',    # Equal aspect ratio (1:1:1)
            
            # Axes styling
            xaxis=dict(showgrid=True, zeroline=True, showline=True),
            yaxis=dict(showgrid=True, zeroline=True, showline=True),
            zaxis=dict(showgrid=True, zeroline=True, showline=True),
        ),
        
        showlegend=True,          # Show legend
        width=900,                # Plot width
        height=700,               # Plot height
        hovermode='closest'       # Hover mode: closest point
    )
    
    return fig


# =============================================================================
# FUNGSI 3: CREATE TRANSFORMATION MATRIX VISUAL - Visual representasi matrix
# =============================================================================

def create_transformation_matrix_visual(F_expr: sp.Matrix, var_names: List[str]) -> Figure:
    """
    TUJUAN: Buat visual representasi matrix transformasi
    
    FUNGSI INI TIDAK DIPAKAI DI APP SAAT INI
    Tapi berguna untuk debugging atau export matrix as image
    
    OUTPUT:
        Figure dengan:
        - Title: F(x, y, z)
        - Matrix dalam ASCII art
        - LaTeX representation
    """
    
    # Create figure dengan no axes
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.axis('off')  # Hide axes
    
    # Title di atas
    title_text = f"Transformation F({', '.join(var_names)})"
    ax.text(0.5, 0.9, title_text, 
           ha='center', va='top',  # Horizontal/vertical alignment
           fontsize=16, fontweight='bold',
           transform=ax.transAxes)  # Use axes coordinates (0-1)
    
    # Matrix representation (ASCII art) di tengah
    matrix_str = sp.pretty(F_expr, use_unicode=True)
    ax.text(0.5, 0.5, matrix_str, 
           ha='center', va='center',
           fontsize=14,
           family='monospace',      # Monospace font untuk matrix
           transform=ax.transAxes,
           bbox=dict(               # Box around text
               boxstyle='round', 
               facecolor='wheat', 
               alpha=0.5
           ))
    
    # LaTeX representation di bawah
    latex_str = f"$F({', '.join(var_names)}) = {sp.latex(F_expr)}$"
    ax.text(0.5, 0.1, latex_str, 
           ha='center', va='bottom',
           fontsize=12,
           transform=ax.transAxes)
    
    return fig


# =============================================================================
# END OF VIZ.PY
# =============================================================================

