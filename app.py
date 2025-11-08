"""
GPS Multipath Error Mitigation - Streamlit Application
Interactive UI for simulating and analyzing GPS multipath mitigation using 3D building geometry
"""

import streamlit as st
import numpy as np
import pandas as pd
from typing import Dict, List

# Import project modules
from satellite_simulation import SatelliteSimulation, generate_receiver_path
from building_geometry import CityEnvironment
from gps_processing import GPSProcessor
from mitigation import MultipathMitigation, apply_kalman_smoothing
from metrics import PerformanceMetrics
from visualization import (
    plot_satellite_skyplot, plot_city_map_2d, plot_city_map_3d,
    plot_error_comparison, plot_error_histogram, plot_cdf,
    plot_satellite_availability, create_metrics_table
)

# Page configuration
st.set_page_config(
    page_title="GPS Multipath Mitigation",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title and description
st.title("🛰️ GPS Multipath Error Mitigation Using 3D Building Geometry")
st.markdown("""
**Students:** Anusuri Bhuvan Sai and Bandaru Hema Mounika  
**Course:** ESE 525 - Fall 2025

This interactive simulation demonstrates how 3D building geometry can be used to detect and mitigate 
GPS multipath errors in urban environments.
""")

# Sidebar controls
st.sidebar.header("⚙️ Simulation Parameters")

# Simulation settings
st.sidebar.subheader("Environment Settings")
num_satellites = st.sidebar.slider("Number of Satellites", 8, 16, 12)
num_buildings = st.sidebar.slider("Number of Buildings", 10, 40, 20)
grid_size = st.sidebar.slider("City Grid Size (m)", 300, 800, 500)
num_path_points = st.sidebar.slider("Path Points", 20, 100, 50)

st.sidebar.subheader("Building Configuration")
building_layout = st.sidebar.radio("Building Layout", ["Random", "Grid"])
min_building_height = st.sidebar.slider("Min Building Height (m)", 10, 50, 20)
max_building_height = st.sidebar.slider("Max Building Height (m)", 50, 200, 150)

st.sidebar.subheader("Signal Parameters")
los_noise = st.sidebar.slider("LOS Noise Std Dev (m)", 1.0, 10.0, 3.0)
nlos_bias_mean = st.sidebar.slider("NLOS Bias Mean (m)", 20.0, 100.0, 50.0)
nlos_bias_std = st.sidebar.slider("NLOS Bias Std Dev (m)", 10.0, 40.0, 20.0)

st.sidebar.subheader("Mitigation Method")
mitigation_method = st.sidebar.selectbox(
    "Select Mitigation Strategy",
    ["NLOS Exclusion", "Elevation Weighting", "Combined (NLOS + Elevation)", "Standard GPS (No Mitigation)"]
)

elevation_cutoff = st.sidebar.slider("Elevation Cutoff (degrees)", 5.0, 30.0, 10.0)
apply_kalman = st.sidebar.checkbox("Apply Kalman Filtering", value=False)

# Random seed for reproducibility
random_seed = st.sidebar.number_input("Random Seed", 0, 9999, 42)

# Run simulation button
run_simulation = st.sidebar.button("🚀 Run Simulation", type="primary")

# Initialize session state
if 'simulation_complete' not in st.session_state:
    st.session_state.simulation_complete = False

# Main simulation logic
if run_simulation:
    with st.spinner("Running simulation..."):
        # Initialize components
        sat_sim = SatelliteSimulation(num_satellites=num_satellites, seed=random_seed)
        city = CityEnvironment(grid_size=grid_size, seed=random_seed)
        gps_proc = GPSProcessor()
        mitigation = MultipathMitigation()
        metrics_calc = PerformanceMetrics()
        
        # Generate city environment
        if building_layout == "Random":
            city.generate_random_buildings(
                num_buildings=num_buildings,
                min_height=min_building_height,
                max_height=max_building_height
            )
        else:
            city.generate_grid_buildings(
                blocks_x=4,
                blocks_y=4,
                min_height=min_building_height,
                max_height=max_building_height
            )
        
        # Generate receiver path
        receiver_path = generate_receiver_path(num_path_points, grid_size, seed=random_seed)
        
        # Initialize result storage
        standard_positions = []
        mitigated_positions = []
        is_los_list = []
        satellite_positions_all = []
        
        # Simulate for each path point
        progress_bar = st.progress(0)
        for i, true_pos in enumerate(receiver_path):
            # Update progress
            progress_bar.progress((i + 1) / len(receiver_path))
            
            # Generate satellite positions
            az_el = sat_sim.generate_satellite_positions(time_offset=i * 30)  # 30 sec intervals
            sat_vectors = sat_sim.calculate_satellite_vectors(az_el)
            
            # Check line-of-sight
            is_los = city.check_all_satellites(true_pos, sat_vectors)
            is_los_list.append(is_los)
            
            # Calculate true ranges
            true_ranges = sat_sim.calculate_geometric_ranges(true_pos, sat_vectors)
            
            # Generate pseudoranges with errors
            pseudoranges = sat_sim.generate_pseudoranges(
                true_ranges,
                is_los,
                los_noise_std=los_noise,
                nlos_bias_mean=nlos_bias_mean,
                nlos_bias_std=nlos_bias_std
            )
            
            # Add clock bias
            pseudoranges = gps_proc.add_receiver_clock_bias(pseudoranges)
            
            # Generate satellite positions for positioning
            sat_positions = gps_proc.generate_satellite_positions_from_vectors(
                true_pos, sat_vectors
            )
            satellite_positions_all.append(sat_positions)
            
            # Standard GPS (no mitigation)
            std_pos, _, _ = mitigation.standard_gps(pseudoranges, sat_positions)
            standard_positions.append(std_pos)
            
            # Mitigated GPS
            if mitigation_method == "NLOS Exclusion":
                mit_pos, _, _ = mitigation.nlos_exclusion(
                    pseudoranges, sat_positions, is_los
                )
            elif mitigation_method == "Elevation Weighting":
                mit_pos, _, _ = mitigation.elevation_weighting(
                    pseudoranges, sat_positions, true_pos, az_el[:, 1], elevation_cutoff
                )
            elif mitigation_method == "Combined (NLOS + Elevation)":
                mit_pos, _, _ = mitigation.combined_mitigation(
                    pseudoranges, sat_positions, az_el[:, 1], is_los, elevation_cutoff
                )
            else:  # Standard GPS
                mit_pos = std_pos.copy()
            
            mitigated_positions.append(mit_pos)
        
        progress_bar.empty()
        
        # Convert to arrays
        standard_positions = np.array(standard_positions)
        mitigated_positions = np.array(mitigated_positions)
        
        # Apply Kalman filtering if enabled
        if apply_kalman and mitigation_method != "Standard GPS (No Mitigation)":
            mitigated_positions = apply_kalman_smoothing(mitigated_positions)
        
        # Calculate metrics
        standard_metrics = metrics_calc.calculate_position_errors(
            standard_positions, receiver_path
        )
        mitigated_metrics = metrics_calc.calculate_position_errors(
            mitigated_positions, receiver_path
        )
        
        improvement_metrics = metrics_calc.calculate_accuracy_improvement(
            standard_metrics['position_errors'],
            mitigated_metrics['position_errors']
        )
        
        satellite_metrics = metrics_calc.calculate_satellite_availability(
            is_los_list, num_satellites
        )
        
        dop_standard = metrics_calc.calculate_dop_statistics(
            satellite_positions_all, receiver_path
        )
        dop_mitigated = metrics_calc.calculate_dop_statistics(
            [sat_positions[is_los_list[i]] for i, sat_positions in enumerate(satellite_positions_all)],
            receiver_path
        )
        
        # Store results in session state
        st.session_state.simulation_complete = True
        st.session_state.results = {
            'city': city,
            'receiver_path': receiver_path,
            'standard_positions': standard_positions,
            'mitigated_positions': mitigated_positions,
            'standard_metrics': standard_metrics,
            'mitigated_metrics': mitigated_metrics,
            'improvement_metrics': improvement_metrics,
            'satellite_metrics': satellite_metrics,
            'dop_standard': dop_standard,
            'dop_mitigated': dop_mitigated,
            'is_los_list': is_los_list,
            'last_az_el': az_el,
            'last_is_los': is_los,
            'sat_sim': sat_sim
        }
        
        st.success("✅ Simulation completed successfully!")

# Display results
if st.session_state.simulation_complete:
    results = st.session_state.results
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Summary", "🗺️ City Map", "🛰️ Satellites", "📈 Performance", "📋 Detailed Metrics"
    ])
    
    with tab1:
        st.header("📊 Simulation Summary")
        
        # Key metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Standard GPS RMS Error",
                f"{results['standard_metrics']['rms_3d']:.2f} m"
            )
        
        with col2:
            st.metric(
                "Mitigated GPS RMS Error",
                f"{results['mitigated_metrics']['rms_3d']:.2f} m",
                delta=f"-{results['improvement_metrics']['rms_improvement']:.2f} m"
            )
        
        with col3:
            st.metric(
                "Error Reduction",
                f"{results['improvement_metrics']['rms_improvement_percent']:.1f}%"
            )
        
        with col4:
            st.metric(
                "Average LOS Satellites",
                f"{results['satellite_metrics']['mean_los']:.1f}"
            )
        
        st.markdown("---")
        
        # Error comparison plot
        st.subheader("Position Error Over Time")
        fig_error = plot_error_comparison(
            results['standard_metrics']['position_errors'],
            results['mitigated_metrics']['position_errors']
        )
        st.plotly_chart(fig_error, use_container_width=True)
        
        # Error distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Error Distribution")
            fig_hist = plot_error_histogram(
                results['standard_metrics']['position_errors'],
                results['mitigated_metrics']['position_errors']
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            st.subheader("Cumulative Distribution")
            fig_cdf = plot_cdf(
                results['standard_metrics']['position_errors'],
                results['mitigated_metrics']['position_errors']
            )
            st.plotly_chart(fig_cdf, use_container_width=True)
    
    with tab2:
        st.header("🗺️ City Environment")
        
        # 2D Map
        st.subheader("2D City Map with Trajectories")
        buildings_data = results['city'].get_building_data()
        fig_2d = plot_city_map_2d(
            buildings_data,
            results['receiver_path'],
            results['mitigated_positions'][:, :3]
        )
        st.plotly_chart(fig_2d, use_container_width=True)
        
        # 3D Map
        st.subheader("3D City Visualization")
        fig_3d = plot_city_map_3d(
            buildings_data,
            results['receiver_path'],
            results['sat_sim'].calculate_satellite_vectors(results['last_az_el']),
            results['last_is_los']
        )
        st.plotly_chart(fig_3d, use_container_width=True)
    
    with tab3:
        st.header("🛰️ Satellite Information")
        
        # Sky plot
        st.subheader("Satellite Sky Plot (Last Time Step)")
        sat_info = results['sat_sim'].get_satellite_info(results['last_az_el'])
        fig_sky = plot_satellite_skyplot(sat_info, results['last_is_los'])
        st.plotly_chart(fig_sky, use_container_width=True)
        
        # Satellite availability
        st.subheader("Satellite Availability Over Time")
        fig_avail = plot_satellite_availability(
            results['satellite_metrics']['num_visible_timeline'],
            results['satellite_metrics']['num_los_timeline'],
            results['satellite_metrics']['num_nlos_timeline']
        )
        st.plotly_chart(fig_avail, use_container_width=True)
        
        # Satellite statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Avg Visible", f"{results['satellite_metrics']['mean_visible']:.1f}")
        with col2:
            st.metric("Avg LOS", f"{results['satellite_metrics']['mean_los']:.1f}")
        with col3:
            st.metric("LOS %", f"{results['satellite_metrics']['mean_los_percentage']:.1f}%")
    
    with tab4:
        st.header("📈 Performance Analysis")
        
        # Performance comparison table
        st.subheader("Performance Comparison")
        
        comparison_data = {
            'Metric': [
                'RMS 3D Error (m)',
                'RMS Horizontal Error (m)',
                'RMS Vertical Error (m)',
                'Max Error (m)',
                '95th Percentile (m)',
                'Mean PDOP'
            ],
            'Standard GPS': [
                f"{results['standard_metrics']['rms_3d']:.2f}",
                f"{results['standard_metrics']['rms_horizontal']:.2f}",
                f"{results['standard_metrics']['rms_vertical']:.2f}",
                f"{results['standard_metrics']['max_3d']:.2f}",
                f"{results['standard_metrics']['percentile_95']:.2f}",
                f"{results['dop_standard']['mean_pdop']:.2f}"
            ],
            'Geometry-Aided GPS': [
                f"{results['mitigated_metrics']['rms_3d']:.2f}",
                f"{results['mitigated_metrics']['rms_horizontal']:.2f}",
                f"{results['mitigated_metrics']['rms_vertical']:.2f}",
                f"{results['mitigated_metrics']['max_3d']:.2f}",
                f"{results['mitigated_metrics']['percentile_95']:.2f}",
                f"{results['dop_mitigated']['mean_pdop']:.2f}"
            ],
            'Improvement': [
                f"{results['improvement_metrics']['rms_improvement_percent']:.1f}%",
                f"{(results['standard_metrics']['rms_horizontal'] - results['mitigated_metrics']['rms_horizontal']) / results['standard_metrics']['rms_horizontal'] * 100:.1f}%",
                f"{(results['standard_metrics']['rms_vertical'] - results['mitigated_metrics']['rms_vertical']) / results['standard_metrics']['rms_vertical'] * 100:.1f}%",
                f"{results['improvement_metrics']['max_improvement_percent']:.1f}%",
                f"{results['improvement_metrics']['p95_improvement_percent']:.1f}%",
                f"{(results['dop_standard']['mean_pdop'] - results['dop_mitigated']['mean_pdop']) / results['dop_standard']['mean_pdop'] * 100:.1f}%"
            ]
        }
        
        df_comparison = pd.DataFrame(comparison_data)
        st.dataframe(df_comparison, use_container_width=True)
        
        # Additional insights
        st.subheader("Key Findings")
        
        improvement_pct = results['improvement_metrics']['rms_improvement_percent']
        
        if improvement_pct > 50:
            st.success(f"🎯 Excellent improvement! Position accuracy improved by {improvement_pct:.1f}%")
        elif improvement_pct > 30:
            st.info(f"✅ Good improvement! Position accuracy improved by {improvement_pct:.1f}%")
        elif improvement_pct > 10:
            st.warning(f"⚠️ Moderate improvement: {improvement_pct:.1f}%")
        else:
            st.error(f"❌ Limited improvement: {improvement_pct:.1f}%")
        
        st.markdown(f"""
        - **LOS Satellite Availability**: {results['satellite_metrics']['mean_los_percentage']:.1f}% of satellites have line-of-sight
        - **NLOS Impact**: On average, {results['satellite_metrics']['mean_nlos']:.1f} satellites per epoch are blocked
        - **Standard GPS Error**: {results['standard_metrics']['rms_3d']:.2f}m RMS
        - **Mitigated GPS Error**: {results['mitigated_metrics']['rms_3d']:.2f}m RMS
        """)
    
    with tab5:
        st.header("📋 Detailed Metrics")
        
        # Standard GPS metrics
        st.subheader("Standard GPS (No Mitigation)")
        df_std = create_metrics_table(results['standard_metrics'])
        st.dataframe(df_std, use_container_width=True)
        
        # Mitigated GPS metrics
        st.subheader(f"Geometry-Aided GPS ({mitigation_method})")
        df_mit = create_metrics_table(results['mitigated_metrics'])
        st.dataframe(df_mit, use_container_width=True)
        
        # DOP metrics
        st.subheader("Dilution of Precision (DOP)")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Standard GPS**")
            df_dop_std = create_metrics_table(results['dop_standard'])
            st.dataframe(df_dop_std, use_container_width=True)
        
        with col2:
            st.write("**Geometry-Aided GPS**")
            df_dop_mit = create_metrics_table(results['dop_mitigated'])
            st.dataframe(df_dop_mit, use_container_width=True)

else:
    # Welcome screen
    st.info("👈 Configure simulation parameters in the sidebar and click **Run Simulation** to begin.")
    
    st.markdown("""
    ### About This Simulation
    
    This application simulates GPS positioning in urban environments where tall buildings cause multipath errors:
    
    1. **Multipath Error**: GPS signals bounce off buildings before reaching the receiver, causing positioning errors
    2. **3D Building Geometry**: Uses building models to detect which satellites have line-of-sight (LOS)
    3. **Mitigation Strategies**:
       - **NLOS Exclusion**: Remove satellites blocked by buildings
       - **Elevation Weighting**: Give more weight to satellites at higher elevation angles
       - **Combined Approach**: Use both NLOS exclusion and elevation weighting
    
    ### How to Use
    
    1. Adjust simulation parameters in the sidebar
    2. Choose a mitigation strategy
    3. Click "Run Simulation"
    4. Explore results in the tabs above
    
    ### Expected Results
    
    - **Urban canyon effect**: More errors when surrounded by tall buildings
    - **Accuracy improvement**: 30-70% error reduction with geometry-aided GPS
    - **LOS importance**: Position accuracy highly depends on number of LOS satellites
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p><strong>ESE 525 Project - Fall 2025</strong></p>
    <p>Anusuri Bhuvan Sai | Bandaru Hema Mounika</p>
</div>
""", unsafe_allow_html=True)
