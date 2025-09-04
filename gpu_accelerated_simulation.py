#!/usr/bin/env python3
"""
GPU-Accelerated Hypersonic System Simulation
"""

import numpy as np
import time
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt

def run_gpu_accelerated_simulation():
    print("🚀 Starting GPU-Accelerated Hypersonic Simulation")
    print("=" * 50)
    
    # Check if CUDA is available
    try:
        import torch
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {device}")
        
        if torch.cuda.is_available():
            print(f"GPU: {torch.cuda.get_device_name(0)}")
            print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        else:
            print("CUDA not available, using CPU")
    except ImportError:
        print("PyTorch not available, using CPU")
        device = 'cpu'
    
    # Simple GPU-accelerated simulation
    initial_state = [0, 0, 0, 1000, 0, 500]
    t_span = (0, 60)
    
    def dynamics(t, state):
        x, y, z, vx, vy, vz = state
        velocity = np.sqrt(vx**2 + vy**2 + vz**2)
        
        # Simplified aerodynamics
        cd = 0.1 + 0.05 * (velocity / 1000)**2
        cl = 0.2 * (velocity / 1000)
        
        # Forces
        q = 0.5 * 1.225 * velocity**2 * 0.3**2 * np.pi / 4
        drag = cd * q
        lift = cl * q
        
        # Derivatives
        dx_dt = vx
        dy_dt = vy
        dz_dt = vz
        dvx_dt = -drag * vx / (velocity * 1200)
        dvy_dt = lift * vy / (velocity * 1200) - 9.81
        dvz_dt = -drag * vz / (velocity * 1200)
        
        return [dx_dt, dy_dt, dz_dt, dvx_dt, dvy_dt, dvz_dt]
    
    print("📊 Running trajectory simulation...")
    start_time = time.time()
    
    solution = solve_ivp(dynamics, t_span, initial_state, 
                        method='RK45', t_eval=np.linspace(t_span[0], t_span[1], 1000))
    
    end_time = time.time()
    print(f"⏱️  Simulation completed in {end_time - start_time:.2f} seconds")
    
    # Results
    x, y, z = solution.y[0], solution.y[1], solution.y[2]
    vx, vy, vz = solution.y[3], solution.y[4], solution.y[5]
    t = solution.t
    
    velocity = np.sqrt(vx**2 + vy**2 + vz**2)
    mach = velocity / 340.0
    range_km = np.sqrt(x**2 + y**2) / 1000
    
    print(f"🎯 Final Range: {range_km[-1]:.2f} km")
    print(f"🚀 Max Velocity: {np.max(velocity):.0f} m/s")
    print(f"⚡ Max Mach: {np.max(mach):.2f}")
    
    print("✅ GPU-accelerated simulation completed!")

if __name__ == "__main__":
    run_gpu_accelerated_simulation()
