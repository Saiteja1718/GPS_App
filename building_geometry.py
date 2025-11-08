"""
3D Building Geometry Module
Generates procedural buildings and performs LOS/NLOS detection
"""

import numpy as np
from typing import List, Dict, Tuple, Optional

class Building:
    """Represents a 3D building"""
    
    def __init__(self, x: float, y: float, width: float, depth: float, height: float):
        """
        Initialize a building
        
        Args:
            x, y: Bottom-left corner coordinates (meters)
            width: Building width in meters (East-West)
            depth: Building depth in meters (North-South)
            height: Building height in meters
        """
        self.x = x
        self.y = y
        self.width = width
        self.depth = depth
        self.height = height
        
        # Calculate building bounds
        self.x_min = x
        self.x_max = x + width
        self.y_min = y
        self.y_max = y + depth
        self.z_min = 0
        self.z_max = height
        
    def contains_point_2d(self, x: float, y: float) -> bool:
        """Check if a 2D point is inside building footprint"""
        return (self.x_min <= x <= self.x_max and 
                self.y_min <= y <= self.y_max)
    
    def get_corners(self) -> np.ndarray:
        """Get 8 corners of the building"""
        corners = np.array([
            [self.x_min, self.y_min, self.z_min],
            [self.x_max, self.y_min, self.z_min],
            [self.x_max, self.y_max, self.z_min],
            [self.x_min, self.y_max, self.z_min],
            [self.x_min, self.y_min, self.z_max],
            [self.x_max, self.y_min, self.z_max],
            [self.x_max, self.y_max, self.z_max],
            [self.x_min, self.y_max, self.z_max],
        ])
        return corners


class CityEnvironment:
    """Generates and manages 3D city environment"""
    
    def __init__(self, grid_size: float = 500.0, seed: int = None):
        """
        Initialize city environment
        
        Args:
            grid_size: Size of the city grid in meters
            seed: Random seed for reproducibility
        """
        self.grid_size = grid_size
        self.buildings: List[Building] = []
        
        if seed is not None:
            np.random.seed(seed)
    
    def generate_random_buildings(self, 
                                 num_buildings: int = 20,
                                 min_height: float = 20.0,
                                 max_height: float = 150.0,
                                 min_size: float = 30.0,
                                 max_size: float = 80.0) -> None:
        """
        Generate random buildings in the city
        
        Args:
            num_buildings: Number of buildings to generate
            min_height: Minimum building height in meters
            max_height: Maximum building height in meters
            min_size: Minimum building footprint size in meters
            max_size: Maximum building footprint size in meters
        """
        self.buildings = []
        
        for _ in range(num_buildings):
            # Random position (leave some margin from edges)
            margin = max_size
            x = np.random.uniform(margin, self.grid_size - margin - max_size)
            y = np.random.uniform(margin, self.grid_size - margin - max_size)
            
            # Random size
            width = np.random.uniform(min_size, max_size)
            depth = np.random.uniform(min_size, max_size)
            
            # Random height (taller buildings are less common)
            # Use exponential distribution for more realistic city skyline
            height = np.random.exponential(scale=40) + min_height
            height = np.clip(height, min_height, max_height)
            
            building = Building(x, y, width, depth, height)
            self.buildings.append(building)
    
    def generate_grid_buildings(self,
                               blocks_x: int = 4,
                               blocks_y: int = 4,
                               block_size: float = 80.0,
                               street_width: float = 30.0,
                               min_height: float = 30.0,
                               max_height: float = 120.0) -> None:
        """
        Generate buildings in a grid pattern (more realistic urban layout)
        
        Args:
            blocks_x: Number of blocks in x direction
            blocks_y: Number of blocks in y direction
            block_size: Size of each building block
            street_width: Width of streets between buildings
            min_height: Minimum building height
            max_height: Maximum building height
        """
        self.buildings = []
        
        block_spacing = block_size + street_width
        
        for i in range(blocks_x):
            for j in range(blocks_y):
                x = i * block_spacing + street_width
                y = j * block_spacing + street_width
                
                # Random height for each building
                height = np.random.uniform(min_height, max_height)
                
                # Add some size variation (±20%)
                width = block_size * np.random.uniform(0.8, 1.0)
                depth = block_size * np.random.uniform(0.8, 1.0)
                
                building = Building(x, y, width, depth, height)
                self.buildings.append(building)
    
    def check_line_of_sight(self,
                           receiver_pos: np.ndarray,
                           satellite_vector: np.ndarray,
                           max_distance: float = 30000.0) -> Tuple[bool, Optional[float]]:
        """
        Check if there is line-of-sight between receiver and satellite
        
        Args:
            receiver_pos: Receiver position [x, y, z] in meters
            satellite_vector: Unit vector pointing to satellite [e, n, u]
            max_distance: Maximum distance to check along ray
            
        Returns:
            Tuple of (is_los, obstruction_distance)
            is_los: True if line-of-sight exists
            obstruction_distance: Distance to obstruction if blocked, None otherwise
        """
        # Ray-casting algorithm: check if ray from receiver to satellite intersects any building
        
        rx, ry, rz = receiver_pos
        
        # Check each building for intersection
        for building in self.buildings:
            # Quick rejection: skip if receiver is inside building footprint
            if building.contains_point_2d(rx, ry):
                continue
            
            # Check if ray intersects building's bounding box
            hit, distance = self._ray_box_intersection(
                receiver_pos, satellite_vector, building, max_distance
            )
            
            if hit and distance > 0:
                # Signal is blocked by this building
                return False, distance
        
        # No obstruction found
        return True, None
    
    def _ray_box_intersection(self,
                             origin: np.ndarray,
                             direction: np.ndarray,
                             building: Building,
                             max_distance: float) -> Tuple[bool, float]:
        """
        Check if ray intersects axis-aligned bounding box (AABB)
        
        Uses the slab method for ray-AABB intersection
        
        Args:
            origin: Ray origin [x, y, z]
            direction: Ray direction (unit vector)
            building: Building to check
            max_distance: Maximum ray distance
            
        Returns:
            Tuple of (hit, distance)
        """
        # Avoid division by zero
        direction = direction.copy()
        direction[np.abs(direction) < 1e-10] = 1e-10
        
        # Calculate intersection distances for each axis
        t_min = (building.x_min - origin[0]) / direction[0]
        t_max = (building.x_max - origin[0]) / direction[0]
        if t_min > t_max:
            t_min, t_max = t_max, t_min
        
        ty_min = (building.y_min - origin[1]) / direction[1]
        ty_max = (building.y_max - origin[1]) / direction[1]
        if ty_min > ty_max:
            ty_min, ty_max = ty_max, ty_min
        
        # Check if ray misses box
        if (t_min > ty_max) or (ty_min > t_max):
            return False, -1
        
        # Update t_min and t_max
        t_min = max(t_min, ty_min)
        t_max = min(t_max, ty_max)
        
        tz_min = (building.z_min - origin[2]) / direction[2]
        tz_max = (building.z_max - origin[2]) / direction[2]
        if tz_min > tz_max:
            tz_min, tz_max = tz_max, tz_min
        
        # Check if ray misses box
        if (t_min > tz_max) or (tz_min > t_max):
            return False, -1
        
        # Update t_min and t_max
        t_min = max(t_min, tz_min)
        t_max = min(t_max, tz_max)
        
        # Check if intersection is within valid range
        if t_min < 0 or t_min > max_distance:
            return False, -1
        
        return True, t_min
    
    def check_all_satellites(self,
                            receiver_pos: np.ndarray,
                            satellite_vectors: np.ndarray) -> np.ndarray:
        """
        Check LOS for all satellites at once
        
        Args:
            receiver_pos: Receiver position [x, y, z]
            satellite_vectors: Array of satellite unit vectors
            
        Returns:
            Boolean array indicating LOS for each satellite
        """
        num_satellites = len(satellite_vectors)
        is_los = np.ones(num_satellites, dtype=bool)
        
        for i, sat_vec in enumerate(satellite_vectors):
            is_los[i], _ = self.check_line_of_sight(receiver_pos, sat_vec)
        
        return is_los
    
    def get_building_data(self) -> List[Dict]:
        """
        Get building data for visualization
        
        Returns:
            List of dictionaries containing building information
        """
        data = []
        for i, building in enumerate(self.buildings):
            data.append({
                'id': i,
                'x': building.x,
                'y': building.y,
                'width': building.width,
                'depth': building.depth,
                'height': building.height,
                'x_center': building.x + building.width / 2,
                'y_center': building.y + building.depth / 2
            })
        return data
    
    def estimate_multipath_delay(self,
                                receiver_pos: np.ndarray,
                                satellite_vector: np.ndarray,
                                is_los: bool) -> float:
        """
        Estimate additional multipath delay for NLOS signals
        
        Args:
            receiver_pos: Receiver position
            satellite_vector: Satellite direction vector
            is_los: Whether signal has line-of-sight
            
        Returns:
            Estimated additional delay in meters
        """
        if is_los:
            return 0.0
        
        # Find nearest building that could cause reflection
        min_distance = float('inf')
        
        for building in self.buildings:
            # Simple heuristic: distance to building center
            bx = building.x + building.width / 2
            by = building.y + building.depth / 2
            bz = building.height / 2
            
            distance = np.sqrt((receiver_pos[0] - bx)**2 + 
                             (receiver_pos[1] - by)**2)
            
            if distance < min_distance:
                min_distance = distance
        
        # Multipath delay roughly proportional to distance to reflector
        # Typical values: 10-100 meters additional path length
        base_delay = 30.0
        distance_factor = min_distance / 100.0
        
        return base_delay * (1 + distance_factor)
