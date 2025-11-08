"""
GPS Signal Processing Module
Implements pseudorange calculation and position estimation using least squares
"""

import numpy as np
from typing import Tuple, Optional

class GPSProcessor:
    """GPS signal processing and position estimation"""
    
    def __init__(self):
        """Initialize GPS processor"""
        self.speed_of_light = 299792458.0  # m/s
        
    def compute_position_least_squares(self,
                                      pseudoranges: np.ndarray,
                                      satellite_positions: np.ndarray,
                                      initial_guess: Optional[np.ndarray] = None,
                                      max_iterations: int = 10,
                                      tolerance: float = 1e-4) -> Tuple[np.ndarray, bool, int]:
        """
        Compute receiver position using least squares estimation
        
        Args:
            pseudoranges: Array of pseudorange measurements (meters)
            satellite_positions: Array of satellite positions in ENU [x, y, z]
            initial_guess: Initial position guess [x, y, z, clock_bias]
            max_iterations: Maximum number of iterations
            tolerance: Convergence tolerance
            
        Returns:
            Tuple of (position, converged, iterations)
            position: Estimated position [x, y, z, clock_bias]
            converged: Whether the algorithm converged
            iterations: Number of iterations used
        """
        num_satellites = len(pseudoranges)
        
        if num_satellites < 4:
            # Need at least 4 satellites for 3D position + clock bias
            return np.zeros(4), False, 0
        
        # Initial guess (if not provided)
        if initial_guess is None:
            x = np.array([0.0, 0.0, 0.0, 0.0])  # [x, y, z, clock_bias]
        else:
            x = initial_guess.copy()
        
        for iteration in range(max_iterations):
            # Compute geometric ranges from current position estimate
            ranges = np.linalg.norm(satellite_positions - x[:3], axis=1)
            
            # Compute residuals (observed - predicted)
            residuals = pseudoranges - (ranges + x[3])
            
            # Construct geometry matrix (Jacobian)
            H = np.zeros((num_satellites, 4))
            for i in range(num_satellites):
                if ranges[i] > 0:
                    # Partial derivatives with respect to x, y, z
                    H[i, :3] = -(satellite_positions[i] - x[:3]) / ranges[i]
                    # Partial derivative with respect to clock bias
                    H[i, 3] = -1.0
            
            # Weighted least squares solution
            # For now, use equal weights (can be modified for elevation weighting)
            try:
                # Solve normal equations: (H^T H) delta_x = H^T residuals
                delta_x = np.linalg.lstsq(H, residuals, rcond=None)[0]
            except np.linalg.LinAlgError:
                # Singular matrix - not enough diversity in satellite geometry
                return x, False, iteration
            
            # Update position estimate
            x = x + delta_x
            
            # Check convergence
            if np.linalg.norm(delta_x) < tolerance:
                return x, True, iteration + 1
        
        # Did not converge within max iterations
        return x, False, max_iterations
    
    def compute_position_weighted_least_squares(self,
                                               pseudoranges: np.ndarray,
                                               satellite_positions: np.ndarray,
                                               weights: np.ndarray,
                                               initial_guess: Optional[np.ndarray] = None,
                                               max_iterations: int = 10,
                                               tolerance: float = 1e-4) -> Tuple[np.ndarray, bool, int]:
        """
        Compute position using weighted least squares (for elevation weighting)
        
        Args:
            pseudoranges: Array of pseudorange measurements
            satellite_positions: Array of satellite positions
            weights: Weight for each satellite measurement
            initial_guess: Initial position guess
            max_iterations: Maximum iterations
            tolerance: Convergence tolerance
            
        Returns:
            Tuple of (position, converged, iterations)
        """
        num_satellites = len(pseudoranges)
        
        if num_satellites < 4:
            return np.zeros(4), False, 0
        
        # Weight matrix
        W = np.diag(weights)
        
        if initial_guess is None:
            x = np.array([0.0, 0.0, 0.0, 0.0])
        else:
            x = initial_guess.copy()
        
        for iteration in range(max_iterations):
            ranges = np.linalg.norm(satellite_positions - x[:3], axis=1)
            residuals = pseudoranges - (ranges + x[3])
            
            H = np.zeros((num_satellites, 4))
            for i in range(num_satellites):
                if ranges[i] > 0:
                    H[i, :3] = -(satellite_positions[i] - x[:3]) / ranges[i]
                    H[i, 3] = -1.0
            
            try:
                # Weighted least squares: (H^T W H)^-1 H^T W residuals
                HtW = H.T @ W
                delta_x = np.linalg.solve(HtW @ H, HtW @ residuals)
            except np.linalg.LinAlgError:
                return x, False, iteration
            
            x = x + delta_x
            
            if np.linalg.norm(delta_x) < tolerance:
                return x, True, iteration + 1
        
        return x, False, max_iterations
    
    def generate_satellite_positions_from_vectors(self,
                                                 receiver_position: np.ndarray,
                                                 satellite_vectors: np.ndarray,
                                                 distance: float = 20200e3) -> np.ndarray:
        """
        Generate satellite positions in ENU coordinates
        
        Args:
            receiver_position: Receiver position [x, y, z]
            satellite_vectors: Unit vectors pointing to satellites
            distance: Distance to satellites (meters)
            
        Returns:
            Satellite positions in same coordinate frame as receiver
        """
        # Satellites are at fixed distance in direction of unit vectors
        satellite_positions = receiver_position + satellite_vectors * distance
        return satellite_positions
    
    def compute_DOP(self, satellite_positions: np.ndarray, 
                   receiver_position: np.ndarray) -> dict:
        """
        Compute Dilution of Precision (DOP) values
        
        Args:
            satellite_positions: Satellite positions
            receiver_position: Receiver position [x, y, z]
            
        Returns:
            Dictionary containing GDOP, PDOP, HDOP, VDOP, TDOP
        """
        num_satellites = len(satellite_positions)
        
        if num_satellites < 4:
            return {
                'GDOP': float('inf'),
                'PDOP': float('inf'),
                'HDOP': float('inf'),
                'VDOP': float('inf'),
                'TDOP': float('inf')
            }
        
        # Construct geometry matrix
        H = np.zeros((num_satellites, 4))
        for i in range(num_satellites):
            diff = satellite_positions[i] - receiver_position
            range_val = np.linalg.norm(diff)
            if range_val > 0:
                H[i, :3] = -diff / range_val
                H[i, 3] = -1.0
        
        try:
            # Covariance matrix
            Q = np.linalg.inv(H.T @ H)
            
            # DOP values
            GDOP = np.sqrt(np.trace(Q))
            PDOP = np.sqrt(Q[0, 0] + Q[1, 1] + Q[2, 2])
            HDOP = np.sqrt(Q[0, 0] + Q[1, 1])
            VDOP = np.sqrt(Q[2, 2])
            TDOP = np.sqrt(Q[3, 3])
            
            return {
                'GDOP': GDOP,
                'PDOP': PDOP,
                'HDOP': HDOP,
                'VDOP': VDOP,
                'TDOP': TDOP
            }
        except np.linalg.LinAlgError:
            return {
                'GDOP': float('inf'),
                'PDOP': float('inf'),
                'HDOP': float('inf'),
                'VDOP': float('inf'),
                'TDOP': float('inf')
            }
    
    def add_receiver_clock_bias(self, 
                               pseudoranges: np.ndarray,
                               clock_bias: float = None) -> np.ndarray:
        """
        Add receiver clock bias to all pseudoranges
        
        Args:
            pseudoranges: True pseudoranges
            clock_bias: Clock bias in meters (if None, generate random)
            
        Returns:
            Pseudoranges with clock bias added
        """
        if clock_bias is None:
            # Typical GPS receiver clock bias: equivalent to ~1ms time error
            clock_bias = np.random.normal(0, 300)  # meters
        
        return pseudoranges + clock_bias
    
    def calculate_residuals(self,
                          estimated_position: np.ndarray,
                          true_position: np.ndarray,
                          pseudoranges: np.ndarray,
                          satellite_positions: np.ndarray) -> dict:
        """
        Calculate various residuals and errors
        
        Args:
            estimated_position: Estimated position [x, y, z, clock_bias]
            true_position: True receiver position [x, y, z]
            pseudoranges: Measured pseudoranges
            satellite_positions: Satellite positions
            
        Returns:
            Dictionary with position error, pseudorange residuals, etc.
        """
        # Position error
        pos_error = np.linalg.norm(estimated_position[:3] - true_position)
        
        # Component errors
        error_x = estimated_position[0] - true_position[0]
        error_y = estimated_position[1] - true_position[1]
        error_z = estimated_position[2] - true_position[2]
        
        # Horizontal error
        horizontal_error = np.sqrt(error_x**2 + error_y**2)
        
        # Vertical error
        vertical_error = abs(error_z)
        
        # Pseudorange residuals
        ranges = np.linalg.norm(satellite_positions - estimated_position[:3], axis=1)
        predicted_pseudoranges = ranges + estimated_position[3]
        pseudorange_residuals = pseudoranges - predicted_pseudoranges
        
        return {
            'position_error': pos_error,
            'horizontal_error': horizontal_error,
            'vertical_error': vertical_error,
            'error_x': error_x,
            'error_y': error_y,
            'error_z': error_z,
            'pseudorange_residuals': pseudorange_residuals,
            'rms_residual': np.sqrt(np.mean(pseudorange_residuals**2))
        }


def simple_trilateration_2d(pseudoranges: np.ndarray,
                           satellite_positions_2d: np.ndarray) -> np.ndarray:
    """
    Simple 2D trilateration for visualization purposes
    
    Args:
        pseudoranges: Pseudorange measurements
        satellite_positions_2d: 2D satellite positions [x, y]
        
    Returns:
        Estimated 2D position [x, y]
    """
    if len(pseudoranges) < 3:
        return np.array([0.0, 0.0])
    
    # Use first 3 satellites for simple trilateration
    # This is a simplified version - real GPS uses least squares with 4+ satellites
    
    x1, y1 = satellite_positions_2d[0]
    x2, y2 = satellite_positions_2d[1]
    x3, y3 = satellite_positions_2d[2]
    
    r1, r2, r3 = pseudoranges[0], pseudoranges[1], pseudoranges[2]
    
    # Solve using algebraic method (simplified)
    A = 2 * (x2 - x1)
    B = 2 * (y2 - y1)
    C = r1**2 - r2**2 - x1**2 + x2**2 - y1**2 + y2**2
    
    D = 2 * (x3 - x2)
    E = 2 * (y3 - y2)
    F = r2**2 - r3**2 - x2**2 + x3**2 - y2**2 + y3**2
    
    denominator = A * E - B * D
    if abs(denominator) < 1e-10:
        return np.array([0.0, 0.0])
    
    x = (C * E - F * B) / denominator
    y = (C * D - A * F) / -denominator
    
    return np.array([x, y])
