"""
Live Trajectory Monitoring System
Real-time plotting of missile trajectory and variables as they evolve
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import json
import time
from datetime import datetime
import threading

class LiveTrajectoryMonitor:
    def __init__(self):
        """Initialize the live trajectory monitor"""
        self.fig = None
        self.axes = None
        self.trajectory_data = None
        self.aerodynamic_data = None
        self.is_running = False
        self.current_time = 0
        self.update_interval = 0.1  # seconds
        
        # Load aerodynamic database
        self.load_aerodynamic_data()
        
        # Initialize trajectory data
        self.init_trajectory_data()
        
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
            # Simplified aerodynamics
            cl = 0.1 * alpha * (1.0 - 0.1 * max(0, mach - 1.0))
            cd = 0.03 + 0.02 * max(0, mach - 1.0) + 0.01 * alpha**2
            cm = -0.02 * alpha
            return cl, cd, cm
        
        # Interpolate from database
        try:
            mach_diff = np.abs(self.aerodynamic_data['mach'] - mach)
            alpha_diff = np.abs(self.aerodynamic_data['alpha'] - alpha)
            alt_diff = np.abs(self.aerodynamic_data['altitude'] - altitude)
            
            total_diff = mach_diff + alpha_diff + alt_diff
            weights = 1.0 / (total_diff + 1e-6)
            
            cl = np.average(self.aerodynamic_data['cl'], weights=weights)
            cd = np.average(self.aerodynamic_data['cd'], weights=weights)
            cm = np.average(self.aerodynamic_data['cm'], weights=weights)
            
            return cl, cd, cm
        except:
            cl = 0.1 * alpha * (1.0 - 0.1 * max(0, mach - 1.0))
            cd = 0.03 + 0.02 * max(0, mach - 1.0) + 0.01 * alpha**2
            cm = -0.02 * alpha
            return cl, cd, cm
    
    def init_trajectory_data(self):
        """Initialize trajectory data storage"""
        max_points = 10000
        self.trajectory_data = {
            'time': np.zeros(max_points),
            'x': np.zeros(max_points),
            'y': np.zeros(max_points),
            'altitude': np.zeros(max_points),
            'velocity': np.zeros(max_points),
            'mach': np.zeros(max_points),
            'alpha': np.zeros(max_points),
            'cl': np.zeros(max_points),
            'cd': np.zeros(max_points),
            'cm': np.zeros(max_points),
            'heat_flux': np.zeros(max_points),
            'surface_temp': np.zeros(max_points),
            'range_km': np.zeros(max_points)
        }
        self.data_index = 0
        self.max_points = max_points
    
    def add_data_point(self, t, x, y, z, vx, vy, vz):
        """Add a new data point to the trajectory"""
        if self.data_index >= self.max_points:
            # Shift data to make room
            for key in self.trajectory_data:
                self.trajectory_data[key] = np.roll(self.trajectory_data[key], -1)
            self.data_index = self.max_points - 1
        
        # Calculate derived quantities
        velocity = np.sqrt(vx**2 + vy**2 + vz**2)
        mach = velocity / 340.0
        alpha = np.degrees(np.arctan2(vy, np.sqrt(vx**2 + vz**2)))
        range_km = np.sqrt(x**2 + y**2) / 1000
        
        # Get aerodynamic coefficients
        cl, cd, cm = self.get_aerodynamic_coefficients(mach, alpha, z)
        
        # Calculate thermal effects
        heat_flux = 0.5 * 1.225 * velocity**3 * 0.1
        surface_temp = 300 + heat_flux / 1000
        
        # Store data
        self.trajectory_data['time'][self.data_index] = t
        self.trajectory_data['x'][self.data_index] = x
        self.trajectory_data['y'][self.data_index] = y
        self.trajectory_data['altitude'][self.data_index] = z
        self.trajectory_data['velocity'][self.data_index] = velocity
        self.trajectory_data['mach'][self.data_index] = mach
        self.trajectory_data['alpha'][self.data_index] = alpha
        self.trajectory_data['cl'][self.data_index] = cl
        self.trajectory_data['cd'][self.data_index] = cd
        self.trajectory_data['cm'][self.data_index] = cm
        self.trajectory_data['heat_flux'][self.data_index] = heat_flux
        self.trajectory_data['surface_temp'][self.data_index] = surface_temp
        self.trajectory_data['range_km'][self.data_index] = range_km
        
        self.data_index += 1
    
    def setup_plots(self):
        """Setup the live plotting interface"""
        plt.ion()  # Turn on interactive mode
        
        self.fig = plt.figure(figsize=(20, 12))
        self.fig.suptitle('Live Hypersonic Missile Trajectory Monitor', fontsize=16, fontweight='bold')
        
        # Create subplots
        gs = self.fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # 1. 3D Trajectory
        ax1 = self.fig.add_subplot(gs[0, :2], projection='3d')
        ax1.set_xlabel('Range (km)')
        ax1.set_ylabel('Cross Range (km)')
        ax1.set_zlabel('Altitude (km)')
        ax1.set_title('3D Trajectory')
        
        # 2. 2D Trajectory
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
        
        # 7. Live Status
        ax7 = self.fig.add_subplot(gs[2, :])
        ax7.axis('off')
        ax7.set_title('Live Flight Status', fontsize=14, fontweight='bold')
        
        self.axes = [ax1, ax2, ax3, ax4, ax5, ax6, ax7]
        
        # Initialize plot elements
        self.init_plot_elements()
        
        plt.tight_layout()
        plt.show()
    
    def init_plot_elements(self):
        """Initialize plot elements"""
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
    
    def update_plots(self):
        """Update all plots with current data"""
        if self.data_index == 0:
            return
        
        # Get current data
        data = self.trajectory_data
        current_idx = min(self.data_index, self.max_points)
        
        # Get valid data
        t = data['time'][:current_idx]
        x = data['x'][:current_idx]
        y = data['y'][:current_idx]
        z = data['altitude'][:current_idx]
        range_km = data['range_km'][:current_idx]
        
        # Update 3D trajectory
        self.traj_3d.set_data(range_km, y/1000, z/1000)
        self.traj_3d.set_3d_properties(z/1000)
        if len(range_km) > 0:
            self.missile_3d.set_data([range_km[-1]], [y[-1]/1000])
            self.missile_3d.set_3d_properties([z[-1]/1000])
        
        # Update 2D trajectory
        self.traj_2d.set_data(range_km, z/1000)
        if len(range_km) > 0:
            self.missile_2d.set_data([range_km[-1]], [z[-1]/1000])
        
        # Update velocity plot
        self.vel_line.set_data(t, data['velocity'][:current_idx])
        self.mach_line.set_data(t, data['mach'][:current_idx])
        
        # Update aerodynamics plot
        self.cl_line.set_data(t, data['cl'][:current_idx])
        self.cd_line.set_data(t, data['cd'][:current_idx])
        self.cm_line.set_data(t, data['cm'][:current_idx])
        
        # Update thermal plot
        self.heat_line.set_data(t, data['heat_flux'][:current_idx])
        self.temp_line.set_data(t, data['surface_temp'][:current_idx])
        
        # Update performance plot
        self.alpha_line.set_data(t, data['alpha'][:current_idx])
        self.range_line.set_data(t, data['range_km'][:current_idx])
        
        # Update status text
        if len(t) > 0:
            current_time = t[-1]
            current_alt = z[-1]
            current_vel = data['velocity'][current_idx-1]
            current_mach = data['mach'][current_idx-1]
            current_range = range_km[-1]
            current_heat = data['heat_flux'][current_idx-1]
            
            status = f"""
            Time: {current_time:.1f} s | Altitude: {current_alt/1000:.1f} km | Velocity: {current_vel:.0f} m/s
            Mach: {current_mach:.2f} | Range: {current_range:.1f} km | Heat Flux: {current_heat/1000:.1f} kW/m²
            Alpha: {data['alpha'][current_idx-1]:.1f}° | Cl: {data['cl'][current_idx-1]:.3f} | Cd: {data['cd'][current_idx-1]:.3f}
            Data Points: {current_idx} | Update Rate: {1/self.update_interval:.1f} Hz
            """
            self.status_text.set_text(status)
        
        # Update display
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
    
    def run_trajectory_simulation(self):
        """Run the trajectory simulation with live plotting"""
        print("🚀 Starting live trajectory simulation...")
        
        # Setup plots
        self.setup_plots()
        
        # Initial conditions
        x, y, z = 0, 0, 0
        vx, vy, vz = 1000, 0, 500
        t = 0
        dt = 0.1
        
        self.is_running = True
        
        # Add initial point
        self.add_data_point(t, x, y, z, vx, vy, vz)
        
        # Simulation loop
        while self.is_running and z >= 0 and t < 120:
            # Calculate derivatives
            velocity = np.sqrt(vx**2 + vy**2 + vz**2)
            mach = velocity / 340.0
            alpha = np.degrees(np.arctan2(vy, np.sqrt(vx**2 + vz**2)))
            cl, cd, cm = self.get_aerodynamic_coefficients(mach, alpha, z)
            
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
            
            # Update state (Euler integration for simplicity)
            x += dx_dt * dt
            y += dy_dt * dt
            z += dz_dt * dt
            vx += dvx_dt * dt
            vy += dvy_dt * dt
            vz += dvz_dt * dt
            t += dt
            
            # Add data point
            self.add_data_point(t, x, y, z, vx, vy, vz)
            
            # Update plots periodically
            if int(t / self.update_interval) > int((t - dt) / self.update_interval):
                self.update_plots()
            
            # Small delay to control update rate
            time.sleep(0.01)
        
        print("✅ Trajectory simulation completed")
        self.is_running = False
    
    def start_monitoring(self):
        """Start the live monitoring system"""
        print("🚀 Starting Live Trajectory Monitoring")
        print("="*60)
        
        # Run simulation in main thread for better plotting
        self.run_trajectory_simulation()
        
        # Keep plot open
        plt.ioff()
        plt.show()

def main():
    """Main function to run live trajectory monitoring"""
    monitor = LiveTrajectoryMonitor()
    monitor.start_monitoring()

if __name__ == "__main__":
    main()
