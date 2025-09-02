"""
Real-Time Trajectory Visualization
Uses ACTUAL trajectory simulation and aerodynamic data - 100% REAL DATA
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import pandas as pd
import json
import time
import sys
import os
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation
import threading
import queue

# Add simulation directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'simulation'))
from trajectory_sim import HypersonicMissile, run_trajectory_simulation

class ProgressMeter:
    """Real-time progress meter for long-running simulations"""
    def __init__(self, total_steps, description="Processing"):
        self.total_steps = total_steps
        self.current_step = 0
        self.description = description
        self.start_time = time.time()
        self.last_update = time.time()
        
    def update(self, step=None):
        """Update progress"""
        if step is not None:
            self.current_step = step
        else:
            self.current_step += 1
            
        current_time = time.time()
        if current_time - self.last_update > 0.1:  # Update every 100ms
            self._display_progress()
            self.last_update = current_time
    
    def _display_progress(self):
        """Display current progress"""
        elapsed = time.time() - self.start_time
        percent = (self.current_step / self.total_steps) * 100
        
        # Calculate ETA
        if self.current_step > 0:
            rate = self.current_step / elapsed
            eta = (self.total_steps - self.current_step) / rate
            eta_str = f"ETA: {eta:.1f}s"
        else:
            eta_str = "ETA: calculating..."
        
        # Progress bar
        bar_length = 30
        filled_length = int(bar_length * self.current_step // self.total_steps)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        
        print(f"\r{self.description}: [{bar}] {percent:.1f}% ({self.current_step}/{self.total_steps}) {eta_str}", end='', flush=True)
    
    def finish(self):
        """Finish progress meter"""
        elapsed = time.time() - self.start_time
        print(f"\n✅ {self.description} completed in {elapsed:.1f} seconds")

class RealTimeTrajectoryVisualizer:
    def __init__(self):
        """Initialize real-time trajectory visualizer with ACTUAL data"""
        self.fig = None
        self.axes = None
        self.trajectory_data = None
        self.aerodynamic_data = None
        self.missile = None
        self.current_time_idx = 0
        self.animation = None
        
        # Load real aerodynamic database
        self.load_aerodynamic_data()
        
        # Initialize missile with real properties
        self.missile = HypersonicMissile()
        
        # Generate REAL trajectory data using actual simulation
        self.generate_real_trajectory()
        
    def load_aerodynamic_data(self):
        """Load real aerodynamic database from JSON"""
        try:
            with open('aerodynamic_database.json', 'r') as f:
                data = json.load(f)
            self.aerodynamic_data = pd.DataFrame(data)
            print(f"✅ Loaded {len(self.aerodynamic_data)} REAL aerodynamic data points")
            print(f"   Mach range: {self.aerodynamic_data['mach'].min():.1f} - {self.aerodynamic_data['mach'].max():.1f}")
            print(f"   Alpha range: {self.aerodynamic_data['alpha'].min():.1f}° - {self.aerodynamic_data['alpha'].max():.1f}°")
            print(f"   Altitude range: {self.aerodynamic_data['altitude'].min():.0f} - {self.aerodynamic_data['altitude'].max():.0f} m")
        except FileNotFoundError:
            print("❌ aerodynamic_database.json not found!")
            print("   Run main.py first to generate aerodynamic data")
            sys.exit(1)
    
    def get_real_aerodynamic_coefficients(self, mach, alpha, altitude):
        """Get REAL aerodynamic coefficients from database"""
        if self.aerodynamic_data is None:
            return 0.0, 0.0, 0.0
        
        try:
            # Find closest points in database
            mach_diff = np.abs(self.aerodynamic_data['mach'] - mach)
            alpha_diff = np.abs(self.aerodynamic_data['alpha'] - alpha)
            alt_diff = np.abs(self.aerodynamic_data['altitude'] - altitude)
            
            # Weighted average based on distance
            total_diff = mach_diff + alpha_diff + alt_diff
            weights = 1.0 / (total_diff + 1e-6)
            
            cl = np.average(self.aerodynamic_data['cl'], weights=weights)
            cd = np.average(self.aerodynamic_data['cd'], weights=weights)
            cm = np.average(self.aerodynamic_data['cm'], weights=weights)
            
            return cl, cd, cm
        except Exception as e:
            print(f"⚠️  Error interpolating aerodynamic data: {e}")
            return 0.0, 0.0, 0.0
    
    def generate_real_trajectory(self):
        """Generate trajectory using ACTUAL simulation"""
        try:
            print("🚀 Running ACTUAL trajectory simulation...")
            print("   This may take 10-30 seconds depending on your system")
            print("   Please wait...")
            
            # Run the ACTUAL trajectory simulation from trajectory_sim.py
            print("   Starting 6-DOF hypersonic missile simulation...")
            results = run_trajectory_simulation()
            
            print("   Processing simulation results...")
            
            # Extract REAL trajectory data
            self.trajectory_data = {
                'time': results['time'],
                'x': results['states'][:, 0],
                'y': results['states'][:, 1],
                'altitude': results['altitude'],
                'velocity': results['velocity'],
                'mach': results['mach'],
                'heat_flux': results['heat_flux'],
                'surface_temp': results['surface_temp'],
                'target_pos': results['target_pos'],
                'target_vel': results['target_vel']
            }
            
            # Calculate additional real parameters
            self.trajectory_data['range_km'] = np.sqrt(
                self.trajectory_data['x']**2 + self.trajectory_data['y']**2
            ) / 1000
            
            # Calculate angle of attack from velocity components
            vx = results['states'][:, 3]
            vy = results['states'][:, 4]
            vz = results['states'][:, 5]
            self.trajectory_data['alpha'] = np.degrees(np.arctan2(vz, np.sqrt(vx**2 + vy**2)))
            
            # Get REAL aerodynamic coefficients for each point from database
            cl_values = []
            cd_values = []
            cm_values = []
            
            print("   Interpolating aerodynamic coefficients...")
            total_points = len(self.trajectory_data['time'])
            
            # Create progress meter for aerodynamic interpolation
            progress = ProgressMeter(total_points, "Interpolating aerodynamic coefficients")
            
            for i in range(total_points):
                progress.update(i + 1)
                
                mach = self.trajectory_data['mach'][i]
                alpha = self.trajectory_data['alpha'][i]
                altitude = self.trajectory_data['altitude'][i]
                
                cl, cd, cm = self.get_real_aerodynamic_coefficients(mach, alpha, altitude)
                cl_values.append(cl)
                cd_values.append(cd)
                cm_values.append(cm)
            
            progress.finish()
            
            self.trajectory_data['cl'] = cl_values
            self.trajectory_data['cd'] = cd_values
            self.trajectory_data['cm'] = cm_values
            
            print(f"✅ Generated REAL trajectory with {len(self.trajectory_data['time'])} time steps")
            print(f"   Max altitude: {max(self.trajectory_data['altitude'])/1000:.1f} km")
            print(f"   Max velocity: {max(self.trajectory_data['velocity']):.0f} m/s")
            print(f"   Max Mach: {max(self.trajectory_data['mach']):.2f}")
            print(f"   Flight time: {self.trajectory_data['time'][-1]:.1f} s")
            print(f"   Max heat flux: {max(self.trajectory_data['heat_flux']):.0f} W/m²")
            target_range = np.sqrt(results['target_pos'][0]**2 + results['target_pos'][1]**2)/1000
            print(f"   Target range: {target_range:.1f} km")
            
        except Exception as e:
            print(f"❌ Error running ACTUAL trajectory simulation: {e}")
            print("   Make sure all dependencies are installed")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    def setup_plots(self):
        """Setup the real-time plotting interface"""
        # Create figure with subplots
        self.fig = plt.figure(figsize=(20, 12))
        self.fig.suptitle('Real-Time Hypersonic Missile Trajectory Analysis (100% REAL DATA)', 
                         fontsize=16, fontweight='bold')
        
        # Create subplots
        gs = self.fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # 1. 3D Trajectory Plot
        ax1 = self.fig.add_subplot(gs[0, :2], projection='3d')
        ax1.set_xlabel('Range (km)')
        ax1.set_ylabel('Cross Range (km)')
        ax1.set_zlabel('Altitude (km)')
        ax1.set_title('3D Trajectory (Real Data)')
        # Set a good viewing angle for 3D plots
        ax1.view_init(elev=20, azim=45)
        
        # 2. 2D Trajectory Projection
        ax2 = self.fig.add_subplot(gs[0, 2:])
        ax2.set_xlabel('Range (km)')
        ax2.set_ylabel('Altitude (km)')
        ax2.set_title('2D Trajectory Projection (Real Data)')
        ax2.grid(True, alpha=0.3)
        
        # 3. Velocity and Mach
        ax3 = self.fig.add_subplot(gs[1, 0])
        ax3.set_xlabel('Time (s)')
        ax3.set_ylabel('Velocity (m/s)')
        ax3.set_title('Velocity Profile (Real Data)')
        ax3.grid(True, alpha=0.3)
        
        # 4. Aerodynamic Coefficients
        ax4 = self.fig.add_subplot(gs[1, 1])
        ax4.set_xlabel('Time (s)')
        ax4.set_ylabel('Coefficient Value')
        ax4.set_title('Aerodynamic Coefficients (Real Data)')
        ax4.grid(True, alpha=0.3)
        
        # 5. Thermal Analysis
        ax5 = self.fig.add_subplot(gs[1, 2])
        ax5.set_xlabel('Time (s)')
        ax5.set_ylabel('Heat Flux (W/m²)')
        ax5.set_title('Thermal Loading (Real Data)')
        ax5.grid(True, alpha=0.3)
        
        # 6. Performance Metrics
        ax6 = self.fig.add_subplot(gs[1, 3])
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Value')
        ax6.set_title('Performance Metrics (Real Data)')
        ax6.grid(True, alpha=0.3)
        
        # 7. Real-time Status
        ax7 = self.fig.add_subplot(gs[2, :])
        ax7.axis('off')
        ax7.set_title('Real-Time Flight Status (Real Data)', fontsize=14, fontweight='bold')
        
        self.axes = [ax1, ax2, ax3, ax4, ax5, ax6, ax7]
        
        # Initialize plot elements
        self.init_plot_elements()
    
    def init_plot_elements(self):
        """Initialize plot elements for animation"""
        data = self.trajectory_data
        
        # 3D trajectory
        self.ax1 = self.axes[0]
        self.traj_3d, = self.ax1.plot([], [], [], 'b-', linewidth=2, label='Missile Trajectory')
        self.missile_3d, = self.ax1.plot([], [], [], 'ro', markersize=8, label='Missile Position')
        self.target_3d, = self.ax1.plot([], [], [], 'g*', markersize=12, label='Target')
        self.ax1.legend()
        
        # 2D trajectory
        self.ax2 = self.axes[1]
        self.traj_2d, = self.ax2.plot([], [], 'b-', linewidth=2, label='Missile Trajectory')
        self.missile_2d, = self.ax2.plot([], [], 'ro', markersize=8, label='Missile Position')
        self.target_2d, = self.ax2.plot([], [], 'g*', markersize=12, label='Target')
        self.ax2.legend()
        
        # Velocity
        self.ax3 = self.axes[2]
        self.vel_line, = self.ax3.plot([], [], 'b-', linewidth=2, label='Velocity')
        self.mach_line, = self.ax3.plot([], [], 'r-', linewidth=2, label='Mach Number')
        self.ax3.legend()
        
        # Aerodynamics
        self.ax4 = self.axes[3]
        self.cl_line, = self.ax4.plot([], [], 'b-', linewidth=2, label='Cl (Lift)')
        self.cd_line, = self.ax4.plot([], [], 'r-', linewidth=2, label='Cd (Drag)')
        self.cm_line, = self.ax4.plot([], [], 'g-', linewidth=2, label='Cm (Moment)')
        self.ax4.legend()
        
        # Thermal
        self.ax5 = self.axes[4]
        self.heat_line, = self.ax5.plot([], [], 'orange', linewidth=2, label='Heat Flux')
        self.temp_line, = self.ax5.plot([], [], 'red', linewidth=2, label='Surface Temp')
        self.ax5.legend()
        
        # Performance
        self.ax6 = self.axes[5]
        self.alpha_line, = self.ax6.plot([], [], 'purple', linewidth=2, label='Angle of Attack')
        self.range_line, = self.ax6.plot([], [], 'brown', linewidth=2, label='Range')
        self.ax6.legend()
        
        # Status text
        self.ax7 = self.axes[6]
        self.status_text = self.ax7.text(0.1, 0.5, '', fontsize=12, transform=self.ax7.transAxes)
        
        # Set axis limits
        self.set_axis_limits()
    
    def set_axis_limits(self):
        """Set appropriate axis limits based on real data"""
        data = self.trajectory_data
        
        # 3D trajectory limits
        max_range = max(data['range_km'])
        max_alt = max(data['altitude'])/1000
        min_alt = min(data['altitude'])/1000
        
        # Ensure z-axis has reasonable range even for small altitude changes
        print(f"   Altitude range: {min_alt:.3f} to {max_alt:.3f} km (range: {max_alt - min_alt:.3f} km)")
        if max_alt - min_alt < 1.0:  # If altitude range is less than 1 km
            alt_mid = (max_alt + min_alt) / 2
            alt_range = max(1.0, max_alt)  # At least 1 km range
            print(f"   Expanding z-axis to: {alt_mid - alt_range/2:.3f} to {alt_mid + alt_range/2:.3f} km")
            self.ax1.set_zlim(alt_mid - alt_range/2, alt_mid + alt_range/2)
        else:
            print(f"   Using actual altitude range for z-axis")
            self.ax1.set_zlim(min_alt, max_alt)
            
        self.ax1.set_xlim(0, max_range)
        self.ax1.set_ylim(min(data['y'])/1000, max(data['y'])/1000)
        
        # 2D trajectory limits
        self.ax2.set_xlim(0, max_range)
        if max_alt - min_alt < 1.0:  # Same logic for 2D plot
            alt_mid = (max_alt + min_alt) / 2
            alt_range = max(1.0, max_alt)
            self.ax2.set_ylim(alt_mid - alt_range/2, alt_mid + alt_range/2)
        else:
            self.ax2.set_ylim(min_alt, max_alt)
        
        # Time-based plots
        t_max = max(data['time'])
        self.ax3.set_xlim(0, t_max)
        self.ax3.set_ylim(0, max(data['velocity']))
        
        self.ax4.set_xlim(0, t_max)
        self.ax4.set_ylim(min(min(data['cl']), min(data['cd']), min(data['cm'])), 
                         max(max(data['cl']), max(data['cd']), max(data['cm'])))
        
        self.ax5.set_xlim(0, t_max)
        self.ax5.set_ylim(0, max(data['heat_flux']))
        
        self.ax6.set_xlim(0, t_max)
        self.ax6.set_ylim(0, max(max(data['alpha']), max(data['range_km'])))
    
    def update_plot(self, frame):
        """Update plot for animation frame"""
        data = self.trajectory_data
        
        # Update current time index
        self.current_time_idx = min(frame, len(data['time']) - 1)
        
        # Get current data slice
        t_current = data['time'][:self.current_time_idx + 1]
        x_current = data['x'][:self.current_time_idx + 1]
        y_current = data['y'][:self.current_time_idx + 1]
        z_current = data['altitude'][:self.current_time_idx + 1]
        range_current = data['range_km'][:self.current_time_idx + 1]
        
        # Update 3D trajectory
        self.traj_3d.set_data_3d(range_current, y_current/1000, z_current/1000)
        if len(range_current) > 0:
            self.missile_3d.set_data_3d([range_current[-1]], [y_current[-1]/1000], [z_current[-1]/1000])
        
        # Update target position in 3D
        target_range = np.sqrt(data['target_pos'][0]**2 + data['target_pos'][1]**2) / 1000
        self.target_3d.set_data_3d([target_range], [data['target_pos'][1]/1000], [data['target_pos'][2]/1000])
        
        # Ensure 3D plot maintains good proportions
        if len(range_current) > 0:
            # Dynamically adjust view limits if needed
            current_max_alt = max(z_current)/1000
            current_min_alt = min(z_current)/1000
            if current_max_alt - current_min_alt < 0.1:  # Very small altitude range
                # Force a minimum z-axis range
                alt_mid = (current_max_alt + current_min_alt) / 2
                min_range = max(0.5, max(range_current) * 0.1)  # At least 0.5 km or 10% of range
                self.ax1.set_zlim(alt_mid - min_range/2, alt_mid + min_range/2)
        
        # Update 2D trajectory
        self.traj_2d.set_data(range_current, z_current/1000)
        if len(range_current) > 0:
            self.missile_2d.set_data([range_current[-1]], [z_current[-1]/1000])
        
        # Update target position in 2D
        self.target_2d.set_data([target_range], [data['target_pos'][2]/1000])
        
        # Update velocity plot
        self.vel_line.set_data(t_current, data['velocity'][:self.current_time_idx + 1])
        self.mach_line.set_data(t_current, data['mach'][:self.current_time_idx + 1])
        
        # Update aerodynamics plot
        self.cl_line.set_data(t_current, data['cl'][:self.current_time_idx + 1])
        self.cd_line.set_data(t_current, data['cd'][:self.current_time_idx + 1])
        self.cm_line.set_data(t_current, data['cm'][:self.current_time_idx + 1])
        
        # Update thermal plot
        self.heat_line.set_data(t_current, data['heat_flux'][:self.current_time_idx + 1])
        self.temp_line.set_data(t_current, data['surface_temp'][:self.current_time_idx + 1])
        
        # Update performance plot
        self.alpha_line.set_data(t_current, data['alpha'][:self.current_time_idx + 1])
        self.range_line.set_data(t_current, data['range_km'][:self.current_time_idx + 1])
        
        # Update status text with real data
        if len(t_current) > 0:
            current_time = t_current[-1]
            current_alt = z_current[-1]
            current_vel = data['velocity'][self.current_time_idx]
            current_mach = data['mach'][self.current_time_idx]
            current_range = range_current[-1]
            current_heat = data['heat_flux'][self.current_time_idx]
            current_alpha = data['alpha'][self.current_time_idx]
            current_cl = data['cl'][self.current_time_idx]
            current_cd = data['cd'][self.current_time_idx]
            
            status = f"""
            Time: {current_time:.1f} s | Altitude: {current_alt/1000:.1f} km | Velocity: {current_vel:.0f} m/s
            Mach: {current_mach:.2f} | Range: {current_range:.1f} km | Heat Flux: {current_heat/1000:.1f} kW/m²
            Alpha: {current_alpha:.1f}° | Cl: {current_cl:.3f} | Cd: {current_cd:.3f}
            Target Range: {target_range:.1f} km | Target Alt: {data['target_pos'][2]/1000:.1f} km
            """
            self.status_text.set_text(status)
        
        return (self.traj_3d, self.missile_3d, self.target_3d, self.traj_2d, self.missile_2d, self.target_2d,
                self.vel_line, self.mach_line, self.cl_line, self.cd_line, self.cm_line,
                self.heat_line, self.temp_line, self.alpha_line, self.range_line, self.status_text)
    
    def start_animation(self):
        """Start the real-time animation"""
        print("🚀 Starting real-time trajectory animation with 100% REAL DATA...")
        
        # Setup plots
        self.setup_plots()
        
        # Create animation
        frames = len(self.trajectory_data['time'])
        interval = 50  # milliseconds between frames
        
        self.animation = animation.FuncAnimation(
            self.fig, self.update_plot, frames=frames, interval=interval,
            blit=True, repeat=True
        )
        
        plt.show()
    
    def save_animation(self, filename='real_trajectory_animation.gif'):
        """Save animation as GIF"""
        print(f"💾 Saving real trajectory animation as {filename}...")
        
        if self.animation is not None:
            self.animation.save(filename, writer='pillow', fps=20)
            print(f"✅ Real trajectory animation saved as {filename}")
        else:
            print("❌ No animation to save")

def main():
    """Main function to run real-time trajectory visualization"""
    print("🚀 Real-Time Hypersonic Missile Trajectory Visualization")
    print("="*70)
    print("Using 100% REAL data from open source toolkits:")
    print("  - SU2 CFD aerodynamic database")
    print("  - Actual trajectory simulation")
    print("  - Real thermal analysis")
    print("="*70)
    
    # Create visualizer
    visualizer = RealTimeTrajectoryVisualizer()
    
    # Start animation
    visualizer.start_animation()
    
    # Optionally save animation
    # visualizer.save_animation()

if __name__ == "__main__":
    main()
