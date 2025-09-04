"""
Matplotlib visualization for hypersonic missile launch and trajectory
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
from matplotlib.patches import Circle
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from simulation.trajectory_sim import run_trajectory_simulation

def create_launch_visualization():
    """
    Create comprehensive launch visualization with multiple plots
    """
    # Run simulation
    print("Running trajectory simulation for visualization...")
    results = run_trajectory_simulation()
    
    # Create figure with subplots
    fig = plt.figure(figsize=(20, 16))
    fig.suptitle('Hypersonic Missile Launch Simulation', fontsize=16, fontweight='bold')
    
    # 1. 3D Trajectory Plot
    ax1 = fig.add_subplot(2, 3, 1, projection='3d')
    plot_3d_trajectory(ax1, results)
    
    # 2. Altitude vs Time
    ax2 = fig.add_subplot(2, 3, 2)
    plot_altitude_time(ax2, results)
    
    # 3. Velocity and Mach Number
    ax3 = fig.add_subplot(2, 3, 3)
    plot_velocity_mach(ax3, results)
    
    # 4. Thermal Analysis
    ax4 = fig.add_subplot(2, 3, 4)
    plot_thermal_analysis(ax4, results)
    
    # 5. Range vs Altitude
    ax5 = fig.add_subplot(2, 3, 5)
    plot_range_altitude(ax5, results)
    
    # 6. Acceleration and Forces
    ax6 = fig.add_subplot(2, 3, 6)
    plot_acceleration_forces(ax6, results)
    
    plt.tight_layout()
    plt.show()
    
    # Create animated launch sequence
    create_launch_animation(results)

def plot_3d_trajectory(ax, results):
    """3D trajectory plot with target and launch site"""
    states = results['states']
    target_pos = results['target_pos']
    
    # Missile trajectory
    x = states[:, 0] / 1000  # Convert to km
    y = states[:, 1] / 1000
    z = states[:, 2] / 1000
    
    # Plot trajectory
    ax.plot(x, y, z, 'b-', linewidth=2, label='Missile Trajectory')
    
    # Plot launch point
    ax.scatter(0, 0, 0, color='red', s=100, marker='o', label='Launch Site')
    
    # Plot target
    ax.scatter(target_pos[0]/1000, target_pos[1]/1000, target_pos[2]/1000, 
              color='orange', s=100, marker='*', label='Target')
    
    # Add Earth surface
    earth_radius = 6371  # km
    u = np.linspace(0, 2 * np.pi, 20)
    v = np.linspace(0, np.pi, 20)
    x_earth = earth_radius * np.outer(np.cos(u), np.sin(v))
    y_earth = earth_radius * np.outer(np.sin(u), np.sin(v))
    z_earth = earth_radius * np.outer(np.ones(np.size(u)), np.cos(v))
    
    # Only show small portion of Earth surface
    ax.plot_surface(x_earth[:10, :10], y_earth[:10, :10], z_earth[:10, :10], 
                   alpha=0.3, color='green')
    
    ax.set_xlabel('Range (km)')
    ax.set_ylabel('Cross Range (km)')
    ax.set_zlabel('Altitude (km)')
    ax.set_title('3D Trajectory')
    ax.legend()
    ax.grid(True)

def plot_altitude_time(ax, results):
    """Altitude vs time plot"""
    time = results['time'] / 60  # Convert to minutes
    altitude = results['altitude'] / 1000  # Convert to km
    
    ax.plot(time, altitude, 'g-', linewidth=2)
    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Altitude (km)')
    ax.set_title('Altitude vs Time')
    ax.grid(True)
    
    # Add annotations
    max_alt_idx = np.argmax(altitude)
    ax.annotate(f'Max Alt: {altitude[max_alt_idx]:.1f} km', 
                xy=(time[max_alt_idx], altitude[max_alt_idx]),
                xytext=(time[max_alt_idx]+0.5, altitude[max_alt_idx]+5),
                arrowprops=dict(arrowstyle='->', color='red'))

def plot_velocity_mach(ax, results):
    """Velocity and Mach number vs time"""
    time = results['time'] / 60  # Convert to minutes
    velocity = results['velocity']
    mach = results['mach']
    
    # Create twin axes
    ax2 = ax.twinx()
    
    # Plot velocity
    line1 = ax.plot(time, velocity, 'b-', linewidth=2, label='Velocity')
    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Velocity (m/s)', color='b')
    ax.tick_params(axis='y', labelcolor='b')
    
    # Plot Mach number
    line2 = ax2.plot(time, mach, 'r-', linewidth=2, label='Mach Number')
    ax2.set_ylabel('Mach Number', color='r')
    ax2.tick_params(axis='y', labelcolor='r')
    
    ax.set_title('Velocity and Mach Number')
    ax.grid(True)
    
    # Add legend
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax.legend(lines, labels, loc='upper left')

def plot_thermal_analysis(ax, results):
    """Thermal analysis plot"""
    time = results['time'] / 60  # Convert to minutes
    heat_flux = results['heat_flux']
    surface_temp = results['surface_temp']
    
    # Create twin axes
    ax2 = ax.twinx()
    
    # Plot heat flux
    line1 = ax.plot(time, heat_flux, 'orange', linewidth=2, label='Heat Flux')
    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Heat Flux (W/m²)', color='orange')
    ax.tick_params(axis='y', labelcolor='orange')
    
    # Plot surface temperature
    line2 = ax2.plot(time, surface_temp, 'red', linewidth=2, label='Surface Temp')
    ax2.set_ylabel('Surface Temperature (K)', color='red')
    ax2.tick_params(axis='y', labelcolor='red')
    
    ax.set_title('Thermal Analysis')
    ax.grid(True)
    
    # Add legend
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax.legend(lines, labels, loc='upper left')

def plot_range_altitude(ax, results):
    """Range vs altitude plot"""
    states = results['states']
    range_km = states[:, 0] / 1000  # Convert to km
    altitude_km = states[:, 2] / 1000  # Convert to km
    
    ax.plot(range_km, altitude_km, 'purple', linewidth=2)
    ax.set_xlabel('Range (km)')
    ax.set_ylabel('Altitude (km)')
    ax.set_title('Range vs Altitude')
    ax.grid(True)
    
    # Add target marker
    target_pos = results['target_pos']
    ax.scatter(target_pos[0]/1000, target_pos[2]/1000, 
              color='orange', s=100, marker='*', label='Target')
    ax.legend()

def plot_acceleration_forces(ax, results):
    """Acceleration and forces analysis"""
    time = results['time'] / 60  # Convert to minutes
    velocity = results['velocity']
    
    # Calculate acceleration (simplified)
    dt = time[1] - time[0] if len(time) > 1 else 1
    acceleration = np.gradient(velocity, dt * 60)  # Convert back to seconds
    
    # Convert to g's
    g_accel = acceleration / 9.81
    
    ax.plot(time, g_accel, 'brown', linewidth=2)
    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Acceleration (g)')
    ax.set_title('Acceleration Profile')
    ax.grid(True)
    
    # Add horizontal line at 1g
    ax.axhline(y=1, color='r', linestyle='--', alpha=0.7, label='1g')
    ax.legend()

def create_launch_animation(results):
    """Create animated launch sequence"""
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(-5, 55)
    ax.set_ylim(0, 35)
    ax.set_xlabel('Range (km)')
    ax.set_ylabel('Altitude (km)')
    ax.set_title('Hypersonic Missile Launch Animation')
    ax.grid(True)
    
    states = results['states']
    target_pos = results['target_pos']
    
    # Convert to km
    x_km = states[:, 0] / 1000
    z_km = states[:, 2] / 1000
    
    # Plot target
    ax.scatter(target_pos[0]/1000, target_pos[2]/1000, 
              color='orange', s=200, marker='*', label='Target')
    
    # Plot launch site
    ax.scatter(0, 0, color='red', s=100, marker='o', label='Launch Site')
    
    # Create missile marker
    missile_marker, = ax.plot([], [], 'bo', markersize=10, label='Missile')
    
    # Create trajectory line
    trajectory_line, = ax.plot([], [], 'b-', linewidth=2, alpha=0.7)
    
    def animate(frame):
        # Update missile position
        missile_marker.set_data([x_km[frame]], [z_km[frame]])
        
        # Update trajectory line
        trajectory_line.set_data(x_km[:frame+1], z_km[:frame+1])
        
        return missile_marker, trajectory_line
    
    # Create animation
    anim = animation.FuncAnimation(fig, animate, frames=len(states), 
                                 interval=50, blit=True, repeat=True)
    
    ax.legend()
    plt.show()
    
    return anim

def create_performance_summary(results):
    """Create performance summary table"""
    print("\n" + "="*60)
    print("HYPERSONIC MISSILE PERFORMANCE SUMMARY")
    print("="*60)
    
    # Extract key performance metrics
    max_altitude = max(results['altitude']) / 1000  # km
    max_velocity = max(results['velocity'])  # m/s
    max_mach = max(results['mach'])
    max_heat_flux = max(results['heat_flux'])  # W/m²
    max_temp = max(results['surface_temp'])  # K
    final_range = results['states'][-1, 0] / 1000  # km
    
    # Flight time
    flight_time = results['time'][-1] / 60  # minutes
    
    print(f"Maximum Altitude:     {max_altitude:.1f} km")
    print(f"Maximum Velocity:     {max_velocity:.0f} m/s")
    print(f"Maximum Mach Number:  {max_mach:.2f}")
    print(f"Maximum Heat Flux:    {max_heat_flux:.0f} W/m²")
    print(f"Maximum Temperature:  {max_temp:.0f} K")
    print(f"Final Range:          {final_range:.1f} km")
    print(f"Flight Time:          {flight_time:.1f} minutes")
    
    # Performance classification
    if max_mach >= 5.0:
        print(f"Classification:       HYPERSONIC (Mach {max_mach:.1f})")
    elif max_mach >= 1.0:
        print(f"Classification:       SUPERSONIC (Mach {max_mach:.1f})")
    else:
        print(f"Classification:       SUBSONIC (Mach {max_mach:.1f})")
    
    print("="*60)

if __name__ == "__main__":
    print("Creating hypersonic missile launch visualization...")
    create_launch_visualization()
    print("Visualization completed!")
