#!/usr/bin/env python3
"""
Hypersonic Wargame Backend - Uses Actual ODE Solver
Integrates with the Python hypersonic physics model
"""

import numpy as np
from scipy.integrate import solve_ivp
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add the simulation directory to path to import trajectory_rom
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'simulation'))

try:
    from trajectory_rom import HypersonicMissileROM
    print("✅ Successfully imported HypersonicMissileROM")
except ImportError as e:
    print(f"Warning: Could not import HypersonicMissileROM: {e}")
    print("Trying to import from simple_animated_trajectory...")
    try:
        sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'simulation'))
        from simple_animated_trajectory import HypersonicMissileROM
        print("✅ Successfully imported HypersonicMissileROM from simple_animated_trajectory")
    except ImportError as e2:
        print(f"Warning: Could not import from simple_animated_trajectory either: {e2}")
        print("Using simplified model")

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from frontend

class HypersonicWargameBackend:
    def __init__(self):
        self.missile_types = {
            'conventional': {'mass': 1000, 'diameter': 0.5, 'length': 8.0},
            'nuclear': {'mass': 1500, 'diameter': 0.6, 'length': 10.0},
            'penetrator': {'mass': 1200, 'diameter': 0.4, 'length': 9.0}
        }
        
        # Try to initialize the ROM model
        try:
            self.rom_model = HypersonicMissileROM()
            self.use_rom = True
            print("✅ Using HypersonicMissileROM for accurate physics")
        except:
            self.use_rom = False
            print("⚠️ Using simplified physics model (ROM not available)")
    
    def calculate_trajectory(self, launch_site, target, missile_type):
        """Calculate trajectory using actual ODE solver"""
        
        if self.use_rom:
            return self._calculate_with_rom(launch_site, target, missile_type)
        else:
            return self._calculate_simplified(launch_site, target, missile_type)
    
    def _calculate_with_rom(self, launch_site, target, missile_type):
        """Use the actual HypersonicMissileROM solver"""
        
        # Calculate great circle distance
        distance = self._calculate_distance(launch_site, target)
        
        # Set up initial conditions (similar to your Python simulation)
        z0 = 0  # Ground launch
        vx0 = 2000  # Initial horizontal velocity m/s
        vz0 = 1500  # Initial vertical velocity m/s
        
        # Time span for simulation
        t_span = (0, 1200)  # 20 minutes max
        t_eval = np.linspace(0, 1200, 400)  # 400 time points
        
        # Initial state vector [x, z, vx, vz]
        y0 = [0, z0, vx0, vz0]
        
        # Run the ODE solver (without ground impact event to get full trajectory)
        try:
            solution = solve_ivp(
                self.rom_model.rom_dynamics,
                t_span,
                y0,
                t_eval=t_eval,
                method='RK45',
                args=(missile_type['mass'], missile_type['diameter'], missile_type['length'])
            )
            
            if solution.success:
                # Extract solution data
                x_positions = solution.y[0]
                z_positions = solution.y[1]
                vx_velocities = solution.y[2]
                vz_velocities = solution.y[3]
                times = solution.t
                
                # Convert to 3D positions on Earth
                positions = []
                velocities = []
                altitudes = []
                mach_numbers = []
                dynamic_pressures = []
                drag_forces = []
                g_loadings = []
                
                for i in range(len(times)):
                    # Calculate progress along great circle
                    progress = x_positions[i] / distance
                    lat = launch_site['lat'] + (target['lat'] - launch_site['lat']) * progress
                    lon = launch_site['lon'] + (target['lon'] - launch_site['lon']) * progress
                    
                    # 3D position
                    positions.append([lon, lat, z_positions[i]])
                    
                    # Physics calculations
                    velocity = np.sqrt(vx_velocities[i]**2 + vz_velocities[i]**2)
                    velocities.append(velocity)
                    altitudes.append(z_positions[i])
                    
                    # Atmospheric model
                    rho = 1.225 * np.exp(-z_positions[i] / 7400)
                    
                    # Speed of sound
                    T = 288.15 - 0.0065 * z_positions[i]
                    a = np.sqrt(1.4 * 287 * T)
                    
                    # Mach number
                    M = velocity / a if a > 0 else 0
                    mach_numbers.append(M)
                    
                    # Dynamic pressure
                    q = 0.5 * rho * velocity**2
                    dynamic_pressures.append(q / 1000)  # Convert to kPa
                    
                    # Drag force (simplified)
                    S = np.pi * (missile_type['diameter'] / 2)**2
                    Cd = 0.1 + 0.1 * max(0, M - 1) + 0.05 * max(0, M - 5)
                    D = 0.5 * rho * velocity**2 * S * Cd
                    drag_forces.append(D / 1000)  # Convert to kN
                    
                    # G-loading
                    g_load = D / (missile_type['mass'] * 9.81)
                    g_loadings.append(g_load)
                
                return {
                    'success': True,
                    'positions': positions,
                    'velocities': velocities,
                    'altitudes': altitudes,
                    'mach_numbers': mach_numbers,
                    'dynamic_pressures': dynamic_pressures,
                    'drag_forces': drag_forces,
                    'g_loadings': g_loadings,
                    'times': times.tolist(),
                    'method': 'HypersonicMissileROM ODE Solver'
                }
                
            else:
                return {'success': False, 'error': 'ODE solver failed'}
                
        except Exception as e:
            return {'success': False, 'error': f'ROM calculation error: {str(e)}'}
    
    def _calculate_simplified(self, launch_site, target, missile_type):
        """Fallback to simplified physics if ROM not available"""
        
        # Simplified trajectory calculation
        distance = self._calculate_distance(launch_site, target)
        positions = []
        velocities = []
        altitudes = []
        mach_numbers = []
        dynamic_pressures = []
        drag_forces = []
        g_loadings = []
        
        steps = 100
        for i in range(steps + 1):
            t = i / steps
            progress = t
            
            # Position along great circle
            lat = launch_site['lat'] + (target['lat'] - launch_site['lat']) * progress
            lon = launch_site['lon'] + (target['lon'] - launch_site['lon']) * progress
            
            # Simplified altitude profile (boost-glide)
            if t <= 0.3:
                altitude = 100000 * t / 0.3  # Boost phase
            elif t <= 0.8:
                altitude = 100000  # Glide phase
            else:
                altitude = 100000 * (1 - (t - 0.8) / 0.2)  # Descent phase
            
            # Simplified physics
            velocity = 5000  # Constant velocity
            M = 15  # Constant Mach number
            q = 50  # Constant dynamic pressure
            D = 25  # Constant drag force
            g_load = 2.5  # Constant G-loading
            
            positions.append([lon, lat, altitude])
            velocities.append(velocity)
            altitudes.append(altitude)
            mach_numbers.append(M)
            dynamic_pressures.append(q)
            drag_forces.append(D)
            g_loadings.append(g_load)
        
        return {
            'success': True,
            'positions': positions,
            'velocities': velocities,
            'altitudes': altitudes,
            'mach_numbers': mach_numbers,
            'dynamic_pressures': dynamic_pressures,
            'drag_forces': drag_forces,
            'g_loadings': g_loadings,
            'times': np.linspace(0, 1200, steps + 1).tolist(),
            'method': 'Simplified Physics (ROM not available)'
        }
    
    def _calculate_distance(self, point1, point2):
        """Calculate great circle distance between two points"""
        R = 6371000  # Earth radius in meters
        lat1 = np.radians(point1['lat'])
        lat2 = np.radians(point2['lat'])
        delta_lat = np.radians(point2['lat'] - point1['lat'])
        delta_lon = np.radians(point2['lon'] - point1['lon'])
        
        a = (np.sin(delta_lat / 2) ** 2 + 
             np.cos(lat1) * np.cos(lat2) * np.sin(delta_lon / 2) ** 2)
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
        
        return R * c

# Initialize backend
backend = HypersonicWargameBackend()

@app.route('/calculate_trajectory', methods=['POST'])
def calculate_trajectory():
    """API endpoint for trajectory calculation"""
    try:
        data = request.json
        launch_site = data['launch_site']
        target = data['target']
        missile_type = data['missile_type']
        
        # Get missile properties
        missile_props = backend.missile_types.get(missile_type, {})
        
        # Calculate trajectory
        result = backend.calculate_trajectory(launch_site, target, missile_props)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'rom_available': backend.use_rom,
        'method': 'Hypersonic Wargame Backend'
    })

if __name__ == '__main__':
    print("🚀 Starting Hypersonic Wargame Backend...")
    print(f"✅ ROM Model Available: {backend.use_rom}")
    print("🌐 Server starting on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
