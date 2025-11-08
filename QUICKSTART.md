# Quick Start Guide

## Installation Steps

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   streamlit run app.py
   ```

3. **Access the Application**
   - The app will open automatically in your default browser
   - If not, navigate to: `http://localhost:8501`

## Using the Simulation

### Step 1: Configure Parameters
In the sidebar, adjust:
- **Number of Satellites**: 8-16 satellites (12 recommended)
- **Number of Buildings**: 10-40 buildings (20 recommended)
- **City Grid Size**: Size of the simulation area
- **Building Layout**: Random or Grid pattern
- **Signal Parameters**: Noise levels and multipath bias

### Step 2: Select Mitigation Strategy
Choose from:
- **NLOS Exclusion**: Removes satellites without line-of-sight
- **Elevation Weighting**: Weights satellites by elevation angle
- **Combined**: Uses both NLOS exclusion and elevation weighting
- **Standard GPS**: No mitigation (baseline comparison)

### Step 3: Run Simulation
Click the "🚀 Run Simulation" button

### Step 4: Analyze Results
Explore the tabs:
- **Summary**: Key metrics and error comparison charts
- **City Map**: 2D and 3D visualization of the urban environment
- **Satellites**: Sky plot and availability statistics
- **Performance**: Detailed performance comparison
- **Detailed Metrics**: Complete numerical results

## Expected Performance

With typical urban settings:
- **Standard GPS Error**: 30-80 meters RMS
- **Mitigated GPS Error**: 10-30 meters RMS
- **Improvement**: 40-70% error reduction

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Make sure all dependencies are installed
   - Run: `pip install -r requirements.txt`

2. **Port Already in Use**
   - Use a different port: `streamlit run app.py --server.port 8502`

3. **Slow Performance**
   - Reduce number of path points
   - Reduce number of buildings
   - Simplify city layout

## Project Structure

```
GPS_Project/
├── app.py                     # Main Streamlit application
├── satellite_simulation.py    # Satellite generation and signals
├── building_geometry.py       # 3D buildings and LOS detection
├── gps_processing.py          # Position estimation algorithms
├── mitigation.py              # Multipath mitigation strategies
├── metrics.py                 # Performance evaluation
├── visualization.py           # Plotting functions
├── requirements.txt           # Python dependencies
└── README.md                  # Project documentation
```

## Key Features

✅ Real-time 3D city environment simulation  
✅ Procedural building generation  
✅ Ray-casting for LOS/NLOS detection  
✅ Multiple mitigation algorithms  
✅ Kalman filter smoothing (optional)  
✅ Comprehensive performance metrics  
✅ Interactive visualizations  
✅ DOP calculations  
✅ Error distribution analysis

## For Your Paper

When writing your paper, you can export:
- Screenshots of visualizations (right-click plots)
- Performance metrics from the "Detailed Metrics" tab
- Comparison tables from the "Performance" tab

## Tips for Best Results

1. **Start with defaults**: Run with default parameters first
2. **Compare methods**: Try different mitigation strategies
3. **Vary environments**: Test with different building densities
4. **Study trends**: Observe how LOS percentage affects accuracy
5. **Dense urban**: More buildings = more multipath = larger improvement from mitigation

## Contact

For questions or issues:
- Students: Anusuri Bhuvan Sai, Bandaru Hema Mounika
- Course: ESE 525 - Fall 2025
