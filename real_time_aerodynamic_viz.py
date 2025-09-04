"""
Real-Time Aerodynamic Data Visualization
Shows how aerodynamic variables change over time using existing database
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import pandas as pd
import json
import time
from scipy.interpolate import griddata

class RealTimeAerodynamicVisualizer:
    def __init__(self):
        """Initialize real-time aerodynamic visualizer"""
        self.fig = None
        self.axes = None
        self.aerodynamic_data = None
        self.flight_path = None
        self.current_time_idx = 0
        self.animation = None
        
        # Load existing aerodynamic database
        self.load_aerodynamic_data()
        
        # Generate flight path through the data space
        self.generate_flight_path()
        
    def load_aerodynamic_data(self):
        """Load existing aerodynamic database"""
        try:
            with open('aerodynamic_database.json', 'r') as f:
                data = json.load(f)
            self.aerodynamic_data = pd.DataFrame(data)
            print(f"✅ Loaded {len(self.aerodynamic_data)} aerodynamic data points")
            print(f"   Mach range: {self.aerodynamic_data['mach'].min():.1f} - {self.aerodynamic_data['mach'].max():.1f}")
            print(f"   Alpha range: {self.aerodynamic_data['alpha'].min():.1f}° - {self.aerodynamic_data['alpha'].max():.1f}°")
            print(f"   Altitude range: {self.aerodynamic_data['altitude'].min():.0f} - {self.aerodynamic_data['altitude'].max():.0f} m")
        except FileNotFoundError:
            print("❌ aerodynamic_database.json not found!")
            print("   Run main.py first to generate aerodynamic data")
            return
    
    def generate_flight_path(self):
        """Generate a realistic flight path through the data space"""
        print("🚀 Generating flight path through aerodynamic data space...")
        
        # Create a realistic flight scenario
        t_max = 120  # seconds
        dt = 0.5
        t = np.arange(0, t_max, dt)
        
        # Flight phases: launch, acceleration, cruise, maneuver, descent
        n_points = len(t)
        
        # Phase 1: Launch and acceleration (0-20s)
        phase1_end = int(20/dt)
        mach_phase1 = np.linspace(0.5, 3.0, phase1_end)
        alpha_phase1 = np.linspace(0, 5, phase1_end)
        alt_phase1 = np.linspace(0, 10000, phase1_end)
        
        # Phase 2: Supersonic acceleration (20-40s)
        phase2_end = int(40/dt)
        mach_phase2 = np.linspace(3.0, 6.0, phase2_end - phase1_end)
        alpha_phase2 = np.linspace(5, 2, phase2_end - phase1_end)
        alt_phase2 = np.linspace(10000, 25000, phase2_end - phase1_end)
        
        # Phase 3: Hypersonic cruise (40-80s)
        phase3_end = int(80/dt)
        mach_phase3 = np.linspace(6.0, 8.0, phase3_end - phase2_end)
        alpha_phase3 = np.linspace(2, 8, phase3_end - phase2_end)
        alt_phase3 = np.linspace(25000, 40000, phase3_end - phase2_end)
        
        # Phase 4: Maneuvering (80-100s)
        phase4_end = int(100/dt)
        mach_phase4 = np.linspace(8.0, 7.0, phase4_end - phase3_end)
        alpha_phase4 = np.linspace(8, 15, phase4_end - phase3_end)
        alt_phase4 = np.linspace(40000, 35000, phase4_end - phase3_end)
        
        # Phase 5: Descent (100-120s)
        phase5_end = int(120/dt)
        mach_phase5 = np.linspace(7.0, 4.0, phase5_end - phase4_end)
        alpha_phase5 = np.linspace(15, 10, phase5_end - phase4_end)
        alt_phase5 = np.linspace(35000, 20000, phase5_end - phase4_end)
        
        # Combine all phases
        mach = np.concatenate([mach_phase1, mach_phase2, mach_phase3, mach_phase4, mach_phase5])
        alpha = np.concatenate([alpha_phase1, alpha_phase2, alpha_phase3, alpha_phase4, alpha_phase5])
        altitude = np.concatenate([alt_phase1, alt_phase2, alt_phase3, alt_phase4, alt_phase5])
        
        # Ensure we have the right number of points
        mach = mach[:n_points]
        alpha = alpha[:n_points]
        altitude = altitude[:n_points]
        
        # Calculate derived quantities
        velocity = mach * 340.0  # Speed of sound at sea level
        range_km = np.cumsum(velocity * dt) / 1000  # Cumulative range
        
        # Get aerodynamic coefficients for each point
        cl_values = []
        cd_values = []
        cm_values = []
        
        for i in range(len(t)):
            mach_val = mach[i]
            alpha_val = alpha[i]
            alt_val = altitude[i]
            
            cl, cd, cm = self.get_aerodynamic_coefficients(mach_val, alpha_val, alt_val)
            cl_values.append(cl)
            cd_values.append(cd)
            cm_values.append(cm)
        
        # Calculate thermal effects
        heat_flux = []
        surface_temp = []
        for i in range(len(t)):
            # Simplified thermal calculation
            q = 0.5 * 1.225 * velocity[i]**3 * 0.1
            heat_flux.append(q)
            surface_temp.append(300 + q / 1000)
        
        # Store flight path data
        self.flight_path = {
            'time': t,
            'mach': mach,
            'alpha': alpha,
            'altitude': altitude,
            'velocity': velocity,
            'range_km': range_km,
            'cl': cl_values,
            'cd': cd_values,
            'cm': cm_values,
            'heat_flux': heat_flux,
            'surface_temp': surface_temp
        }
        
        print(f"✅ Generated flight path with {len(t)} time steps")
        print(f"   Max Mach: {max(mach):.2f}")
        print(f"   Max altitude: {max(altitude)/1000:.1f} km")
        print(f"   Flight time: {t[-1]:.1f} s")
    
    def get_aerodynamic_coefficients(self, mach, alpha, altitude):
        """Get aerodynamic coefficients from database"""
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
    
    def setup_plots(self):
        """Setup the real-time plotting interface"""
        # Create figure with subplots
        self.fig = plt.figure(figsize=(20, 12))
        self.fig.suptitle('Real-Time Hypersonic Missile Aerodynamic Analysis', 
                         fontsize=16, fontweight='bold')
        
        # Create subplots
        gs = self.fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # 1. Flight Path in Mach-Alpha Space
        ax1 = self.fig.add_subplot(gs[0, 0])
        ax1.set_xlabel('Mach Number')
        ax1.set_ylabel('Angle of Attack (°)')
        ax1.set_title('Flight Path: Mach vs Alpha')
        ax1.grid(True, alpha=0.3)
        
        # 2. Flight Path in Altitude-Range Space
        ax2 = self.fig.add_subplot(gs[0, 1])
        ax2.set_xlabel('Range (km)')
        ax2.set_ylabel('Altitude (km)')
        ax2.set_title('Flight Path: Altitude vs Range')
        ax2.grid(True, alpha=0.3)
        
        # 3. Velocity Profile
        ax3 = self.fig.add_subplot(gs[0, 2])
        ax3.set_xlabel('Time (s)')
        ax3.set_ylabel('Velocity (m/s)')
        ax3.set_title('Velocity Profile')
        ax3.grid(True, alpha=0.3)
        
        # 4. Mach Number Profile
        ax4 = self.fig.add_subplot(gs[0, 3])
        ax4.set_xlabel('Time (s)')
        ax4.set_ylabel('Mach Number')
        ax4.set_title('Mach Number Profile')
        ax4.grid(True, alpha=0.3)
        
        # 5. Aerodynamic Coefficients
        ax5 = self.fig.add_subplot(gs[1, 0])
        ax5.set_xlabel('Time (s)')
        ax5.set_ylabel('Coefficient Value')
        ax5.set_title('Aerodynamic Coefficients')
        ax5.grid(True, alpha=0.3)
        
        # 6. Lift-to-Drag Ratio
        ax6 = self.fig.add_subplot(gs[1, 1])
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('L/D Ratio')
        ax6.set_title('Lift-to-Drag Ratio')
        ax6.grid(True, alpha=0.3)
        
        # 7. Thermal Analysis
        ax7 = self.fig.add_subplot(gs[1, 2])
        ax7.set_xlabel('Time (s)')
        ax7.set_ylabel('Heat Flux (W/m²)')
        ax7.set_title('Thermal Loading')
        ax7.grid(True, alpha=0.3)
        
        # 8. Surface Temperature
        ax8 = self.fig.add_subplot(gs[1, 3])
        ax8.set_xlabel('Time (s)')
        ax8.set_ylabel('Temperature (K)')
        ax8.set_title('Surface Temperature')
        ax8.grid(True, alpha=0.3)
        
        # 9. 3D Flight Path
        ax9 = self.fig.add_subplot(gs[2, :2], projection='3d')
        ax9.set_xlabel('Range (km)')
        ax9.set_ylabel('Altitude (km)')
        ax9.set_zlabel('Mach Number')
        ax9.set_title('3D Flight Path')
        
        # 10. Real-time Status
        ax10 = self.fig.add_subplot(gs[2, 2:])
        ax10.axis('off')
        ax10.set_title('Real-Time Flight Status', fontsize=14, fontweight='bold')
        
        self.axes = [ax1, ax2, ax3, ax4, ax5, ax6, ax7, ax8, ax9, ax10]
        
        # Initialize plot elements
        self.init_plot_elements()
    
    def init_plot_elements(self):
        """Initialize plot elements for animation"""
        data = self.flight_path
        
        # 1. Mach-Alpha flight path
        self.ax1 = self.axes[0]
        self.mach_alpha_path, = self.ax1.plot([], [], 'b-', linewidth=2, label='Flight Path')
        self.mach_alpha_current, = self.ax1.plot([], [], 'ro', markersize=8, label='Current Position')
        self.ax1.legend()
        
        # 2. Altitude-Range flight path
        self.ax2 = self.axes[1]
        self.alt_range_path, = self.ax2.plot([], [], 'b-', linewidth=2, label='Flight Path')
        self.alt_range_current, = self.ax2.plot([], [], 'ro', markersize=8, label='Current Position')
        self.ax2.legend()
        
        # 3. Velocity profile
        self.ax3 = self.axes[2]
        self.vel_line, = self.ax3.plot([], [], 'b-', linewidth=2, label='Velocity')
        self.vel_current, = self.ax3.plot([], [], 'ro', markersize=6)
        self.ax3.legend()
        
        # 4. Mach profile
        self.ax4 = self.axes[3]
        self.mach_line, = self.ax4.plot([], [], 'r-', linewidth=2, label='Mach Number')
        self.mach_current, = self.ax4.plot([], [], 'ro', markersize=6)
        self.ax4.legend()
        
        # 5. Aerodynamic coefficients
        self.ax5 = self.axes[4]
        self.cl_line, = self.ax5.plot([], [], 'b-', linewidth=2, label='Cl (Lift)')
        self.cd_line, = self.ax5.plot([], [], 'r-', linewidth=2, label='Cd (Drag)')
        self.cm_line, = self.ax5.plot([], [], 'g-', linewidth=2, label='Cm (Moment)')
        self.ax5.legend()
        
        # 6. Lift-to-Drag ratio
        self.ax6 = self.axes[5]
        self.ld_line, = self.ax6.plot([], [], 'purple', linewidth=2, label='L/D Ratio')
        self.ax6.legend()
        
        # 7. Thermal loading
        self.ax7 = self.axes[6]
        self.heat_line, = self.ax7.plot([], [], 'orange', linewidth=2, label='Heat Flux')
        self.ax7.legend()
        
        # 8. Surface temperature
        self.ax8 = self.axes[7]
        self.temp_line, = self.ax8.plot([], [], 'red', linewidth=2, label='Surface Temp')
        self.ax8.legend()
        
        # 9. 3D flight path
        self.ax9 = self.axes[8]
        self.path_3d, = self.ax9.plot([], [], [], 'b-', linewidth=2, label='Flight Path')
        self.current_3d, = self.ax9.plot([], [], [], 'ro', markersize=8, label='Current Position')
        self.ax9.legend()
        
        # 10. Status text
        self.ax10 = self.axes[9]
        self.status_text = self.ax10.text(0.1, 0.5, '', fontsize=12, transform=self.ax10.transAxes)
        
        # Set axis limits
        self.set_axis_limits()
    
    def set_axis_limits(self):
        """Set appropriate axis limits"""
        data = self.flight_path
        
        # Mach-Alpha limits
        self.ax1.set_xlim(0, max(data['mach']))
        self.ax1.set_ylim(0, max(data['alpha']))
        
        # Altitude-Range limits
        self.ax2.set_xlim(0, max(data['range_km']))
        self.ax2.set_ylim(0, max(data['altitude'])/1000)
        
        # Time-based plots
        t_max = max(data['time'])
        self.ax3.set_xlim(0, t_max)
        self.ax3.set_ylim(0, max(data['velocity']))
        
        self.ax4.set_xlim(0, t_max)
        self.ax4.set_ylim(0, max(data['mach']))
        
        self.ax5.set_xlim(0, t_max)
        self.ax5.set_ylim(min(min(data['cl']), min(data['cd']), min(data['cm'])), 
                         max(max(data['cl']), max(data['cd']), max(data['cm'])))
        
        # L/D ratio
        ld_ratio = [cl/cd if cd > 0 else 0 for cl, cd in zip(data['cl'], data['cd'])]
        self.ax6.set_xlim(0, t_max)
        if max(ld_ratio) > 0:
            self.ax6.set_ylim(0, max(ld_ratio))
        else:
            self.ax6.set_ylim(0, 1)
        
        self.ax7.set_xlim(0, t_max)
        self.ax7.set_ylim(0, max(data['heat_flux']))
        
        self.ax8.set_xlim(0, t_max)
        self.ax8.set_ylim(300, max(data['surface_temp']))
        
        # 3D limits
        self.ax9.set_xlim(0, max(data['range_km']))
        self.ax9.set_ylim(0, max(data['altitude'])/1000)
        self.ax9.set_zlim(0, max(data['mach']))
    
    def update_plot(self, frame):
        """Update plot for animation frame"""
        data = self.flight_path
        
        # Update current time index
        self.current_time_idx = min(frame, len(data['time']) - 1)
        
        # Get current data slice
        t_current = data['time'][:self.current_time_idx + 1]
        mach_current = data['mach'][:self.current_time_idx + 1]
        alpha_current = data['alpha'][:self.current_time_idx + 1]
        alt_current = data['altitude'][:self.current_time_idx + 1]
        range_current = data['range_km'][:self.current_time_idx + 1]
        vel_current = data['velocity'][:self.current_time_idx + 1]
        cl_current = data['cl'][:self.current_time_idx + 1]
        cd_current = data['cd'][:self.current_time_idx + 1]
        cm_current = data['cm'][:self.current_time_idx + 1]
        heat_current = data['heat_flux'][:self.current_time_idx + 1]
        temp_current = data['surface_temp'][:self.current_time_idx + 1]
        
        # Calculate L/D ratio
        ld_ratio = [cl/cd if cd > 0 else 0 for cl, cd in zip(cl_current, cd_current)]
        
        # Update Mach-Alpha plot
        self.mach_alpha_path.set_data(mach_current, alpha_current)
        if len(mach_current) > 0:
            self.mach_alpha_current.set_data([mach_current[-1]], [alpha_current[-1]])
        
        # Update Altitude-Range plot
        self.alt_range_path.set_data(range_current, alt_current/1000)
        if len(range_current) > 0:
            self.alt_range_current.set_data([range_current[-1]], [alt_current[-1]/1000])
        
        # Update velocity plot
        self.vel_line.set_data(t_current, vel_current)
        if len(t_current) > 0:
            self.vel_current.set_data([t_current[-1]], [vel_current[-1]])
        
        # Update Mach plot
        self.mach_line.set_data(t_current, mach_current)
        if len(t_current) > 0:
            self.mach_current.set_data([t_current[-1]], [mach_current[-1]])
        
        # Update aerodynamic coefficients
        self.cl_line.set_data(t_current, cl_current)
        self.cd_line.set_data(t_current, cd_current)
        self.cm_line.set_data(t_current, cm_current)
        
        # Update L/D ratio
        self.ld_line.set_data(t_current, ld_ratio)
        
        # Update thermal plots
        self.heat_line.set_data(t_current, heat_current)
        self.temp_line.set_data(t_current, temp_current)
        
        # Update 3D flight path - fix the 3D plotting
        if len(range_current) > 0:
            self.path_3d.set_data_3d(range_current, alt_current/1000, mach_current)
            self.current_3d.set_data_3d([range_current[-1]], [alt_current[-1]/1000], [mach_current[-1]])
        
        # Update status text
        if len(t_current) > 0:
            current_time = t_current[-1]
            current_mach = mach_current[-1]
            current_alpha = alpha_current[-1]
            current_alt = alt_current[-1]
            current_range = range_current[-1]
            current_vel = vel_current[-1]
            current_cl = cl_current[-1]
            current_cd = cd_current[-1]
            current_ld = ld_ratio[-1]
            current_heat = heat_current[-1]
            
            status = f"""
            Time: {current_time:.1f} s | Mach: {current_mach:.2f} | Alpha: {current_alpha:.1f}°
            Altitude: {current_alt/1000:.1f} km | Range: {current_range:.1f} km | Velocity: {current_vel:.0f} m/s
            Cl: {current_cl:.3f} | Cd: {current_cd:.3f} | L/D: {current_ld:.2f}
            Heat Flux: {current_heat/1000:.1f} kW/m² | Surface Temp: {temp_current[-1]:.0f} K
            """
            self.status_text.set_text(status)
        
        return (self.mach_alpha_path, self.mach_alpha_current, self.alt_range_path, self.alt_range_current,
                self.vel_line, self.vel_current, self.mach_line, self.mach_current,
                self.cl_line, self.cd_line, self.cm_line, self.ld_line,
                self.heat_line, self.temp_line, self.path_3d, self.current_3d, self.status_text)
    
    def start_animation(self):
        """Start the real-time animation"""
        print("🚀 Starting real-time aerodynamic visualization...")
        
        # Setup plots
        self.setup_plots()
        
        # Create animation
        frames = len(self.flight_path['time'])
        interval = 100  # milliseconds between frames
        
        self.animation = animation.FuncAnimation(
            self.fig, self.update_plot, frames=frames, interval=interval,
            blit=True, repeat=True
        )
        
        plt.show()
    
    def save_animation(self, filename='aerodynamic_animation.gif'):
        """Save animation as GIF"""
        print(f"💾 Saving aerodynamic animation as {filename}...")
        
        if self.animation is not None:
            self.animation.save(filename, writer='pillow', fps=10)
            print(f"✅ Aerodynamic animation saved as {filename}")
        else:
            print("❌ No animation to save")

def main():
    """Main function to run real-time aerodynamic visualization"""
    print("🚀 Real-Time Hypersonic Missile Aerodynamic Visualization")
    print("="*60)
    print("Using existing aerodynamic database - showing data evolution over time")
    print("="*60)
    
    # Create visualizer
    visualizer = RealTimeAerodynamicVisualizer()
    
    # Start animation
    visualizer.start_animation()
    
    # Optionally save animation
    # visualizer.save_animation()

if __name__ == "__main__":
    main()
