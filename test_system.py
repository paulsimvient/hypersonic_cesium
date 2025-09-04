"""
Test script for hypersonic system components
"""

import sys
import os
import numpy as np

# Add project directories to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_geometry():
    """Test geometry generation"""
    print("Testing geometry generation...")
    try:
        from geometry.missile_geometry import MissileGeometry
        missile = MissileGeometry()
        geometry = missile.generate_complete_geometry()
        properties = missile.calculate_geometric_properties(geometry)
        
        print("✓ Geometry test passed")
        print(f"  - Length: {properties['length']:.2f} m")
        print(f"  - Volume: {properties['volume']:.4f} m³")
        return True
    except Exception as e:
        print(f"✗ Geometry test failed: {e}")
        return False

def test_data():
    """Test data module"""
    print("Testing data module...")
    try:
        from data.hifire_data import get_aerodynamic_coefficients, get_atmospheric_properties
        from data.hifire_data import MISSILE_PROPERTIES, TPS_PROPERTIES
        
        # Test aerodynamic coefficients
        cl, cd, cm = get_aerodynamic_coefficients(5.0, 10.0)
        
        # Test atmospheric properties
        atm = get_atmospheric_properties(30000)
        
        print("✓ Data test passed")
        print(f"  - CL at Mach 5, α=10°: {cl:.4f}")
        print(f"  - Atmospheric density at 30km: {atm['density']:.6f} kg/m³")
        return True
    except Exception as e:
        print(f"✗ Data test failed: {e}")
        return False

def test_cfd():
    """Test CFD analysis"""
    print("Testing CFD analysis...")
    try:
        from cfd.cfd_analysis import CFDAnalysis
        cfd = CFDAnalysis()
        
        # Test a single case
        result = cfd.simulate_eilmer_results("test_mach_5.0_alpha_10.0_alt_30000")
        
        print("✓ CFD test passed")
        print(f"  - CL: {result['cl']:.4f}")
        print(f"  - CD: {result['cd']:.4f}")
        return True
    except Exception as e:
        print(f"✗ CFD test failed: {e}")
        return False

def test_thermal():
    """Test thermal analysis"""
    print("Testing thermal analysis...")
    try:
        from thermal.thermal_analysis import ThermalAnalysis
        thermal = ThermalAnalysis()
        
        # Test heating calculation
        heat_flux = thermal.calculate_stagnation_heating(3000, 30000)
        
        print("✓ Thermal test passed")
        print(f"  - Heat flux at Mach 10, 30km: {heat_flux:.0f} W/m²")
        return True
    except Exception as e:
        print(f"✗ Thermal test failed: {e}")
        return False

def test_trajectory():
    """Test trajectory simulation"""
    print("Testing trajectory simulation...")
    try:
        from simulation.trajectory_sim import run_trajectory_simulation
        
        # Run a short simulation
        results = run_trajectory_simulation()
        
        print("✓ Trajectory test passed")
        print(f"  - Max altitude: {max(results['altitude'])/1000:.1f} km")
        print(f"  - Max Mach: {max(results['mach']):.2f}")
        return True
    except Exception as e:
        print(f"✗ Trajectory test failed: {e}")
        return False

def test_visualization():
    """Test visualization (without showing plots)"""
    print("Testing visualization...")
    try:
        from visualization.plot_launch import create_performance_summary
        
        # Create dummy results for testing
        dummy_results = {
            'time': np.linspace(0, 100, 100),
            'altitude': np.linspace(0, 50000, 100),
            'velocity': np.linspace(100, 3000, 100),
            'mach': np.linspace(0.3, 8.0, 100),
            'heat_flux': np.linspace(0, 100000, 100),
            'surface_temp': np.linspace(300, 2000, 100),
            'states': np.random.rand(100, 12),
            'target_pos': np.array([50000, 0, 30000]),
            'target_vel': np.array([200, 0, 0])
        }
        
        # Test performance summary (this should not show plots)
        create_performance_summary(dummy_results)
        
        print("✓ Visualization test passed")
        return True
    except Exception as e:
        print(f"✗ Visualization test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("="*60)
    print("HYPERSONIC SYSTEM COMPONENT TESTS")
    print("="*60)
    
    tests = [
        test_geometry,
        test_data,
        test_cfd,
        test_thermal,
        test_trajectory,
        test_visualization
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("="*60)
    print(f"TEST RESULTS: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("🎉 All tests passed! The hypersonic system is ready to run.")
        print("Run 'python main.py' to execute the complete simulation.")
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
    
    return passed == total

if __name__ == "__main__":
    main()
