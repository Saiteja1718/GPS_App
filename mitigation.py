"""
Multipath Mitigation Algorithms
Implements NLOS exclusion, elevation weighting, and Kalman filtering
"""

import numpy as np
from typing import Tuple, Optional
from gps_processing import GPSProcessor

class MultipathMitigation:
    """Implements various multipath mitigation strategies"""
    
    def __init__(self):
        """Initialize mitigation algorithms"""
        self.gps_processor = GPSProcessor()
    
    def nlos_exclusion(self,
                      pseudoranges: np.ndarray,
                      satellite_positions: np.ndarray,
                      is_los: np.ndarray,
                      initial_guess: Optional[np.ndarray] = None) -> Tuple[np.ndarray, bool, dict]:
        """
        NLOS Exclusion: Remove satellites without line-of-sight
        
        Args:
            pseudoranges: All pseudorange measurements
            satellite_positions: All satellite positions
            is_los: Boolean array indicating LOS satellites
            initial_guess: Initial position guess
            
        Returns:
            Tuple of (position, converged, info)
        """
        # Filter to only LOS satellites
        los_mask = is_los
        los_pseudoranges = pseudoranges[los_mask]
        los_sat_positions = satellite_positions[los_mask]
        
        num_los = np.sum(los_mask)
        
        if num_los < 4:
            # Not enough LOS satellites for position fix
            return np.zeros(4), False, {
                'method': 'NLOS Exclusion',
                'num_satellites_used': num_los,
                'num_satellites_excluded': np.sum(~los_mask),
                'error': 'Insufficient LOS satellites'
            }
        
        # Compute position using only LOS satellites
        position, converged, iterations = self.gps_processor.compute_position_least_squares(
            los_pseudoranges,
            los_sat_positions,
            initial_guess=initial_guess
        )
        
        info = {
            'method': 'NLOS Exclusion',
            'num_satellites_used': num_los,
            'num_satellites_excluded': np.sum(~los_mask),
            'iterations': iterations,
            'converged': converged
        }
        
        return position, converged, info
    
    def elevation_weighting(self,
                          pseudoranges: np.ndarray,
                          satellite_positions: np.ndarray,
                          receiver_position: np.ndarray,
                          satellite_elevations: np.ndarray,
                          elevation_cutoff: float = 10.0,
                          initial_guess: Optional[np.ndarray] = None) -> Tuple[np.ndarray, bool, dict]:
        """
        Elevation Weighting: Weight satellites by elevation angle
        Higher elevation satellites typically have better signal quality
        
        Args:
            pseudoranges: Pseudorange measurements
            satellite_positions: Satellite positions
            receiver_position: Receiver position (for reference)
            satellite_elevations: Elevation angles in degrees
            elevation_cutoff: Minimum elevation angle to use (degrees)
            initial_guess: Initial position guess
            
        Returns:
            Tuple of (position, converged, info)
        """
        # Apply elevation cutoff
        valid_mask = satellite_elevations >= elevation_cutoff
        
        if np.sum(valid_mask) < 4:
            return np.zeros(4), False, {
                'method': 'Elevation Weighting',
                'error': 'Insufficient satellites above elevation cutoff'
            }
        
        valid_pseudoranges = pseudoranges[valid_mask]
        valid_sat_positions = satellite_positions[valid_mask]
        valid_elevations = satellite_elevations[valid_mask]
        
        # Compute weights based on elevation angle
        # Common model: weight = 1 / sin^2(elevation)
        # Simplified: weight increases with elevation
        elevation_rad = np.deg2rad(valid_elevations)
        weights = np.sin(elevation_rad)**2  # Higher elevation = higher weight
        
        # Normalize weights
        weights = weights / np.sum(weights) * len(weights)
        
        # Compute position using weighted least squares
        position, converged, iterations = self.gps_processor.compute_position_weighted_least_squares(
            valid_pseudoranges,
            valid_sat_positions,
            weights,
            initial_guess=initial_guess
        )
        
        info = {
            'method': 'Elevation Weighting',
            'num_satellites_used': len(valid_pseudoranges),
            'elevation_cutoff': elevation_cutoff,
            'iterations': iterations,
            'converged': converged
        }
        
        return position, converged, info
    
    def combined_mitigation(self,
                          pseudoranges: np.ndarray,
                          satellite_positions: np.ndarray,
                          satellite_elevations: np.ndarray,
                          is_los: np.ndarray,
                          elevation_cutoff: float = 10.0,
                          initial_guess: Optional[np.ndarray] = None) -> Tuple[np.ndarray, bool, dict]:
        """
        Combined approach: NLOS exclusion + elevation weighting
        
        Args:
            pseudoranges: Pseudorange measurements
            satellite_positions: Satellite positions
            satellite_elevations: Elevation angles
            is_los: LOS indicators
            elevation_cutoff: Minimum elevation
            initial_guess: Initial position guess
            
        Returns:
            Tuple of (position, converged, info)
        """
        # First filter by LOS and elevation
        valid_mask = is_los & (satellite_elevations >= elevation_cutoff)
        
        if np.sum(valid_mask) < 4:
            return np.zeros(4), False, {
                'method': 'Combined (NLOS + Elevation)',
                'error': 'Insufficient valid satellites'
            }
        
        valid_pseudoranges = pseudoranges[valid_mask]
        valid_sat_positions = satellite_positions[valid_mask]
        valid_elevations = satellite_elevations[valid_mask]
        
        # Apply elevation weighting
        elevation_rad = np.deg2rad(valid_elevations)
        weights = np.sin(elevation_rad)**2
        weights = weights / np.sum(weights) * len(weights)
        
        position, converged, iterations = self.gps_processor.compute_position_weighted_least_squares(
            valid_pseudoranges,
            valid_sat_positions,
            weights,
            initial_guess=initial_guess
        )
        
        info = {
            'method': 'Combined (NLOS + Elevation)',
            'num_satellites_used': np.sum(valid_mask),
            'num_los_satellites': np.sum(is_los),
            'num_excluded': len(pseudoranges) - np.sum(valid_mask),
            'iterations': iterations,
            'converged': converged
        }
        
        return position, converged, info
    
    def standard_gps(self,
                    pseudoranges: np.ndarray,
                    satellite_positions: np.ndarray,
                    initial_guess: Optional[np.ndarray] = None) -> Tuple[np.ndarray, bool, dict]:
        """
        Standard GPS processing (no mitigation)
        Uses all satellites without filtering
        
        Args:
            pseudoranges: All pseudorange measurements
            satellite_positions: All satellite positions
            initial_guess: Initial position guess
            
        Returns:
            Tuple of (position, converged, info)
        """
        position, converged, iterations = self.gps_processor.compute_position_least_squares(
            pseudoranges,
            satellite_positions,
            initial_guess=initial_guess
        )
        
        info = {
            'method': 'Standard GPS (No Mitigation)',
            'num_satellites_used': len(pseudoranges),
            'iterations': iterations,
            'converged': converged
        }
        
        return position, converged, info


class KalmanFilter:
    """Simple Kalman filter for position smoothing"""
    
    def __init__(self, process_noise: float = 1.0, measurement_noise: float = 10.0):
        """
        Initialize Kalman filter
        
        Args:
            process_noise: Process noise covariance
            measurement_noise: Measurement noise covariance
        """
        # State: [x, y, z, vx, vy, vz, clock_bias, clock_drift]
        self.state = np.zeros(8)
        
        # State covariance matrix
        self.P = np.eye(8) * 100.0
        
        # Process noise
        self.Q = np.eye(8) * process_noise
        
        # Measurement noise
        self.R = np.eye(4) * measurement_noise
        
        # State transition matrix (constant velocity model)
        self.F = np.eye(8)
        
        # Measurement matrix
        self.H = np.zeros((4, 8))
        self.H[0, 0] = 1  # x
        self.H[1, 1] = 1  # y
        self.H[2, 2] = 1  # z
        self.H[3, 6] = 1  # clock bias
        
        self.initialized = False
    
    def update_dt(self, dt: float):
        """Update state transition matrix with time step"""
        self.F[0, 3] = dt  # x += vx * dt
        self.F[1, 4] = dt  # y += vy * dt
        self.F[2, 5] = dt  # z += vz * dt
        self.F[6, 7] = dt  # clock_bias += clock_drift * dt
    
    def predict(self, dt: float):
        """Prediction step"""
        self.update_dt(dt)
        
        # Predict state
        self.state = self.F @ self.state
        
        # Predict covariance
        self.P = self.F @ self.P @ self.F.T + self.Q
    
    def update(self, measurement: np.ndarray):
        """
        Update step
        
        Args:
            measurement: Measurement vector [x, y, z, clock_bias]
        """
        if not self.initialized:
            # Initialize state with first measurement
            self.state[0:3] = measurement[0:3]
            self.state[6] = measurement[3]
            self.initialized = True
            return
        
        # Innovation
        y = measurement - self.H @ self.state
        
        # Innovation covariance
        S = self.H @ self.P @ self.H.T + self.R
        
        # Kalman gain
        K = self.P @ self.H.T @ np.linalg.inv(S)
        
        # Update state
        self.state = self.state + K @ y
        
        # Update covariance
        self.P = (np.eye(8) - K @ self.H) @ self.P
    
    def get_position(self) -> np.ndarray:
        """Get current position estimate"""
        return self.state[[0, 1, 2, 6]]  # [x, y, z, clock_bias]
    
    def get_velocity(self) -> np.ndarray:
        """Get current velocity estimate"""
        return self.state[3:6]


def apply_kalman_smoothing(positions: np.ndarray,
                          dt: float = 1.0,
                          process_noise: float = 1.0,
                          measurement_noise: float = 10.0) -> np.ndarray:
    """
    Apply Kalman filtering to smooth position estimates
    
    Args:
        positions: Array of position estimates [N, 4] where each row is [x, y, z, clock_bias]
        dt: Time step between measurements
        process_noise: Process noise parameter
        measurement_noise: Measurement noise parameter
        
    Returns:
        Smoothed positions
    """
    kf = KalmanFilter(process_noise, measurement_noise)
    
    smoothed_positions = np.zeros_like(positions)
    
    for i, pos in enumerate(positions):
        if i > 0:
            kf.predict(dt)
        kf.update(pos)
        smoothed_positions[i] = kf.get_position()
    
    return smoothed_positions
