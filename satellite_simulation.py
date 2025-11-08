"""
Satellite Simulation Module
Generates satellite positions, azimuth/elevation angles, and signal properties
"""

import numpy as np
from typing import List, Dict, Tuple

class SatelliteSimulation:
    """Simulates GPS satellite constellation"""
    
    def __init__(self, num_satellites: int = 12, seed: int = None):
        """
        Initialize satellite simulation
        
        Args:
            num_satellites: Number of satellites to simulate (8-12 typical)
            seed: Random seed for reproducibility
        """
        self.num_satellites = num_satellites
        if seed is not None:
            np.random.seed(seed)
        
        # GPS satellites orbit at approximately 20,200 km altitude
        self.satellite_altitude = 20200e3  # meters
        self.earth_radius = 6371e3  # meters
        
    def generate_satellite_positions(self, time_offset: float = 0) -> np.ndarray:
        """
        Generate satellite positions in sky
        
        Args:
            time_offset: Time offset in seconds for satellite movement simulation
            
        Returns:
            Array of shape (num_satellites, 2) containing [azimuth, elevation] in degrees
        """
        # Generate random but realistic satellite positions
        # Azimuth: 0-360 degrees (uniformly distributed)
        # Elevation: 5-85 degrees (satellites below 5° typically not used)
        
        azimuths = np.random.uniform(0, 360, self.num_satellites)
        
        # Elevation distribution: more satellites at higher elevations (better geometry)
        # Use a weighted distribution that favors higher elevations
        elevations = np.random.beta(2, 2, self.num_satellites) * 80 + 5  # 5-85 degrees
        
        # Add time-based movement (satellites move slowly across sky)
        if time_offset > 0:
            # Satellites move approximately 0.5 degrees per minute
            azimuth_shift = (time_offset / 60.0) * 0.5
            azimuths = (azimuths + azimuth_shift) % 360
        
        return np.column_stack([azimuths, elevations])
    
    def calculate_satellite_vectors(self, az_el_positions: np.ndarray) -> np.ndarray:
        """
        Convert azimuth/elevation to unit vectors pointing to satellites
        
        Args:
            az_el_positions: Array of [azimuth, elevation] pairs in degrees
            
        Returns:
            Array of shape (num_satellites, 3) containing unit vectors in ENU coordinates
        """
        azimuths = np.deg2rad(az_el_positions[:, 0])
        elevations = np.deg2rad(az_el_positions[:, 1])
        
        # Convert to East-North-Up (ENU) coordinate system
        # East component
        e = np.cos(elevations) * np.sin(azimuths)
        # North component
        n = np.cos(elevations) * np.cos(azimuths)
        # Up component
        u = np.sin(elevations)
        
        return np.column_stack([e, n, u])
    
    def calculate_geometric_ranges(self, 
                                   receiver_position: np.ndarray,
                                   satellite_vectors: np.ndarray) -> np.ndarray:
        """
        Calculate true geometric ranges from receiver to satellites
        
        Args:
            receiver_position: Receiver position [x, y, z] in meters
            satellite_vectors: Unit vectors pointing to satellites
            
        Returns:
            Array of geometric ranges in meters
        """
        # For simplification, we use a flat earth model with satellites at fixed altitude
        # In reality, this would involve full ECEF coordinate transformations
        
        # Calculate ranges based on satellite elevation angle and altitude
        elevations = np.arcsin(satellite_vectors[:, 2])
        
        # Range = altitude / sin(elevation)
        ranges = self.satellite_altitude / np.sin(elevations)
        
        return ranges
    
    def generate_pseudoranges(self,
                             true_ranges: np.ndarray,
                             is_los: np.ndarray,
                             los_noise_std: float = 3.0,
                             nlos_bias_mean: float = 50.0,
                             nlos_bias_std: float = 20.0) -> np.ndarray:
        """
        Generate pseudorange measurements with noise and multipath errors
        
        Args:
            true_ranges: True geometric ranges in meters
            is_los: Boolean array indicating line-of-sight satellites
            los_noise_std: Standard deviation of LOS measurement noise (meters)
            nlos_bias_mean: Mean bias for NLOS measurements (meters)
            nlos_bias_std: Standard deviation of NLOS bias (meters)
            
        Returns:
            Pseudorange measurements in meters
        """
        pseudoranges = true_ranges.copy()
        
        # Add Gaussian noise to all measurements
        noise = np.random.normal(0, los_noise_std, len(true_ranges))
        pseudoranges += noise
        
        # Add additional bias to NLOS measurements (multipath error)
        nlos_bias = np.random.normal(nlos_bias_mean, nlos_bias_std, len(true_ranges))
        pseudoranges[~is_los] += nlos_bias[~is_los]
        
        return pseudoranges
    
    def get_satellite_info(self, az_el_positions: np.ndarray) -> List[Dict]:
        """
        Get comprehensive satellite information
        
        Args:
            az_el_positions: Array of [azimuth, elevation] pairs
            
        Returns:
            List of dictionaries containing satellite information
        """
        satellite_vectors = self.calculate_satellite_vectors(az_el_positions)
        
        info = []
        for i in range(len(az_el_positions)):
            info.append({
                'id': i + 1,
                'azimuth': az_el_positions[i, 0],
                'elevation': az_el_positions[i, 1],
                'vector': satellite_vectors[i],
                'prn': i + 1  # Pseudo-random noise code (satellite identifier)
            })
        
        return info


def generate_receiver_path(num_points: int = 50, 
                          grid_size: float = 500.0,
                          seed: int = None) -> np.ndarray:
    """
    Generate a receiver path through urban environment
    
    Args:
        num_points: Number of points in the path
        grid_size: Size of the area in meters
        seed: Random seed for reproducibility
        
    Returns:
        Array of shape (num_points, 3) containing [x, y, z] positions
    """
    if seed is not None:
        np.random.seed(seed)
    
    # Generate a smooth path using cubic interpolation
    # Start and end points
    waypoints = np.array([
        [0, 0, 0],
        [grid_size * 0.3, grid_size * 0.4, 0],
        [grid_size * 0.6, grid_size * 0.3, 0],
        [grid_size * 0.8, grid_size * 0.7, 0],
        [grid_size * 0.9, grid_size * 0.9, 0]
    ])
    
    # Interpolate between waypoints
    t_waypoints = np.linspace(0, 1, len(waypoints))
    t_path = np.linspace(0, 1, num_points)
    
    path = np.zeros((num_points, 3))
    for dim in range(2):  # Only interpolate x and y
        path[:, dim] = np.interp(t_path, t_waypoints, waypoints[:, dim])
    
    # Receiver is at ground level (z = 0)
    path[:, 2] = 1.5  # Typical handheld device height
    
    return path
