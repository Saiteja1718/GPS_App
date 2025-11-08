# GPS Multipath Error Mitigation Using 3D Building Geometry

**Students:** Anusuri Bhuvan Sai and Bandaru Hema Mounika  
**Course:** ESE 525 - Fall 2025

## Project Overview
This project simulates GPS multipath errors in urban environments and demonstrates mitigation techniques using 3D building geometry to detect and filter non-line-of-sight (NLOS) signals.

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Running the Application

Launch the Streamlit app:
```bash
streamlit run app.py
```

## Project Structure

- `app.py` - Main Streamlit UI application
- `satellite_simulation.py` - Satellite position and signal generation
- `building_geometry.py` - 3D building generation and LOS/NLOS detection
- `gps_processing.py` - GPS signal processing and position estimation
- `mitigation.py` - Multipath mitigation algorithms
- `metrics.py` - Performance evaluation metrics
- `visualization.py` - Plotting and visualization utilities

## Features

- Interactive 3D city environment simulation
- Real-time satellite visibility and LOS/NLOS detection
- Multiple mitigation strategies (NLOS exclusion, elevation weighting, Kalman filtering)
- Performance comparison with standard GPS
- Visual analytics and error metrics
