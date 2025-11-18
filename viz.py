"""
Visualization functions for 2D and 3D vector transformations.
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
import plotly.graph_objects as go
import sympy as sp
from typing import List


def visualize_2d(F_expr: sp.Matrix, var_names: List[str], num_samples: int = 5) -> Figure:
    """
    Create 2D visualization of vector transformation.
    
    Args:
        F_expr: Transformation matrix (2x1)
        var_names: Variable names (should be 2)
        num_samples: Number of sample vectors
        
    Returns:
        Matplotlib Figure
    """
    if len(var_names) != 2:
        raise ValueError("2D visualization requires exactly 2 input variables")
    
    # Convert SymPy expression to numpy-compatible function
    var_symbols = [sp.Symbol(var, real=True) for var in var_names]
    
    # Lambdify for numerical evaluation
    F_func = sp.lambdify(var_symbols, F_expr, 'numpy')
    
    # Create sample vectors
    sample_vectors = [
        np.array([1, 0]),
        np.array([0, 1]),
        np.array([1, 1]),
        np.array([-1, 1]),
        np.array([1, -1]),
        np.array([-1, -1]),
        np.array([2, 1]),
        np.array([1, 2]),
    ]
    
    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Plot 1: Original and transformed vectors
    ax1.set_title('Vector Transformation', fontsize=14, fontweight='bold')
    ax1.axhline(y=0, color='k', linewidth=0.5, alpha=0.3)
    ax1.axvline(x=0, color='k', linewidth=0.5, alpha=0.3)
    ax1.grid(True, alpha=0.3)
    ax1.set_xlabel('x', fontsize=12)
    ax1.set_ylabel('y', fontsize=12)
    ax1.set_aspect('equal')
    
    # Plot original and transformed vectors
    for vec in sample_vectors[:num_samples]:
        # Original vector (blue)
        ax1.arrow(0, 0, vec[0], vec[1], head_width=0.15, head_length=0.15,
                 fc='blue', ec='blue', alpha=0.6, linewidth=2, label='Original' if vec is sample_vectors[0] else '')
        
        # Transform the vector
        try:
            result = F_func(vec[0], vec[1])
            if isinstance(result, np.ndarray):
                transformed = result.flatten()
            else:
                transformed = np.array([float(result[0]), float(result[1])])
            
            # Transformed vector (red)
            ax1.arrow(0, 0, transformed[0], transformed[1], head_width=0.15, head_length=0.15,
                     fc='red', ec='red', alpha=0.6, linewidth=2, linestyle='--',
                     label='Transformed' if vec is sample_vectors[0] else '')
            
        except Exception as e:
            print(f"Error transforming vector {vec}: {e}")
            continue
    
    # Add legend
    handles, labels = ax1.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    ax1.legend(by_label.values(), by_label.keys(), loc='upper right')
    
    # Auto-scale with some padding
    ax1.autoscale()
    ax1.margins(0.1)
    
    # Plot 2: Grid transformation
    ax2.set_title('Grid Transformation', fontsize=14, fontweight='bold')
    ax2.axhline(y=0, color='k', linewidth=0.5, alpha=0.3)
    ax2.axvline(x=0, color='k', linewidth=0.5, alpha=0.3)
    ax2.grid(True, alpha=0.3)
    ax2.set_xlabel('x', fontsize=12)
    ax2.set_ylabel('y', fontsize=12)
    ax2.set_aspect('equal')
    
    # Create grid
    grid_range = np.linspace(-2, 2, 9)
    
    # Plot original grid (light blue)
    for x in grid_range:
        y_vals = grid_range
        ax2.plot([x]*len(y_vals), y_vals, 'b-', alpha=0.3, linewidth=1)
    for y in grid_range:
        x_vals = grid_range
        ax2.plot(x_vals, [y]*len(x_vals), 'b-', alpha=0.3, linewidth=1)
    
    # Plot transformed grid (red)
    for x in grid_range:
        y_vals = grid_range
        transformed_points = []
        for y in y_vals:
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
            ax2.plot(transformed_points[:, 0], transformed_points[:, 1], 'r-', alpha=0.6, linewidth=1.5)
    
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
            ax2.plot(transformed_points[:, 0], transformed_points[:, 1], 'r-', alpha=0.6, linewidth=1.5)
    
    # Add legend for grid
    original_patch = mpatches.Patch(color='blue', alpha=0.3, label='Original Grid')
    transformed_patch = mpatches.Patch(color='red', alpha=0.6, label='Transformed Grid')
    ax2.legend(handles=[original_patch, transformed_patch], loc='upper right')
    
    ax2.autoscale()
    ax2.margins(0.1)
    
    plt.tight_layout()
    return fig


def visualize_3d(F_expr: sp.Matrix, var_names: List[str], num_samples: int = 10) -> go.Figure:
    """
    Create 3D visualization of vector transformation using Plotly.
    
    Args:
        F_expr: Transformation matrix (3x1)
        var_names: Variable names (should be 3)
        num_samples: Number of sample vectors
        
    Returns:
        Plotly Figure
    """
    if len(var_names) != 3:
        raise ValueError("3D visualization requires exactly 3 input variables")
    
    # Convert SymPy expression to numpy-compatible function
    var_symbols = [sp.Symbol(var, real=True) for var in var_names]
    F_func = sp.lambdify(var_symbols, F_expr, 'numpy')
    
    # Create sample vectors
    np.random.seed(42)
    sample_vectors = []
    
    # Add basis vectors
    sample_vectors.extend([
        np.array([1, 0, 0]),
        np.array([0, 1, 0]),
        np.array([0, 0, 1]),
        np.array([1, 1, 0]),
        np.array([1, 0, 1]),
        np.array([0, 1, 1]),
        np.array([1, 1, 1]),
    ])
    
    # Add random vectors
    for _ in range(num_samples - 7):
        vec = np.random.randn(3) * 1.5
        sample_vectors.append(vec)
    
    # Prepare data for plotting
    orig_points = []
    trans_points = []
    
    for vec in sample_vectors[:num_samples]:
        try:
            result = F_func(vec[0], vec[1], vec[2])
            if isinstance(result, np.ndarray):
                transformed = result.flatten()
            else:
                transformed = np.array([float(result[0]), float(result[1]), float(result[2])])
            
            orig_points.append(vec)
            trans_points.append(transformed)
        except Exception as e:
            print(f"Error transforming vector {vec}: {e}")
            continue
    
    orig_points = np.array(orig_points)
    trans_points = np.array(trans_points)
    
    # Create figure
    fig = go.Figure()
    
    # Add original vectors as scatter points
    fig.add_trace(go.Scatter3d(
        x=orig_points[:, 0],
        y=orig_points[:, 1],
        z=orig_points[:, 2],
        mode='markers',
        name='Original',
        marker=dict(size=6, color='blue', opacity=0.7),
        text=[f'Original: ({v[0]:.2f}, {v[1]:.2f}, {v[2]:.2f})' for v in orig_points],
        hoverinfo='text'
    ))
    
    # Add lines from origin to original vectors
    for point in orig_points:
        fig.add_trace(go.Scatter3d(
            x=[0, point[0]],
            y=[0, point[1]],
            z=[0, point[2]],
            mode='lines',
            line=dict(color='blue', width=2),
            opacity=0.4,
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Add transformed vectors as scatter points
    fig.add_trace(go.Scatter3d(
        x=trans_points[:, 0],
        y=trans_points[:, 1],
        z=trans_points[:, 2],
        mode='markers',
        name='Transformed',
        marker=dict(size=6, color='red', opacity=0.7, symbol='diamond'),
        text=[f'Transformed: ({v[0]:.2f}, {v[1]:.2f}, {v[2]:.2f})' for v in trans_points],
        hoverinfo='text'
    ))
    
    # Add lines from origin to transformed vectors
    for point in trans_points:
        fig.add_trace(go.Scatter3d(
            x=[0, point[0]],
            y=[0, point[1]],
            z=[0, point[2]],
            mode='lines',
            line=dict(color='red', width=2, dash='dash'),
            opacity=0.4,
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Add origin marker
    fig.add_trace(go.Scatter3d(
        x=[0],
        y=[0],
        z=[0],
        mode='markers',
        name='Origin',
        marker=dict(size=8, color='black', symbol='cross'),
        hoverinfo='text',
        text='Origin (0,0,0)'
    ))
    
    # Update layout
    fig.update_layout(
        title='3D Vector Transformation',
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z',
            aspectmode='cube',
            xaxis=dict(showgrid=True, zeroline=True, showline=True),
            yaxis=dict(showgrid=True, zeroline=True, showline=True),
            zaxis=dict(showgrid=True, zeroline=True, showline=True),
        ),
        showlegend=True,
        width=900,
        height=700,
        hovermode='closest'
    )
    
    return fig


def create_transformation_matrix_visual(F_expr: sp.Matrix, var_names: List[str]) -> Figure:
    """
    Create a visual representation of the transformation matrix.
    
    Args:
        F_expr: Transformation matrix
        var_names: Variable names
        
    Returns:
        Matplotlib Figure
    """
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.axis('off')
    
    # Title
    title_text = f"Transformation F({', '.join(var_names)})"
    ax.text(0.5, 0.9, title_text, ha='center', va='top', fontsize=16, fontweight='bold',
            transform=ax.transAxes)
    
    # Matrix representation
    matrix_str = sp.pretty(F_expr, use_unicode=True)
    ax.text(0.5, 0.5, matrix_str, ha='center', va='center', fontsize=14,
            family='monospace', transform=ax.transAxes,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # LaTeX representation
    latex_str = f"$F({', '.join(var_names)}) = {sp.latex(F_expr)}$"
    ax.text(0.5, 0.1, latex_str, ha='center', va='bottom', fontsize=12,
            transform=ax.transAxes)
    
    return fig

