"""
Visualization Utilities
Create plots for satellite positions, building maps, error analysis, etc.
"""

import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from typing import List, Dict, Optional
import pandas as pd

def plot_satellite_skyplot(satellite_info: List[Dict], 
                          is_los: np.ndarray,
                          title: str = "Satellite Sky Plot") -> go.Figure:
    """
    Create polar sky plot showing satellite positions
    
    Args:
        satellite_info: List of satellite information dictionaries
        is_los: Boolean array indicating LOS satellites
        title: Plot title
        
    Returns:
        Plotly figure
    """
    # Extract data
    azimuths = [s['azimuth'] for s in satellite_info]
    elevations = [s['elevation'] for s in satellite_info]
    prns = [s['prn'] for s in satellite_info]
    
    # Convert to radians for polar plot
    azimuths_rad = np.deg2rad(azimuths)
    
    # Create figure
    fig = go.Figure()
    
    # Plot LOS satellites
    los_indices = np.where(is_los)[0]
    if len(los_indices) > 0:
        fig.add_trace(go.Scatterpolar(
            r=[90 - elevations[i] for i in los_indices],  # 90 - elevation for polar coords
            theta=[azimuths[i] for i in los_indices],
            mode='markers+text',
            name='LOS Satellites',
            text=[f"PRN {prns[i]}" for i in los_indices],
            textposition="top center",
            marker=dict(size=12, color='green', symbol='circle'),
            textfont=dict(size=10)
        ))
    
    # Plot NLOS satellites
    nlos_indices = np.where(~is_los)[0]
    if len(nlos_indices) > 0:
        fig.add_trace(go.Scatterpolar(
            r=[90 - elevations[i] for i in nlos_indices],
            theta=[azimuths[i] for i in nlos_indices],
            mode='markers+text',
            name='NLOS Satellites',
            text=[f"PRN {prns[i]}" for i in nlos_indices],
            textposition="top center",
            marker=dict(size=12, color='red', symbol='x'),
            textfont=dict(size=10)
        ))
    
    # Update layout
    fig.update_layout(
        title=title,
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 90],
                tickvals=[0, 30, 60, 90],
                ticktext=['90°', '60°', '30°', '0°']
            ),
            angularaxis=dict(
                direction='clockwise',
                rotation=90
            )
        ),
        showlegend=True,
        height=500
    )
    
    return fig


def plot_city_map_2d(buildings: List[Dict],
                    receiver_path: np.ndarray,
                    estimated_path: Optional[np.ndarray] = None,
                    title: str = "City Map") -> go.Figure:
    """
    Create 2D map of city with buildings and receiver path
    
    Args:
        buildings: List of building dictionaries
        receiver_path: True receiver path [N, 3]
        estimated_path: Estimated receiver path [N, 3] (optional)
        title: Plot title
        
    Returns:
        Plotly figure
    """
    fig = go.Figure()
    
    # Plot buildings
    for building in buildings:
        x = building['x']
        y = building['y']
        width = building['width']
        depth = building['depth']
        
        # Create rectangle
        fig.add_trace(go.Scatter(
            x=[x, x + width, x + width, x, x],
            y=[y, y, y + depth, y + depth, y],
            fill='toself',
            fillcolor='lightgray',
            line=dict(color='black', width=1),
            mode='lines',
            showlegend=False,
            hovertemplate=f"Building<br>Height: {building['height']:.0f}m<extra></extra>"
        ))
    
    # Plot true path
    fig.add_trace(go.Scatter(
        x=receiver_path[:, 0],
        y=receiver_path[:, 1],
        mode='lines+markers',
        name='True Path',
        line=dict(color='blue', width=2),
        marker=dict(size=4)
    ))
    
    # Plot estimated path if provided
    if estimated_path is not None:
        fig.add_trace(go.Scatter(
            x=estimated_path[:, 0],
            y=estimated_path[:, 1],
            mode='lines+markers',
            name='Estimated Path',
            line=dict(color='red', width=2, dash='dash'),
            marker=dict(size=4)
        ))
    
    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title="East (m)",
        yaxis_title="North (m)",
        yaxis=dict(scaleanchor="x", scaleratio=1),
        height=600,
        showlegend=True
    )
    
    return fig


def plot_city_map_3d(buildings: List[Dict],
                    receiver_path: np.ndarray,
                    satellite_vectors: Optional[np.ndarray] = None,
                    is_los: Optional[np.ndarray] = None,
                    title: str = "3D City Environment") -> go.Figure:
    """
    Create 3D visualization of city with buildings
    
    Args:
        buildings: List of building dictionaries
        receiver_path: Receiver path [N, 3]
        satellite_vectors: Satellite direction vectors (optional)
        is_los: LOS indicators (optional)
        title: Plot title
        
    Returns:
        Plotly figure
    """
    fig = go.Figure()
    
    # Plot buildings as 3D boxes
    for building in buildings:
        x, y = building['x'], building['y']
        width, depth, height = building['width'], building['depth'], building['height']
        
        # Define the 8 vertices of the box
        vertices = np.array([
            [x, y, 0], [x + width, y, 0], [x + width, y + depth, 0], [x, y + depth, 0],
            [x, y, height], [x + width, y, height], [x + width, y + depth, height], [x, y + depth, height]
        ])
        
        # Define the 12 edges
        edges = [
            [0, 1], [1, 2], [2, 3], [3, 0],  # Bottom
            [4, 5], [5, 6], [6, 7], [7, 4],  # Top
            [0, 4], [1, 5], [2, 6], [3, 7]   # Vertical
        ]
        
        # Plot edges
        for edge in edges:
            fig.add_trace(go.Scatter3d(
                x=[vertices[edge[0], 0], vertices[edge[1], 0]],
                y=[vertices[edge[0], 1], vertices[edge[1], 1]],
                z=[vertices[edge[0], 2], vertices[edge[1], 2]],
                mode='lines',
                line=dict(color='gray', width=2),
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # Add building face
        fig.add_trace(go.Mesh3d(
            x=vertices[:, 0],
            y=vertices[:, 1],
            z=vertices[:, 2],
            i=[0, 0, 0, 1, 1, 2, 2, 3, 4, 4, 4, 5],
            j=[1, 3, 4, 2, 5, 3, 6, 7, 5, 7, 0, 6],
            k=[2, 4, 5, 6, 6, 7, 7, 4, 6, 0, 1, 1],
            opacity=0.3,
            color='lightblue',
            showlegend=False
        ))
    
    # Plot receiver path
    fig.add_trace(go.Scatter3d(
        x=receiver_path[:, 0],
        y=receiver_path[:, 1],
        z=receiver_path[:, 2],
        mode='lines+markers',
        name='Receiver Path',
        line=dict(color='red', width=4),
        marker=dict(size=3)
    ))
    
    # Plot satellite rays if provided
    if satellite_vectors is not None and is_los is not None:
        receiver_pos = receiver_path[0]  # Use first position
        ray_length = 200  # meters
        
        for i, (vec, los) in enumerate(zip(satellite_vectors, is_los)):
            end_pos = receiver_pos + vec * ray_length
            color = 'green' if los else 'red'
            name = 'LOS Ray' if los else 'NLOS Ray'
            
            fig.add_trace(go.Scatter3d(
                x=[receiver_pos[0], end_pos[0]],
                y=[receiver_pos[1], end_pos[1]],
                z=[receiver_pos[2], end_pos[2]],
                mode='lines',
                name=name,
                line=dict(color=color, width=2, dash='dash'),
                showlegend=(i == 0)  # Only show first ray in legend
            ))
    
    # Update layout
    fig.update_layout(
        title=title,
        scene=dict(
            xaxis_title="East (m)",
            yaxis_title="North (m)",
            zaxis_title="Up (m)",
            aspectmode='manual',
            aspectratio=dict(x=1, y=1, z=0.5)
        ),
        height=700
    )
    
    return fig


def plot_error_comparison(standard_errors: np.ndarray,
                         mitigated_errors: np.ndarray,
                         title: str = "Position Error Comparison") -> go.Figure:
    """
    Plot comparison of position errors
    
    Args:
        standard_errors: Errors from standard GPS
        mitigated_errors: Errors from mitigated GPS
        title: Plot title
        
    Returns:
        Plotly figure
    """
    time_steps = np.arange(len(standard_errors))
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=time_steps,
        y=standard_errors,
        mode='lines',
        name='Standard GPS',
        line=dict(color='red', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=time_steps,
        y=mitigated_errors,
        mode='lines',
        name='Geometry-Aided GPS',
        line=dict(color='green', width=2)
    ))
    
    # Add mean lines
    fig.add_hline(
        y=np.mean(standard_errors),
        line_dash="dash",
        line_color="red",
        annotation_text=f"Mean: {np.mean(standard_errors):.2f}m"
    )
    
    fig.add_hline(
        y=np.mean(mitigated_errors),
        line_dash="dash",
        line_color="green",
        annotation_text=f"Mean: {np.mean(mitigated_errors):.2f}m"
    )
    
    fig.update_layout(
        title=title,
        xaxis_title="Time Step",
        yaxis_title="Position Error (m)",
        height=400,
        showlegend=True
    )
    
    return fig


def plot_error_histogram(standard_errors: np.ndarray,
                        mitigated_errors: np.ndarray,
                        title: str = "Error Distribution") -> go.Figure:
    """
    Plot histogram of position errors
    
    Args:
        standard_errors: Errors from standard GPS
        mitigated_errors: Errors from mitigated GPS
        title: Plot title
        
    Returns:
        Plotly figure
    """
    fig = go.Figure()
    
    fig.add_trace(go.Histogram(
        x=standard_errors,
        name='Standard GPS',
        opacity=0.6,
        marker_color='red',
        nbinsx=30
    ))
    
    fig.add_trace(go.Histogram(
        x=mitigated_errors,
        name='Geometry-Aided GPS',
        opacity=0.6,
        marker_color='green',
        nbinsx=30
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Position Error (m)",
        yaxis_title="Frequency",
        barmode='overlay',
        height=400,
        showlegend=True
    )
    
    return fig


def plot_cdf(standard_errors: np.ndarray,
            mitigated_errors: np.ndarray,
            title: str = "Cumulative Distribution Function") -> go.Figure:
    """
    Plot CDF of position errors
    
    Args:
        standard_errors: Errors from standard GPS
        mitigated_errors: Errors from mitigated GPS
        title: Plot title
        
    Returns:
        Plotly figure
    """
    # Sort errors
    std_sorted = np.sort(standard_errors)
    mit_sorted = np.sort(mitigated_errors)
    
    # Calculate CDF
    std_cdf = np.arange(1, len(std_sorted) + 1) / len(std_sorted) * 100
    mit_cdf = np.arange(1, len(mit_sorted) + 1) / len(mit_sorted) * 100
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=std_sorted,
        y=std_cdf,
        mode='lines',
        name='Standard GPS',
        line=dict(color='red', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=mit_sorted,
        y=mit_cdf,
        mode='lines',
        name='Geometry-Aided GPS',
        line=dict(color='green', width=2)
    ))
    
    # Add reference lines for common percentiles
    for percentile in [50, 68, 95]:
        fig.add_hline(
            y=percentile,
            line_dash="dot",
            line_color="gray",
            annotation_text=f"{percentile}%"
        )
    
    fig.update_layout(
        title=title,
        xaxis_title="Position Error (m)",
        yaxis_title="Cumulative Probability (%)",
        height=400,
        showlegend=True
    )
    
    return fig


def plot_satellite_availability(num_visible: np.ndarray,
                               num_los: np.ndarray,
                               num_nlos: np.ndarray,
                               title: str = "Satellite Availability") -> go.Figure:
    """
    Plot satellite availability over time
    
    Args:
        num_visible: Number of visible satellites
        num_los: Number of LOS satellites
        num_nlos: Number of NLOS satellites
        title: Plot title
        
    Returns:
        Plotly figure
    """
    time_steps = np.arange(len(num_visible))
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=time_steps,
        y=num_visible,
        mode='lines',
        name='Total Visible',
        line=dict(color='blue', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=time_steps,
        y=num_los,
        mode='lines',
        name='LOS',
        line=dict(color='green', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=time_steps,
        y=num_nlos,
        mode='lines',
        name='NLOS',
        line=dict(color='red', width=2)
    ))
    
    # Add minimum satellite line (4 needed for 3D fix)
    fig.add_hline(
        y=4,
        line_dash="dash",
        line_color="orange",
        annotation_text="Minimum for 3D fix"
    )
    
    fig.update_layout(
        title=title,
        xaxis_title="Time Step",
        yaxis_title="Number of Satellites",
        height=400,
        showlegend=True
    )
    
    return fig


def create_metrics_table(metrics_dict: Dict) -> pd.DataFrame:
    """
    Create pandas DataFrame from metrics dictionary
    
    Args:
        metrics_dict: Dictionary of metrics
        
    Returns:
        DataFrame
    """
    data = {
        'Metric': [],
        'Value': []
    }
    
    for key, value in metrics_dict.items():
        if isinstance(value, (int, float, np.number)):
            data['Metric'].append(key.replace('_', ' ').title())
            if 'percent' in key.lower():
                data['Value'].append(f"{value:.2f}%")
            else:
                data['Value'].append(f"{value:.2f}")
    
    return pd.DataFrame(data)
