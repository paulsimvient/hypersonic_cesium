"""
Reduced Order Model (ROM) for Hypersonic Missile Trajectory
Fast execution with simplified physics while maintaining accuracy
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
import sys
import os
import time
import json

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.hifire_data import (
    get_aerodynamic_coefficients, 
    get_atmospheric_properties,
    MISSILE_PROPERTIES,
    TPS_PROPERTIES
)

class ProgressMeter:
    """Progress meter for ROM simulation"""
    def __init__(self, total_steps, description="Processing"):
        self.total_steps = total_steps
        self.current_step = 0
        self.description = description
        self.start_time = time.time()
        
    def update(self, step=None):
        if step is not None:
            self.current_step = step
        else:
            self.current_step += 1
            
        percent = (self.current_step / self.total_steps) * 100
        elapsed = time.time() - self.start_time
        
        if self.current_step > 0 and elapsed > 0:
            rate = self.current_step / elapsed
            eta = (self.total_steps - self.current_step) / rate
            print(f"\r{self.description}: {percent:.1f}% (ETA: {eta:.1f}s)", end='', flush=True)
        else:
            print(f"\r{self.description}: {percent:.1f}% (ETA: calculating...)", end='', flush=True)
    
    def finish(self):
        elapsed = time.time() - self.start_time
        print(f"\n✅ {self.description} completed in {elapsed:.1f} seconds")

class HypersonicMissileROM:
    """Reduced Order Model - 6 states instead of 12"""
    def __init__(self):
        """Initialize ROM missile with simplified properties"""
        self.mass = MISSILE_PROPERTIES['mass']  # kg
        self.S_ref = MISSILE_PROPERTIES['reference_area']  # m²
        
        # Simplified engine model
        self.thrust_max = 2000  # N
        self.specific_impulse = 1200  # s
        
        # Pre-compute aerodynamic lookup table for speed
        self._build_aero_lookup()
        
        # Simplified thermal properties
        self.nose_radius = 0.01  # m
        self.max_temp = 3000  # K
        
    def _build_aero_lookup(self):
        """Build aerodynamic coefficient lookup table for fast evaluation"""
        print("   Building aerodynamic lookup table...")
        
        # Define ranges for lookup table
        mach_range = np.linspace(0.5, 10.0, 20)  # Reduced from full range
        alpha_range = np.linspace(-20, 20, 15)    # Reduced angle range
        altitude_range = np.linspace(0, 80000, 10)  # Reduced altitude range
        
        # Initialize lookup tables
        self.cl_table = np.zeros((len(mach_range), len(alpha_range), len(altitude_range)))
        self.cd_table = np.zeros((len(mach_range), len(alpha_range), len(altitude_range)))
        
        # Build lookup table
        total_points = len(mach_range) * len(alpha_range) * len(altitude_range)
        progress = ProgressMeter(total_points, "Building aero lookup table")
        point_count = 0
        
        for i, mach in enumerate(mach_range):
            for j, alpha in enumerate(alpha_range):
                for k, altitude in enumerate(altitude_range):
                    try:
                        cl, cd, _ = get_aerodynamic_coefficients(mach, alpha)
                        self.cl_table[i, j, k] = cl
                        self.cd_table[i, j, k] = cd
                    except:
                        # Use simplified values if lookup fails
                        self.cl_table[i, j, k] = 0.1 * np.sin(np.radians(alpha))
                        self.cd_table[i, j, k] = 0.1 + 0.01 * mach
                    
                    point_count += 1
                    progress.update(point_count)
        
        progress.finish()
        
        # Store ranges for interpolation
        self.mach_range = mach_range
        self.alpha_range = alpha_range
        self.altitude_range = altitude_range
        
    def get_aero_coeffs_fast(self, mach, alpha, altitude):
        """Fast aerodynamic coefficient lookup using pre-computed table"""
        try:
            # Find indices for interpolation
            mach_idx = np.searchsorted(self.mach_range, mach)
            alpha_idx = np.searchsorted(self.alpha_range, alpha)
            alt_idx = np.searchsorted(self.altitude_range, altitude)
            
            # Clamp indices to valid range
            mach_idx = np.clip(mach_idx, 0, len(self.mach_range) - 1)
            alpha_idx = np.clip(alpha_idx, 0, len(self.alpha_range) - 1)
            alt_idx = np.clip(alt_idx, 0, len(self.altitude_range) - 1)
            
            # Simple nearest neighbor lookup (fastest)
            cl = self.cl_table[mach_idx, alpha_idx, alt_idx]
            cd = self.cd_table[mach_idx, alpha_idx, alt_idx]
            
            return cl, cd
        except:
            # Fallback to simplified values
            return 0.1 * np.sin(np.radians(alpha)), 0.1 + 0.01 * mach
    
    def simplified_guidance(self, state, target_pos):
        """Simplified guidance law - proportional navigation without attitude"""
        missile_pos = state[0:3]
        missile_vel = state[3:6]
        
        # Line of sight vector
        los = target_pos - missile_pos
        los_mag = np.linalg.norm(los)
        
        if los_mag < 1e-6:
            return 0.0
        
        los_unit = los / los_mag
        
        # Simplified guidance - just point toward target
        desired_vel_dir = los_unit
        current_vel_dir = missile_vel / (np.linalg.norm(missile_vel) + 1e-6)
        
        # Simple angle correction
        correction = np.arccos(np.clip(np.dot(desired_vel_dir, current_vel_dir), -1, 1))
        
        return np.clip(correction, -0.5, 0.5)
    
    def simplified_thermal(self, velocity, altitude):
        """Simplified thermal analysis using analytical approximations"""
        try:
            # Get atmospheric properties
            atm = get_atmospheric_properties(max(altitude, 0))
            
            # Simplified stagnation point heating (Sutton-Graves)
            rho_inf = atm['density']
            q_stag = 1.83e-4 * np.sqrt(rho_inf / self.nose_radius) * velocity**3
            
            # Simplified surface temperature
            T_surface = 300 + q_stag / 1000  # Simplified heat transfer
            
            return {
                'heat_flux': q_stag,
                'surface_temp': min(T_surface, self.max_temp)
            }
        except:
            return {'heat_flux': 0, 'surface_temp': 300}
    
    def rom_dynamics(self, t, state, target_pos):
        """ROM dynamics - 6 states instead of 12"""
        # Extract state: [x, y, z, vx, vy, vz]
        x, y, z = state[0:3]
        vx, vy, vz = state[3:6]
        
        # Calculate velocity magnitude
        v_mag = np.sqrt(vx**2 + vy**2 + vz**2)
        if v_mag < 1e-6:
            v_mag = 1e-6
        
        # Get atmospheric properties
        altitude = max(z, 0)
        atm = get_atmospheric_properties(altitude)
        
        # Calculate Mach number
        mach = v_mag / atm['speed_of_sound']
        
        # Calculate angle of attack (simplified)
        alpha = np.arctan2(vz, vx) if abs(vx) > 1e-6 else 0
        
        # Get aerodynamic coefficients (fast lookup)
        cl, cd = self.get_aero_coeffs_fast(mach, np.degrees(alpha), altitude)
        
        # Dynamic pressure
        q_dyn = 0.5 * atm['density'] * v_mag**2
        
        # Aerodynamic forces
        drag = q_dyn * self.S_ref * cd
        lift = q_dyn * self.S_ref * cl
        
        # Simplified thrust model
        thrust = self.thrust_max if v_mag > 100 else 0  # No thrust at low speeds
        
        # Gravity (simplified)
        g = 9.81 * (6371000 / (6371000 + altitude))**2
        
        # Guidance correction
        guidance_correction = self.simplified_guidance(state, target_pos)
        
        # Forces in simplified model
        Fx = thrust - drag
        Fy = 0  # Simplified
        Fz = -lift - g * self.mass
        
        # Apply guidance correction
        if abs(guidance_correction) > 0.1:
            # Simple velocity correction
            v_correction = guidance_correction * 50  # m/s correction
            Fz += v_correction
        
        # State derivatives (simplified 3-DOF)
        dx_dt = vx
        dy_dt = vy
        dz_dt = vz
        dvx_dt = Fx / self.mass
        dvy_dt = Fy / self.mass
        dvz_dt = Fz / self.mass
        
        return [dx_dt, dy_dt, dz_dt, dvx_dt, dvy_dt, dvz_dt]

def run_rom_trajectory_simulation():
    """Run ROM trajectory simulation - much faster than full model"""
    print("🚀 Running Reduced Order Model (ROM) Trajectory Simulation")
    print("="*60)
    print("ROM Features:")
    print("  - 6 states instead of 12 (50% reduction)")
    print("  - Pre-computed aerodynamic lookup tables")
    print("  - Simplified guidance and thermal models")
    print("  - Point mass dynamics (no attitude)")
    print("  - Expected speedup: 5-10x faster")
    print("  - GROUND-LAUNCHED MISSILE (goes INTO atmosphere)")
    print("  - Target: 500 km downrange, ground level")
    print("  - Launch: 0 km altitude (ground), 2 km/s horizontal velocity")
    print("="*60)
    
    # Initialize ROM missile
    missile = HypersonicMissileROM()
    
    # Initial conditions - Ground-launched missile (goes INTO atmosphere)
    x0 = 0
    y0 = 0
    z0 = 0  # 0 km altitude (ground launch)
    vx0 = 2000  # Initial horizontal velocity (high speed for long range)
    vy0 = 0
    vz0 = 1500  # Initial upward velocity (launch angle)
    
    initial_state = [x0, y0, z0, vx0, vy0, vz0]
    
    # Target - Atmospheric entry missile (goes INTO atmosphere)
    # Target at 500 km downrange, 0 km altitude (ground target)
    target_pos = np.array([500000, 0, 0])  # 500 km downrange, ground level
    
    # Time span - Extended for atmospheric entry mission
    t_span = (0, 600)  # 10 minutes for longer range atmospheric entry
    t_eval = np.linspace(0, 600, 200)  # More time steps for ROM
    
    print("   Solving ROM trajectory equations...")
    print("   Progress: [", end='', flush=True)
    
    # ROM dynamics function
    def rom_dynamics_wrapper(t, state):
        return missile.rom_dynamics(t, state, target_pos)
    
    # Ground impact event function
    def ground_impact_event(t, state):
        """Stop simulation when missile hits ground"""
        return state[2]  # z-coordinate (altitude)
    
    ground_impact_event.terminal = True  # Stop simulation when event occurs
    ground_impact_event.direction = -1   # Only trigger when going down
    
    # Solve ODE with ROM dynamics and ground impact detection
    start_time = time.time()
    solution = solve_ivp(
        rom_dynamics_wrapper,
        t_span,
        initial_state,
        t_eval=t_eval,
        method='RK45',
        rtol=1e-2,  # Relaxed tolerance for ROM
        atol=1e-3,
        max_step=1.0,  # Larger step size for ROM
        events=ground_impact_event,  # Stop at ground impact
    )
    
    solve_time = time.time() - start_time
    print("] ✅ ROM ODE solver completed")
    print(f"   ROM solve time: {solve_time:.3f} seconds")
    
    print("   Calculating ROM derived parameters...")
    
    # Extract results
    t = solution.t
    states = solution.y.T
    
    # Calculate additional parameters
    altitudes = states[:, 2]
    velocities = np.sqrt(states[:, 3]**2 + states[:, 4]**2 + states[:, 5]**2)
    
    # Fast thermal analysis
    print("   Processing ROM thermal analysis: [", end='', flush=True)
    total_states = len(states)
    
    heat_fluxes = []
    surface_temps = []
    mach_numbers = []
    
    for i, state in enumerate(states):
        if i % (total_states // 20) == 0:
            print("█", end='', flush=True)
        
        # Mach number
        altitude = state[2]
        atm = get_atmospheric_properties(max(altitude, 0))
        mach = velocities[i] / atm['speed_of_sound']
        mach_numbers.append(mach)
        
        # Simplified thermal analysis
        thermal = missile.simplified_thermal(velocities[i], altitude)
        heat_fluxes.append(thermal['heat_flux'])
        surface_temps.append(thermal['surface_temp'])
    
    print("] ✅ ROM thermal analysis completed")
    
    # Calculate range
    ranges = np.sqrt(states[:, 0]**2 + states[:, 1]**2) / 1000  # km
    
    # Results dictionary
    results = {
        'time': t,
        'states': states,
        'altitude': altitudes,
        'velocity': velocities,
        'mach': mach_numbers,
        'heat_flux': heat_fluxes,
        'surface_temp': surface_temps,
        'range_km': ranges,
        'target_pos': target_pos,
        'solve_time': solve_time,
        'model_type': 'ROM'
    }
    
    return results

def plot_trajectory_over_time(results):
    """Plot trajectory parameters over time"""
    print("\n📊 Creating trajectory plots over time...")
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('Hypersonic Missile Trajectory ROM Results Over Time', fontsize=16, fontweight='bold')
    
    time_data = results['time']
    
    # 1. Altitude over time
    ax1 = axes[0, 0]
    ax1.plot(time_data, results['altitude']/1000, 'b-', linewidth=2)
    ax1.set_xlabel('Time (s)')
    ax1.set_ylabel('Altitude (km)')
    ax1.set_title('Altitude Profile')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=0, color='r', linestyle='--', alpha=0.7, label='Ground Level')
    ax1.legend()
    
    # 2. Velocity over time
    ax2 = axes[0, 1]
    ax2.plot(time_data, results['velocity'], 'g-', linewidth=2)
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('Velocity (m/s)')
    ax2.set_title('Velocity Profile')
    ax2.grid(True, alpha=0.3)
    
    # 3. Mach number over time
    ax3 = axes[0, 2]
    ax3.plot(time_data, results['mach'], 'r-', linewidth=2)
    ax3.set_xlabel('Time (s)')
    ax3.set_ylabel('Mach Number')
    ax3.set_title('Mach Number Profile')
    ax3.grid(True, alpha=0.3)
    ax3.axhline(y=1, color='k', linestyle='--', alpha=0.7, label='Mach 1')
    ax3.axhline(y=5, color='orange', linestyle='--', alpha=0.7, label='Hypersonic (Mach 5)')
    ax3.legend()
    
    # 4. Range over time
    ax4 = axes[1, 0]
    ax4.plot(time_data, results['range_km'], 'purple', linewidth=2)
    ax4.set_xlabel('Time (s)')
    ax4.set_ylabel('Range (km)')
    ax4.set_title('Downrange Distance')
    ax4.grid(True, alpha=0.3)
    
    # 5. Heat flux over time
    ax5 = axes[1, 1]
    ax5.plot(time_data, np.array(results['heat_flux'])/1000, 'orange', linewidth=2)
    ax5.set_xlabel('Time (s)')
    ax5.set_ylabel('Heat Flux (kW/m²)')
    ax5.set_title('Thermal Loading')
    ax5.grid(True, alpha=0.3)
    
    # 6. Surface temperature over time
    ax6 = axes[1, 2]
    ax6.plot(time_data, results['surface_temp'], 'red', linewidth=2)
    ax6.set_xlabel('Time (s)')
    ax6.set_ylabel('Surface Temperature (K)')
    ax6.set_title('Thermal Response')
    ax6.grid(True, alpha=0.3)
    
    # Add target position indicator on range plot
    target_range = np.sqrt(results['target_pos'][0]**2 + results['target_pos'][1]**2) / 1000
    ax4.axhline(y=target_range, color='g', linestyle='--', alpha=0.7, label=f'Target Range ({target_range:.1f} km)')
    ax4.legend()
    
    plt.tight_layout()
    plt.show()
    
    # Print key time points
    print("\n⏰ Key Time Points:")
    print(f"  Launch (t=0s): Altitude={results['altitude'][0]/1000:.1f} km, Velocity={results['velocity'][0]:.0f} m/s")
    
    # Find max altitude
    max_alt_idx = np.argmax(results['altitude'])
    max_alt_time = time_data[max_alt_idx]
    print(f"  Max Altitude (t={max_alt_time:.1f}s): {results['altitude'][max_alt_idx]/1000:.1f} km")
    
    # Find max Mach
    max_mach_idx = np.argmax(results['mach'])
    max_mach_time = time_data[max_mach_idx]
    print(f"  Max Mach (t={max_mach_time:.1f}s): {results['mach'][max_mach_idx]:.2f}")
    
    # Find max heat flux
    max_heat_idx = np.argmax(results['heat_flux'])
    max_heat_time = time_data[max_heat_idx]
    print(f"  Max Heat Flux (t={max_heat_time:.1f}s): {results['heat_flux'][max_heat_idx]/1000:.1f} kW/m²")
    
    # Find impact (when altitude goes negative)
    impact_idx = np.where(results['altitude'] < 0)[0]
    if len(impact_idx) > 0:
        impact_time = time_data[impact_idx[0]]
        print(f"  Impact (t={impact_time:.1f}s): Range={results['range_km'][impact_idx[0]]:.1f} km")
    
    print(f"  Final (t={time_data[-1]:.1f}s): Altitude={results['altitude'][-1]/1000:.1f} km, Range={results['range_km'][-1]:.1f} km")

if __name__ == "__main__":
    print("Hypersonic Missile Trajectory ROM Simulation")
    print("="*60)
    
    # Run ROM simulation
    results = run_rom_trajectory_simulation()
    
    print(f"\n✅ ROM Simulation completed!")
    print(f"Model type: {results['model_type']}")
    print(f"Solve time: {results['solve_time']:.3f} seconds")
    print(f"Final altitude: {results['altitude'][-1]/1000:.1f} km")
    print(f"Final velocity: {results['velocity'][-1]:.0f} m/s")
    print(f"Max Mach number: {max(results['mach']):.2f}")
    print(f"Max heat flux: {max(results['heat_flux'])/1000:.1f} kW/m²")
    print(f"Final range: {results['range_km'][-1]:.1f} km")
    
    # Plot trajectory over time
    plot_trajectory_over_time(results)
