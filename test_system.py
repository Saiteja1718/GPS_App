"""
Test script to verify all modules work correctly
Run this before launching the Streamlit app
"""

import sys
import traceback

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import numpy as np
        print("✓ NumPy")
    except ImportError as e:
        print("✗ NumPy - FAILED")
        print(f"  Error: {e}")
        return False
    
    try:
        import pandas as pd
        print("✓ Pandas")
    except ImportError as e:
        print("✗ Pandas - FAILED")
        print(f"  Error: {e}")
        return False
    
    try:
        import matplotlib.pyplot as plt
        print("✓ Matplotlib")
    except ImportError as e:
        print("✗ Matplotlib - FAILED")
        print(f"  Error: {e}")
        return False
    
    try:
        import streamlit as st
        print("✓ Streamlit")
    except ImportError as e:
        print("✗ Streamlit - FAILED")
        print(f"  Error: {e}")
        return False
    
    try:
        import plotly.graph_objects as go
        print("✓ Plotly")
    except ImportError as e:
        print("✗ Plotly - FAILED")
        print(f"  Error: {e}")
        return False
    
    try:
        from scipy import linalg
        print("✓ SciPy")
    except ImportError as e:
        print("✗ SciPy - FAILED")
        print(f"  Error: {e}")
        return False
    
    return True

def test_modules():
    """Test if all project modules load correctly"""
    print("\nTesting project modules...")
    
    try:
        from satellite_simulation import SatelliteSimulation
        print("✓ satellite_simulation")
    except Exception as e:
        print("✗ satellite_simulation - FAILED")
        print(f"  Error: {e}")
        traceback.print_exc()
        return False
    
    try:
        from building_geometry import CityEnvironment
        print("✓ building_geometry")
    except Exception as e:
        print("✗ building_geometry - FAILED")
        print(f"  Error: {e}")
        traceback.print_exc()
        return False
    
    try:
        from gps_processing import GPSProcessor
        print("✓ gps_processing")
    except Exception as e:
        print("✗ gps_processing - FAILED")
        print(f"  Error: {e}")
        traceback.print_exc()
        return False
    
    try:
        from mitigation import MultipathMitigation
        print("✓ mitigation")
    except Exception as e:
        print("✗ mitigation - FAILED")
        print(f"  Error: {e}")
        traceback.print_exc()
        return False
    
    try:
        from metrics import PerformanceMetrics
        print("✓ metrics")
    except Exception as e:
        print("✗ metrics - FAILED")
        print(f"  Error: {e}")
        traceback.print_exc()
        return False
    
    try:
        from visualization import plot_satellite_skyplot
        print("✓ visualization")
    except Exception as e:
        print("✗ visualization - FAILED")
        print(f"  Error: {e}")
        traceback.print_exc()
        return False
    
    return True

def test_basic_functionality():
    """Test basic simulation functionality"""
    print("\nTesting basic functionality...")
    
    try:
        import numpy as np
        from satellite_simulation import SatelliteSimulation, generate_receiver_path
        from building_geometry import CityEnvironment
        
        # Test satellite simulation
        sat_sim = SatelliteSimulation(num_satellites=8, seed=42)
        az_el = sat_sim.generate_satellite_positions()
        assert az_el.shape == (8, 2), "Satellite position shape incorrect"
        print("✓ Satellite generation")
        
        # Test building generation
        city = CityEnvironment(grid_size=500, seed=42)
        city.generate_random_buildings(num_buildings=10)
        assert len(city.buildings) == 10, "Building count incorrect"
        print("✓ Building generation")
        
        # Test receiver path
        path = generate_receiver_path(num_points=20, grid_size=500, seed=42)
        assert path.shape == (20, 3), "Receiver path shape incorrect"
        print("✓ Receiver path generation")
        
        # Test LOS detection
        sat_vectors = sat_sim.calculate_satellite_vectors(az_el)
        is_los = city.check_all_satellites(path[0], sat_vectors)
        assert len(is_los) == 8, "LOS detection output incorrect"
        print("✓ LOS detection")
        
        return True
        
    except Exception as e:
        print("✗ Basic functionality test - FAILED")
        print(f"  Error: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("GPS Multipath Mitigation - System Test")
    print("=" * 60)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import test failed. Please install missing dependencies:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    
    # Test modules
    if not test_modules():
        print("\n❌ Module test failed. Check error messages above.")
        sys.exit(1)
    
    # Test functionality
    if not test_basic_functionality():
        print("\n❌ Functionality test failed. Check error messages above.")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ All tests passed! System is ready.")
    print("=" * 60)
    print("\nTo launch the application, run:")
    print("   streamlit run app.py")
    print()

if __name__ == "__main__":
    main()
