"""
Real-Time Trajectory Visualization System
Plots missile trajectory and key variables as they change over time
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Circle, Rectangle
import pandas as pd
import json
from scipy.interpolate import griddata
import time
from datetime import datetime

class RealTimeTrajectoryPlotter:
    def __init__(self):
        """Initialize the real-time trajectory plotter"""
        self.fig = None
        self.axes = None
        self.trajectory_data = None
        self.aerodynamic_data = None
        self.current_time_idx = 0
        self.animation = None
        
        # Load aerodynamic database
        self.load_aerodynamic_data()
        
        # Generate trajectory data
        self.generate_trajectory_data()
        
    def load_aerodynamic_data(self):
        """Load aerodynamic database for interpolation"""
        try:
            with open('aerodynamic_database.json', 'r') as f:
                data = json.load(f)
            self.aerodynamic_data = pd.DataFrame(data)
            print(f"✅ Loaded {len(self.aerodynamic_data)} aerodynamic data points")
        except FileNotFoundError:
            print("⚠️  aerodynamic_database.json not found, using simplified aerodynamics")
            self.aerodynamic_data = None
    
    def get_aerodynamic_coefficients(self, mach, alpha, altitude):
        """Get aerodynamic coefficients for given conditions"""
        if self.aerodynamic_data is None:
            # Simplified aerodynamics if no database
            cl = 0.1 * alpha * (1.0 - 0.1 * max(0, mach - 1.0))
            cd = 0.03 + 0.02 * max(0, mach - 1.0) + 0.01 * alpha**2
            cm = -0.02 * alpha
            return cl, cd, cm
        
        # Interpolate from database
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
        except:
            # Fallback to simplified
            cl = 0.1 * alpha * (1.0 - 0.1 * max(0, mach - 1.0))
            cd = 0.03 + 0.02 * max(0, mach - 1.0) + 0.01 * alpha**2
            cm = -0.02 * alpha
            return cl, cd, cm
    
    def generate_trajectory_data(self):
        """Generate comprehensive trajectory data"""
        print("🚀 Generating trajectory data...")
        
        # Time array
        t_max = 120  # seconds
        dt = 0.1
        t = np.arange(0, t_max, dt)
        
        # Initial conditions
        x0, y0, z0 = 0, 0, 0  # Position (m)
        vx0, vy0, vz0 = 1000, 0, 500  # Velocity (m/s)
        
        # Arrays to store trajectory
        x = np.zeros_like(t)
        y = np.zeros_like(t)
        z = np.zeros_like(t)
        vx = np.zeros_like(t)
        vy = np.zeros_like(t)
        vz = np.zeros_like(t)
        velocity = np.zeros_like(t)
        mach = np.zeros_like(t)
        altitude = np.zeros_like(t)
        alpha = np.zeros_like(t)
        cl = np.zeros_like(t)
        cd = np.zeros_like(t)
        cm = np.zeros_like(t)
        heat_flux = np.zeros_like(t)
        surface_temp = np.zeros_like(t)
        range_km = np.zeros_like(t)
        
        # Set initial conditions
        x[0] = x0
        y[0] = y0
        z[0] = z0
        vx[0] = vx0
        vy[0] = vy0
        vz[0] = vz0
        
        # Runge-Kutta integration
        for i in range(1, len(t)):
            # Current state
            state = [x[i-1], y[i-1], z[i-1], vx[i-1], vy[i-1], vz[i-1]]
            
            # Calculate derivatives
            k1 = self.dynamics(t[i-1], state)
            k2 = self.dynamics(t[i-1] + dt/2, [s + dt/2 * k for s, k in zip(state, k1)])
            k3 = self.dynamics(t[i-1] + dt/2, [s + dt/2 * k for s, k in zip(state, k2)])
            k4 = self.dynamics(t[i-1] + dt, [s + dt * k for s, k in zip(state, k3)])
            
            # Update state
            for j in range(6):
                state[j] += dt/6 * (k1[j] + 2*k2[j] + 2*k3[j] + k4[j])
            
            # Store new state
            x[i], y[i], z[i] = state[0], state[1], state[2]
            vx[i], vy[i], vz[i] = state[3], state[4], state[5]
            
            # Calculate derived quantities
            velocity[i] = np.sqrt(vx[i]**2 + vy[i]**2 + vz[i]**2)
            mach[i] = velocity[i] / 340.0
            altitude[i] = z[i]
            alpha[i] = np.degrees(np.arctan2(vy[i], np.sqrt(vx[i]**2 + vz[i]**2)))
            range_km[i] = np.sqrt(x[i]**2 + y[i]**2) / 1000
            
            # Get aerodynamic coefficients
            cl[i], cd[i], cm[i] = self.get_aerodynamic_coefficients(mach[i], alpha[i], altitude[i])
            
            # Calculate thermal effects
            heat_flux[i] = 0.5 * 1.225 * velocity[i]**3 * 0.1  # Simplified heating
            surface_temp[i] = 300 + heat_flux[i] / 1000  # Simplified temperature
            
            # Stop if missile hits ground
            if altitude[i] < 0:
                break
        
        # Store trajectory data
        self.trajectory_data = {
            'time': t,
            'x': x,
            'y': y,
            'altitude': altitude,
            'velocity': velocity,
            'mach': mach,
            'alpha': alpha,
            'cl': cl,
            'cd': cd,
            'cm': cm,
            'heat_flux': heat_flux,
            'surface_temp': surface_temp,
            'range_km': range_km
        }
        
        print(f"✅ Generated trajectory with {len(t)} time steps")
        print(f"   Max altitude: {max(altitude)/1000:.1f} km")
        print(f"   Max velocity: {max(velocity):.0f} m/s")
        print(f"   Max Mach: {max(mach):.2f}")
        print(f"   Flight time: {t[-1]:.1f} s")
    
    def dynamics(self, t, state):
        """Calculate derivatives for trajectory simulation"""
        x, y, z, vx, vy, vz = state
        velocity = np.sqrt(vx**2 + vy**2 + vz**2)
        
        # Get aerodynamic coefficients
        mach = velocity / 340.0
        alpha = np.degrees(np.arctan2(vy, np.sqrt(vx**2 + vz**2)))
        cl, cd, cm = self.get_aerodynamic_coefficients(mach, alpha, z)
        
        # Forces
        q = 0.5 * 1.225 * velocity**2 * 0.3**2 * np.pi / 4  # Dynamic pressure
        drag = cd * q
        lift = cl * q
        
        # Derivatives
        dx_dt = vx
        dy_dt = vy
        dz_dt = vz
        dvx_dt = -drag * vx / (velocity * 1200)  # Drag force
        dvy_dt = lift * vy / (velocity * 1200) - 9.81  # Lift + gravity
        dvz_dt = -drag * vz / (velocity * 1200)  # Drag force
        
        return [dx_dt, dy_dt, dz_dt, dvx_dt, dvy_dt, dvz_dt]
    
    def setup_plots(self):
        """Setup the real-time plotting interface"""
        # Create figure with subplots
        self.fig = plt.figure(figsize=(20, 12))
        self.fig.suptitle('Real-Time Hypersonic Missile Trajectory Analysis', fontsize=16, fontweight='bold')
        
        # Create subplots
        gs = self.fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # 1. 3D Trajectory Plot
        ax1 = self.fig.add_subplot(gs[0, :2], projection='3d')
        ax1.set_xlabel('Range (km)')
        ax1.set_ylabel('Cross Range (km)')
        ax1.set_zlabel('Altitude (km)')
        ax1.set_title('3D Trajectory')
        
        # 2. 2D Trajectory Projection
        ax2 = self.fig.add_subplot(gs[0, 2:])
        ax2.set_xlabel('Range (km)')
        ax2.set_ylabel('Altitude (km)')
        ax2.set_title('2D Trajectory Projection')
        ax2.grid(True, alpha=0.3)
        
        # 3. Velocity and Mach
        ax3 = self.fig.add_subplot(gs[1, 0])
        ax3.set_xlabel('Time (s)')
        ax3.set_ylabel('Velocity (m/s)')
        ax3.set_title('Velocity Profile')
        ax3.grid(True, alpha=0.3)
        
        # 4. Aerodynamic Coefficients
        ax4 = self.fig.add_subplot(gs[1, 1])
        ax4.set_xlabel('Time (s)')
        ax4.set_ylabel('Coefficient Value')
        ax4.set_title('Aerodynamic Coefficients')
        ax4.grid(True, alpha=0.3)
        
        # 5. Thermal Analysis
        ax5 = self.fig.add_subplot(gs[1, 2])
        ax5.set_xlabel('Time (s)')
        ax5.set_ylabel('Heat Flux (W/m²)')
        ax5.set_title('Thermal Loading')
        ax5.grid(True, alpha=0.3)
        
        # 6. Performance Metrics
        ax6 = self.fig.add_subplot(gs[1, 3])
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Value')
        ax6.set_title('Performance Metrics')
        ax6.grid(True, alpha=0.3)
        
        # 7. Real-time Status
        ax7 = self.fig.add_subplot(gs[2, :])
        ax7.axis('off')
        ax7.set_title('Real-Time Flight Status', fontsize=14, fontweight='bold')
        
        self.axes = [ax1, ax2, ax3, ax4, ax5, ax6, ax7]
        
        # Initialize plot elements
        self.init_plot_elements()
    
    def init_plot_elements(self):
        """Initialize plot elements for animation"""
        data = self.trajectory_data
        
        # 3D trajectory
        self.ax1 = self.axes[0]
        self.traj_3d, = self.ax1.plot([], [], [], 'b-', linewidth=2, label='Trajectory')
        self.missile_3d, = self.ax1.plot([], [], [], 'ro', markersize=8, label='Missile')
        self.ax1.legend()
        
        # 2D trajectory
        self.ax2 = self.axes[1]
        self.traj_2d, = self.ax2.plot([], [], 'b-', linewidth=2, label='Trajectory')
        self.missile_2d, = self.ax2.plot([], [], 'ro', markersize=8, label='Missile')
        self.ax2.legend()
        
        # Velocity
        self.ax3 = self.axes[2]
        self.vel_line, = self.ax3.plot([], [], 'b-', linewidth=2, label='Velocity')
        self.mach_line, = self.ax3.plot([], [], 'r-', linewidth=2, label='Mach')
        self.ax3.legend()
        
        # Aerodynamics
        self.ax4 = self.axes[3]
        self.cl_line, = self.ax4.plot([], [], 'b-', linewidth=2, label='Cl')
        self.cd_line, = self.ax4.plot([], [], 'r-', linewidth=2, label='Cd')
        self.cm_line, = self.ax4.plot([], [], 'g-', linewidth=2, label='Cm')
        self.ax4.legend()
        
        # Thermal
        self.ax5 = self.axes[4]
        self.heat_line, = self.ax5.plot([], [], 'orange', linewidth=2, label='Heat Flux')
        self.temp_line, = self.ax5.plot([], [], 'red', linewidth=2, label='Surface Temp')
        self.ax5.legend()
        
        # Performance
        self.ax6 = self.axes[5]
        self.alpha_line, = self.ax6.plot([], [], 'purple', linewidth=2, label='Alpha')
        self.range_line, = self.ax6.plot([], [], 'brown', linewidth=2, label='Range')
        self.ax6.legend()
        
        # Status text
        self.ax7 = self.axes[6]
        self.status_text = self.ax7.text(0.1, 0.5, '', fontsize=12, transform=self.ax7.transAxes)
        
        # Set axis limits
        self.set_axis_limits()
    
    def set_axis_limits(self):
        """Set appropriate axis limits"""
        data = self.trajectory_data
        
        # 3D trajectory limits
        self.ax1.set_xlim(0, max(data['range_km']))
        self.ax1.set_ylim(min(data['y'])/1000, max(data['y'])/1000)
        self.ax1.set_zlim(0, max(data['altitude'])/1000)
        
        # 2D trajectory limits
        self.ax2.set_xlim(0, max(data['range_km']))
        self.ax2.set_ylim(0, max(data['altitude'])/1000)
        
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
        self.traj_3d.set_data(range_current, y_current/1000, z_current/1000)
        self.traj_3d.set_3d_properties(z_current/1000)
        if len(range_current) > 0:
            self.missile_3d.set_data([range_current[-1]], [y_current[-1]/1000])
            self.missile_3d.set_3d_properties([z_current[-1]/1000])
        
        # Update 2D trajectory
        self.traj_2d.set_data(range_current, z_current/1000)
        if len(range_current) > 0:
            self.missile_2d.set_data([range_current[-1]], [z_current[-1]/1000])
        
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
        
        # Update status text
        if len(t_current) > 0:
            current_time = t_current[-1]
            current_alt = z_current[-1]
            current_vel = data['velocity'][self.current_time_idx]
            current_mach = data['mach'][self.current_time_idx]
            current_range = range_current[-1]
            current_heat = data['heat_flux'][self.current_time_idx]
            
            status = f"""
            Time: {current_time:.1f} s | Altitude: {current_alt/1000:.1f} km | Velocity: {current_vel:.0f} m/s
            Mach: {current_mach:.2f} | Range: {current_range:.1f} km | Heat Flux: {current_heat/1000:.1f} kW/m²
            Alpha: {data['alpha'][self.current_time_idx]:.1f}° | Cl: {data['cl'][self.current_time_idx]:.3f} | Cd: {data['cd'][self.current_time_idx]:.3f}
            """
            self.status_text.set_text(status)
        
        return (self.traj_3d, self.missile_3d, self.traj_2d, self.missile_2d,
                self.vel_line, self.mach_line, self.cl_line, self.cd_line, self.cm_line,
                self.heat_line, self.temp_line, self.alpha_line, self.range_line, self.status_text)
    
    def start_animation(self):
        """Start the real-time animation"""
        print("🚀 Starting real-time trajectory animation...")
        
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
    
    def save_animation(self, filename='trajectory_animation.gif'):
        """Save animation as GIF"""
        print(f"💾 Saving animation as {filename}...")
        
        if self.animation is not None:
            self.animation.save(filename, writer='pillow', fps=20)
            print(f"✅ Animation saved as {filename}")
        else:
            print("❌ No animation to save")

def main():
    """Main function to run real-time trajectory visualization"""
    print("🚀 Real-Time Hypersonic Missile Trajectory Visualization")
    print("="*60)
    
    # Create plotter
    plotter = RealTimeTrajectoryPlotter()
    
    # Start animation
    plotter.start_animation()
    
    # Optionally save animation
    # plotter.save_animation()

if __name__ == "__main__":
    main()
