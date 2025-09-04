"""
Animated Hypersonic Missile Trajectory Visualization
Real-time animation showing missile flight with realistic physics
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Circle, Rectangle, Polygon
from mpl_toolkits.mplot3d import Axes3D
import sys
import os
import time

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.hifire_data import (
    get_aerodynamic_coefficients, 
    get_atmospheric_properties,
    MISSILE_PROPERTIES,
    TPS_PROPERTIES
)

class AnimatedTrajectory:
    """Animated missile trajectory visualization"""
    
    def __init__(self):
        """Initialize animation with missile properties"""
        self.missile_length = MISSILE_PROPERTIES['length']
        self.missile_diameter = MISSILE_PROPERTIES['diameter']
        self.missile_mass = MISSILE_PROPERTIES['mass']
        
        # Animation settings
        self.fps = 30  # Frames per second
        self.speed_factor = 2.0  # Speed up simulation
        
        # Colors and styling
        self.missile_color = '#2E86AB'  # Blue missile
        self.trail_color = '#A23B72'    # Purple trail
        self.ground_color = '#8B4513'   # Brown ground
        self.sky_color = '#87CEEB'      # Light blue sky
        self.target_color = '#FF4500'   # Orange target
        
    def create_missile_patch(self, x, y, z, theta):
        """Create missile visual representation"""
        # Missile body (elongated rectangle)
        missile_length = self.missile_length * 1000  # Scale for visibility
        missile_width = self.missile_diameter * 1000
        
        # Create missile shape
        missile_points = np.array([
            [-missile_length/2, -missile_width/2],
            [missile_length/2, -missile_width/2],
            [missile_length/2, missile_width/2],
            [-missile_length/2, missile_width/2]
        ])
        
        # Rotate missile based on pitch angle
        cos_theta = np.cos(theta)
        sin_theta = np.sin(theta)
        rotation_matrix = np.array([[cos_theta, -sin_theta], [sin_theta, cos_theta]])
        rotated_points = missile_points @ rotation_matrix.T
        
        # Translate to current position
        rotated_points[:, 0] += x
        rotated_points[:, 1] += z
        
        return Polygon(rotated_points, facecolor=self.missile_color, edgecolor='black', linewidth=1)
    
    def create_ground(self, x_range, z_range):
        """Create ground surface"""
        x = np.linspace(x_range[0], x_range[1], 100)
        z = np.zeros_like(x)
        return x, z
    
    def create_atmosphere_layers(self, x_range, max_altitude):
        """Create atmospheric layer visualization"""
        x = np.linspace(x_range[0], x_range[1], 50)
        
        # Troposphere (0-12 km)
        troposphere = np.full_like(x, 12000)
        
        # Stratosphere (12-50 km)
        stratosphere = np.full_like(x, 50000)
        
        # Mesosphere (50-80 km)
        mesosphere = np.full_like(x, 80000)
        
        return x, troposphere, stratosphere, mesosphere
    
    def animate_trajectory(self, results):
        """Create animated trajectory visualization"""
        print("🎬 Creating animated trajectory visualization...")
        
        # Extract trajectory data
        time_data = results['time']
        states = results['states']
        altitudes = results['altitude']
        velocities = results['velocity']
        mach_numbers = results['mach']
        heat_fluxes = results['heat_flux']
        ranges = results['range_km']
        
        # Determine plot ranges
        x_range = (0, max(ranges) * 1000 + 50000)  # Add buffer
        z_range = (-10000, max(altitudes) + 10000)  # Add buffer
        
        # Create figure with subplots
        fig = plt.figure(figsize=(20, 12))
        
        # Main trajectory view (3D)
        ax1 = fig.add_subplot(2, 3, (1, 4), projection='3d')
        ax1.set_xlabel('Range (m)')
        ax1.set_ylabel('Crossrange (m)')
        ax1.set_zlabel('Altitude (m)')
        ax1.set_title('3D Missile Trajectory', fontsize=14, fontweight='bold')
        
        # Side view (2D)
        ax2 = fig.add_subplot(2, 3, 2)
        ax2.set_xlabel('Range (km)')
        ax2.set_ylabel('Altitude (km)')
        ax2.set_title('Side View', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # Top view (2D)
        ax3 = fig.add_subplot(2, 3, 3)
        ax3.set_xlabel('Range (km)')
        ax3.set_ylabel('Crossrange (km)')
        ax3.set_title('Top View', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        
        # Parameters over time
        ax4 = fig.add_subplot(2, 3, 5)
        ax4.set_xlabel('Time (s)')
        ax4.set_ylabel('Velocity (m/s)')
        ax4.set_title('Velocity Profile', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        ax5 = fig.add_subplot(2, 3, 6)
        ax5.set_xlabel('Time (s)')
        ax5.set_ylabel('Mach Number')
        ax5.set_title('Mach Profile', fontsize=12, fontweight='bold')
        ax5.grid(True, alpha=0.3)
        
        # Set axis limits
        ax1.set_xlim(x_range)
        ax1.set_ylim(-50000, 50000)
        ax1.set_zlim(z_range)
        
        ax2.set_xlim(0, max(ranges) + 50)
        ax2.set_ylim(0, max(altitudes)/1000 + 10)
        
        ax3.set_xlim(0, max(ranges) + 50)
        ax3.set_ylim(-50, 50)
        
        ax4.set_xlim(0, max(time_data))
        ax4.set_ylim(0, max(velocities) + 500)
        
        ax5.set_xlim(0, max(time_data))
        ax5.set_ylim(0, max(mach_numbers) + 1)
        
        # Create ground surface
        ground_x, ground_z = self.create_ground(x_range, z_range)
        ax1.plot(ground_x, np.zeros_like(ground_x), ground_z, color=self.ground_color, linewidth=3, label='Ground')
        ax2.plot(ground_x/1000, ground_z/1000, color=self.ground_color, linewidth=3)
        
        # Create atmospheric layers
        atm_x, trop, strat, meso = self.create_atmosphere_layers(x_range, max(altitudes))
        ax1.plot(atm_x, np.zeros_like(atm_x), trop, color='lightblue', alpha=0.3, linewidth=2, label='Troposphere')
        ax1.plot(atm_x, np.zeros_like(atm_x), strat, color='skyblue', alpha=0.3, linewidth=2, label='Stratosphere')
        ax1.plot(atm_x, np.zeros_like(atm_x), meso, color='deepskyblue', alpha=0.3, linewidth=2, label='Mesosphere')
        
        # Add target
        target_range = np.sqrt(results['target_pos'][0]**2 + results['target_pos'][1]**2) / 1000
        ax1.scatter([target_range * 1000], [0], [0], color=self.target_color, s=200, marker='*', label='Target')
        ax2.scatter([target_range], [0], color=self.target_color, s=200, marker='*')
        ax3.scatter([target_range], [0], color=self.target_color, s=200, marker='*')
        
        # Initialize trajectory lines
        trajectory_line_3d, = ax1.plot([], [], [], color=self.trail_color, linewidth=2, alpha=0.7)
        trajectory_line_2d, = ax2.plot([], [], color=self.trail_color, linewidth=2, alpha=0.7)
        trajectory_line_top, = ax3.plot([], [], color=self.trail_color, linewidth=2, alpha=0.7)
        
        # Initialize parameter plots
        velocity_line, = ax4.plot([], [], color='green', linewidth=2)
        mach_line, = ax5.plot([], [], color='red', linewidth=2)
        
        # Initialize missile object
        missile_patch = None
        
        # Text annotations
        time_text = ax1.text2D(0.02, 0.98, '', transform=ax1.transAxes, fontsize=12, 
                              bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        status_text = ax1.text2D(0.02, 0.92, '', transform=ax1.transAxes, fontsize=10,
                                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        def animate(frame):
            """Animation function for each frame"""
            nonlocal missile_patch  # Access the outer variable
            
            # Calculate current time index
            total_frames = len(time_data)
            current_idx = min(int(frame * total_frames / (total_frames * self.speed_factor)), total_frames - 1)
            
            # Get current state
            current_state = states[current_idx]
            current_time = time_data[current_idx]
            current_altitude = altitudes[current_idx]
            current_velocity = velocities[current_idx]
            current_mach = mach_numbers[current_idx]
            current_range = ranges[current_idx]
            
            # Update trajectory lines
            x_data = states[:current_idx+1, 0]
            y_data = states[:current_idx+1, 1]
            z_data = states[:current_idx+1, 2]
            
            trajectory_line_3d.set_data(x_data, y_data)
            trajectory_line_3d.set_3d_properties(z_data)
            
            trajectory_line_2d.set_data(ranges[:current_idx+1], altitudes[:current_idx+1]/1000)
            trajectory_line_top.set_data(ranges[:current_idx+1], y_data[:current_idx+1]/1000)
            
            # Update parameter plots
            velocity_line.set_data(time_data[:current_idx+1], velocities[:current_idx+1])
            mach_line.set_data(time_data[:current_idx+1], mach_numbers[:current_idx+1])
            
            # Remove old missile patch
            if missile_patch is not None:
                missile_patch.remove()
            
            # Create new missile patch
            missile_patch = self.create_missile_patch(
                current_state[0], current_state[1], current_state[2], 
                current_state[6] if len(current_state) > 6 else 0
            )
            ax1.add_patch(missile_patch)
            
            # Update text annotations
            time_text.set_text(f'Time: {current_time:.1f}s')
            status_text.set_text(f'Altitude: {current_altitude/1000:.1f} km\n'
                               f'Velocity: {current_velocity:.0f} m/s\n'
                               f'Mach: {current_mach:.2f}\n'
                               f'Range: {current_range:.1f} km')
            
            # Add missile position marker
            ax1.scatter([current_state[0]], [current_state[1]], [current_state[2]], 
                       color='red', s=100, marker='o', alpha=0.8)
            
            return trajectory_line_3d, trajectory_line_2d, trajectory_line_top, velocity_line, mach_line, time_text, status_text
        
        # Create animation
        total_frames = int(len(time_data) * self.speed_factor)
        anim = animation.FuncAnimation(fig, animate, frames=total_frames, 
                                     interval=1000/self.fps, blit=False, repeat=True)
        
        # Add legends
        ax1.legend(loc='upper right')
        
        plt.tight_layout()
        plt.show()
        
        return anim

def run_animated_simulation():
    """Run the animated trajectory simulation"""
    print("🚀 Running Animated Hypersonic Missile Trajectory")
    print("="*60)
    
    # Import and run the REAL ROM simulation
    from simulation.trajectory_rom_real import run_rom_trajectory_simulation
    
    # Run simulation to get results
    results = run_rom_trajectory_simulation()
    
    # Create animation
    animator = AnimatedTrajectory()
    animation = animator.animate_trajectory(results)
    
    print("✅ Animation created successfully!")
    print("🎬 The animation shows:")
    print("  - 3D missile trajectory with atmospheric layers")
    print("  - Side and top views")
    print("  - Real-time parameter updates")
    print("  - Missile orientation and movement")
    print("  - Ground impact detection")
    
    return animation

if __name__ == "__main__":
    print("Animated Hypersonic Missile Trajectory Visualization")
    print("="*60)
    
    # Run animated simulation
    animation = run_animated_simulation()
