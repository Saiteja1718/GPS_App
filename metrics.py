"""
Performance Metrics Module
Calculate RMS error, PDOP, accuracy statistics, and other performance metrics
"""

import numpy as np
from typing import List, Dict, Tuple
from gps_processing import GPSProcessor

class PerformanceMetrics:
    """Calculate and track GPS performance metrics"""
    
    def __init__(self):
        """Initialize performance metrics calculator"""
        self.gps_processor = GPSProcessor()
    
    def calculate_position_errors(self,
                                 estimated_positions: np.ndarray,
                                 true_positions: np.ndarray) -> Dict:
        """
        Calculate position errors for trajectory
        
        Args:
            estimated_positions: Array of estimated positions [N, 4] (x, y, z, clock_bias)
            true_positions: Array of true positions [N, 3] (x, y, z)
            
        Returns:
            Dictionary containing error statistics
        """
        # Extract only position components (not clock bias)
        est_pos = estimated_positions[:, :3]
        
        # Calculate error vectors
        error_vectors = est_pos - true_positions
        
        # 3D position errors
        position_errors = np.linalg.norm(error_vectors, axis=1)
        
        # Component errors
        error_x = error_vectors[:, 0]
        error_y = error_vectors[:, 1]
        error_z = error_vectors[:, 2]
        
        # Horizontal errors
        horizontal_errors = np.sqrt(error_x**2 + error_y**2)
        
        # Vertical errors
        vertical_errors = np.abs(error_z)
        
        # Calculate statistics
        return {
            # 3D position errors
            'rms_3d': np.sqrt(np.mean(position_errors**2)),
            'mean_3d': np.mean(position_errors),
            'std_3d': np.std(position_errors),
            'max_3d': np.max(position_errors),
            'min_3d': np.min(position_errors),
            'median_3d': np.median(position_errors),
            
            # Horizontal errors
            'rms_horizontal': np.sqrt(np.mean(horizontal_errors**2)),
            'mean_horizontal': np.mean(horizontal_errors),
            'max_horizontal': np.max(horizontal_errors),
            
            # Vertical errors
            'rms_vertical': np.sqrt(np.mean(vertical_errors**2)),
            'mean_vertical': np.mean(vertical_errors),
            'max_vertical': np.max(vertical_errors),
            
            # Component errors
            'rms_x': np.sqrt(np.mean(error_x**2)),
            'rms_y': np.sqrt(np.mean(error_y**2)),
            'rms_z': np.sqrt(np.mean(error_z**2)),
            
            # Additional statistics
            'percentile_50': np.percentile(position_errors, 50),
            'percentile_68': np.percentile(position_errors, 68),  # 1-sigma
            'percentile_95': np.percentile(position_errors, 95),  # 2-sigma
            'percentile_99': np.percentile(position_errors, 99),
            
            # Raw data for plotting
            'position_errors': position_errors,
            'horizontal_errors': horizontal_errors,
            'vertical_errors': vertical_errors,
            'error_x': error_x,
            'error_y': error_y,
            'error_z': error_z
        }
    
    def calculate_dop_statistics(self,
                                satellite_positions_list: List[np.ndarray],
                                receiver_positions: np.ndarray) -> Dict:
        """
        Calculate DOP statistics over trajectory
        
        Args:
            satellite_positions_list: List of satellite position arrays for each time step
            receiver_positions: Array of receiver positions [N, 3]
            
        Returns:
            Dictionary containing DOP statistics
        """
        gdop_values = []
        pdop_values = []
        hdop_values = []
        vdop_values = []
        tdop_values = []
        
        for i, sat_pos in enumerate(satellite_positions_list):
            dop = self.gps_processor.compute_DOP(sat_pos, receiver_positions[i])
            
            if not np.isinf(dop['GDOP']):
                gdop_values.append(dop['GDOP'])
                pdop_values.append(dop['PDOP'])
                hdop_values.append(dop['HDOP'])
                vdop_values.append(dop['VDOP'])
                tdop_values.append(dop['TDOP'])
        
        if len(gdop_values) == 0:
            return {
                'mean_gdop': float('inf'),
                'mean_pdop': float('inf'),
                'mean_hdop': float('inf'),
                'mean_vdop': float('inf'),
                'mean_tdop': float('inf')
            }
        
        return {
            'mean_gdop': np.mean(gdop_values),
            'mean_pdop': np.mean(pdop_values),
            'mean_hdop': np.mean(hdop_values),
            'mean_vdop': np.mean(vdop_values),
            'mean_tdop': np.mean(tdop_values),
            'max_gdop': np.max(gdop_values),
            'max_pdop': np.max(pdop_values),
            'min_gdop': np.min(gdop_values),
            'min_pdop': np.min(pdop_values),
            'gdop_values': np.array(gdop_values),
            'pdop_values': np.array(pdop_values),
            'hdop_values': np.array(hdop_values),
            'vdop_values': np.array(vdop_values),
            'tdop_values': np.array(tdop_values)
        }
    
    def calculate_satellite_availability(self,
                                       is_los_list: List[np.ndarray],
                                       total_satellites: int) -> Dict:
        """
        Calculate satellite availability statistics
        
        Args:
            is_los_list: List of LOS boolean arrays for each time step
            total_satellites: Total number of satellites in constellation
            
        Returns:
            Dictionary containing availability statistics
        """
        num_visible = [len(is_los) for is_los in is_los_list]
        num_los = [np.sum(is_los) for is_los in is_los_list]
        num_nlos = [len(is_los) - np.sum(is_los) for is_los in is_los_list]
        
        # Calculate percentages
        los_percentage = [100 * n_los / n_vis if n_vis > 0 else 0 
                         for n_los, n_vis in zip(num_los, num_visible)]
        
        return {
            'mean_visible': np.mean(num_visible),
            'mean_los': np.mean(num_los),
            'mean_nlos': np.mean(num_nlos),
            'min_visible': np.min(num_visible),
            'min_los': np.min(num_los),
            'max_visible': np.max(num_visible),
            'max_los': np.max(num_los),
            'mean_los_percentage': np.mean(los_percentage),
            'num_visible_timeline': np.array(num_visible),
            'num_los_timeline': np.array(num_los),
            'num_nlos_timeline': np.array(num_nlos),
            'los_percentage_timeline': np.array(los_percentage)
        }
    
    def calculate_accuracy_improvement(self,
                                     standard_errors: np.ndarray,
                                     mitigated_errors: np.ndarray) -> Dict:
        """
        Calculate improvement from mitigation
        
        Args:
            standard_errors: Position errors without mitigation
            mitigated_errors: Position errors with mitigation
            
        Returns:
            Dictionary containing improvement metrics
        """
        # RMS errors
        rms_standard = np.sqrt(np.mean(standard_errors**2))
        rms_mitigated = np.sqrt(np.mean(mitigated_errors**2))
        
        # Improvement
        rms_improvement = rms_standard - rms_mitigated
        rms_improvement_percent = 100 * rms_improvement / rms_standard if rms_standard > 0 else 0
        
        # Mean errors
        mean_standard = np.mean(standard_errors)
        mean_mitigated = np.mean(mitigated_errors)
        mean_improvement_percent = 100 * (mean_standard - mean_mitigated) / mean_standard if mean_standard > 0 else 0
        
        # Max errors
        max_standard = np.max(standard_errors)
        max_mitigated = np.max(mitigated_errors)
        max_improvement_percent = 100 * (max_standard - max_mitigated) / max_standard if max_standard > 0 else 0
        
        # Percentiles
        p95_standard = np.percentile(standard_errors, 95)
        p95_mitigated = np.percentile(mitigated_errors, 95)
        p95_improvement_percent = 100 * (p95_standard - p95_mitigated) / p95_standard if p95_standard > 0 else 0
        
        return {
            'rms_standard': rms_standard,
            'rms_mitigated': rms_mitigated,
            'rms_improvement': rms_improvement,
            'rms_improvement_percent': rms_improvement_percent,
            
            'mean_standard': mean_standard,
            'mean_mitigated': mean_mitigated,
            'mean_improvement_percent': mean_improvement_percent,
            
            'max_standard': max_standard,
            'max_mitigated': max_mitigated,
            'max_improvement_percent': max_improvement_percent,
            
            'p95_standard': p95_standard,
            'p95_mitigated': p95_mitigated,
            'p95_improvement_percent': p95_improvement_percent,
            
            # Point-by-point improvement
            'improvement_per_point': standard_errors - mitigated_errors,
            'improvement_percent_per_point': 100 * (standard_errors - mitigated_errors) / standard_errors
        }
    
    def generate_summary_report(self,
                              standard_metrics: Dict,
                              mitigated_metrics: Dict,
                              improvement_metrics: Dict,
                              satellite_metrics: Dict,
                              dop_metrics_standard: Dict,
                              dop_metrics_mitigated: Dict) -> str:
        """
        Generate text summary report
        
        Args:
            standard_metrics: Performance metrics for standard GPS
            mitigated_metrics: Performance metrics for mitigated GPS
            improvement_metrics: Improvement metrics
            satellite_metrics: Satellite availability metrics
            dop_metrics_standard: DOP metrics for standard GPS
            dop_metrics_mitigated: DOP metrics for mitigated GPS
            
        Returns:
            Formatted text report
        """
        report = []
        report.append("=" * 60)
        report.append("GPS MULTIPATH MITIGATION PERFORMANCE REPORT")
        report.append("=" * 60)
        report.append("")
        
        # Position Accuracy
        report.append("POSITION ACCURACY")
        report.append("-" * 60)
        report.append(f"Standard GPS:")
        report.append(f"  RMS 3D Error:        {standard_metrics['rms_3d']:.2f} meters")
        report.append(f"  RMS Horizontal:      {standard_metrics['rms_horizontal']:.2f} meters")
        report.append(f"  RMS Vertical:        {standard_metrics['rms_vertical']:.2f} meters")
        report.append(f"  Max Error:           {standard_metrics['max_3d']:.2f} meters")
        report.append(f"  95th Percentile:     {standard_metrics['percentile_95']:.2f} meters")
        report.append("")
        
        report.append(f"Geometry-Aided GPS:")
        report.append(f"  RMS 3D Error:        {mitigated_metrics['rms_3d']:.2f} meters")
        report.append(f"  RMS Horizontal:      {mitigated_metrics['rms_horizontal']:.2f} meters")
        report.append(f"  RMS Vertical:        {mitigated_metrics['rms_vertical']:.2f} meters")
        report.append(f"  Max Error:           {mitigated_metrics['max_3d']:.2f} meters")
        report.append(f"  95th Percentile:     {mitigated_metrics['percentile_95']:.2f} meters")
        report.append("")
        
        # Improvement
        report.append("IMPROVEMENT")
        report.append("-" * 60)
        report.append(f"  RMS Error Reduction:     {improvement_metrics['rms_improvement_percent']:.1f}%")
        report.append(f"  Mean Error Reduction:    {improvement_metrics['mean_improvement_percent']:.1f}%")
        report.append(f"  Max Error Reduction:     {improvement_metrics['max_improvement_percent']:.1f}%")
        report.append(f"  95th %ile Reduction:     {improvement_metrics['p95_improvement_percent']:.1f}%")
        report.append("")
        
        # Satellite Availability
        report.append("SATELLITE AVAILABILITY")
        report.append("-" * 60)
        report.append(f"  Average Visible:     {satellite_metrics['mean_visible']:.1f}")
        report.append(f"  Average LOS:         {satellite_metrics['mean_los']:.1f}")
        report.append(f"  Average NLOS:        {satellite_metrics['mean_nlos']:.1f}")
        report.append(f"  LOS Percentage:      {satellite_metrics['mean_los_percentage']:.1f}%")
        report.append("")
        
        # DOP Metrics
        report.append("DILUTION OF PRECISION (DOP)")
        report.append("-" * 60)
        report.append(f"Standard GPS:")
        report.append(f"  Mean PDOP:           {dop_metrics_standard['mean_pdop']:.2f}")
        report.append(f"  Mean HDOP:           {dop_metrics_standard['mean_hdop']:.2f}")
        report.append(f"  Mean VDOP:           {dop_metrics_standard['mean_vdop']:.2f}")
        report.append("")
        
        report.append(f"Geometry-Aided GPS:")
        report.append(f"  Mean PDOP:           {dop_metrics_mitigated['mean_pdop']:.2f}")
        report.append(f"  Mean HDOP:           {dop_metrics_mitigated['mean_hdop']:.2f}")
        report.append(f"  Mean VDOP:           {dop_metrics_mitigated['mean_vdop']:.2f}")
        report.append("")
        
        report.append("=" * 60)
        
        return "\n".join(report)


def calculate_cep(errors: np.ndarray, confidence: float = 0.5) -> float:
    """
    Calculate Circular Error Probable (CEP)
    
    Args:
        errors: Array of 2D position errors
        confidence: Confidence level (0.5 for 50% CEP)
        
    Returns:
        CEP radius in meters
    """
    return np.percentile(errors, confidence * 100)


def calculate_accuracy_at_confidence(errors: np.ndarray, confidence: float = 0.95) -> float:
    """
    Calculate accuracy at given confidence level
    
    Args:
        errors: Array of position errors
        confidence: Confidence level (e.g., 0.95 for 95%)
        
    Returns:
        Error threshold at confidence level
    """
    return np.percentile(errors, confidence * 100)
