#!/usr/bin/env python3
"""
Matplotlib Widgets for Hypersonic Wargame
Displays real-time trajectory data from the Python ODE solver
"""

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.backends.backend_tkinter import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk
import numpy as np
from datetime import datetime
import json
import threading
import time

class TrajectoryGraphs:
    def __init__(self, root):
        self.root = root
        self.root.title("Hypersonic Trajectory Analysis")
        self.root.geometry("1200x800")
        
        # Data storage for real solver data
        self.trajectory_data = {
            'time': [],
            'altitude': [],
            'velocity': [],
            'mach': [],
            'dynamic_pressure': [],
            'drag_force': [],
            'g_loading': [],
            'distance': []
        }
        
        # Create matplotlib figures
        self.setup_graphs()
        self.setup_controls()
        
        # Data update thread
        self.running = True
        self.update_thread = threading.Thread(target=self.update_data_loop)
        self.update_thread.daemon = True
        self.update_thread.start()
    
    def setup_graphs(self):
        """Create matplotlib subplots for different trajectory parameters"""
        self.fig, self.axes = plt.subplots(2, 3, figsize=(15, 10))
        self.fig.suptitle('Real-Time Hypersonic Trajectory Analysis\n(Python ODE Solver Data)', fontsize=16)
        
        # Altitude vs Time
        self.alt_ax = self.axes[0, 0]
        self.alt_ax.set_title('Altitude vs Time')
        self.alt_ax.set_xlabel('Time (s)')
        self.alt_ax.set_ylabel('Altitude (km)')
        self.alt_ax.grid(True, alpha=0.3)
        self.alt_line, = self.alt_ax.plot([], [], 'b-', linewidth=2, label='Altitude')
        self.alt_ax.legend()
        
        # Velocity vs Time
        self.vel_ax = self.axes[0, 1]
        self.vel_ax.set_title('Velocity vs Time')
        self.vel_ax.set_xlabel('Time (s)')
        self.vel_ax.set_ylabel('Velocity (m/s)')
        self.vel_ax.grid(True, alpha=0.3)
        self.vel_line, = self.vel_ax.plot([], [], 'r-', linewidth=2, label='Velocity')
        self.vel_ax.legend()
        
        # Mach Number vs Time
        self.mach_ax = self.axes[0, 2]
        self.mach_ax.set_title('Mach Number vs Time')
        self.mach_ax.set_xlabel('Time (s)')
        self.mach_ax.set_ylabel('Mach Number')
        self.mach_ax.grid(True, alpha=0.3)
        self.mach_line, = self.mach_ax.plot([], [], 'g-', linewidth=2, label='Mach')
        self.mach_ax.legend()
        
        # Dynamic Pressure vs Time
        self.dp_ax = self.axes[1, 0]
        self.dp_ax.set_title('Dynamic Pressure vs Time')
        self.dp_ax.set_xlabel('Time (s)')
        self.dp_ax.set_ylabel('Dynamic Pressure (kPa)')
        self.dp_ax.grid(True, alpha=0.3)
        self.dp_line, = self.dp_ax.plot([], [], 'orange', linewidth=2, label='Dynamic Pressure')
        self.dp_ax.legend()
        
        # Drag Force vs Time
        self.drag_ax = self.axes[1, 1]
        self.drag_ax.set_title('Drag Force vs Time')
        self.drag_ax.set_xlabel('Time (s)')
        self.drag_ax.set_ylabel('Drag Force (kN)')
        self.drag_ax.grid(True, alpha=0.3)
        self.drag_line, = self.drag_ax.plot([], [], 'purple', linewidth=2, label='Drag Force')
        self.drag_ax.legend()
        
        # G-Loading vs Time
        self.g_ax = self.axes[1, 2]
        self.g_ax.set_title('G-Loading vs Time')
        self.g_ax.set_xlabel('Time (s)')
        self.g_ax.set_ylabel('G-Loading (g)')
        self.g_ax.grid(True, alpha=0.3)
        self.g_line, = self.g_ax.plot([], [], 'brown', linewidth=2, label='G-Loading')
        self.g_ax.legend()
        
        # Embed matplotlib in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, self.root)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)
        
        # Animation
        self.ani = animation.FuncAnimation(self.fig, self.update_graphs, interval=100, blit=False)
    
    def setup_controls(self):
        """Setup control panel for the graphs"""
        control_frame = ttk.Frame(self.root)
        control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)
        
        # Status display
        self.status_label = ttk.Label(control_frame, text="Status: Waiting for trajectory data...")
        self.status_label.pack(side=tk.LEFT)
        
        # Clear button
        clear_btn = ttk.Button(control_frame, text="Clear Graphs", command=self.clear_graphs)
        clear_btn.pack(side=tk.RIGHT, padx=5)
        
        # Export button
        export_btn = ttk.Button(control_frame, text="Export Data", command=self.export_data)
        export_btn.pack(side=tk.RIGHT, padx=5)
        
        # Real-time data display
        data_frame = ttk.LabelFrame(control_frame, text="Current Values")
        data_frame.pack(side=tk.LEFT, padx=20)
        
        self.alt_label = ttk.Label(data_frame, text="Altitude: -- km")
        self.alt_label.pack(side=tk.LEFT, padx=5)
        
        self.mach_label = ttk.Label(data_frame, text="Mach: --")
        self.mach_label.pack(side=tk.LEFT, padx=5)
        
        self.g_label = ttk.Label(data_frame, text="G-Load: -- g")
        self.g_label.pack(side=tk.LEFT, padx=5)
    
    def update_graphs(self, frame):
        """Update all graph lines with current data"""
        if len(self.trajectory_data['time']) > 0:
            # Update altitude plot
            self.alt_line.set_data(self.trajectory_data['time'], 
                                 [alt/1000 for alt in self.trajectory_data['altitude']])
            self.alt_ax.relim()
            self.alt_ax.autoscale_view()
            
            # Update velocity plot
            self.vel_line.set_data(self.trajectory_data['time'], self.trajectory_data['velocity'])
            self.vel_ax.relim()
            self.vel_ax.autoscale_view()
            
            # Update Mach plot
            self.mach_line.set_data(self.trajectory_data['time'], self.trajectory_data['mach'])
            self.mach_ax.relim()
            self.mach_ax.autoscale_view()
            
            # Update dynamic pressure plot
            self.dp_line.set_data(self.trajectory_data['time'], 
                                [dp/1000 for dp in self.trajectory_data['dynamic_pressure']])
            self.dp_ax.relim()
            self.dp_ax.autoscale_view()
            
            # Update drag force plot
            self.drag_line.set_data(self.trajectory_data['time'], 
                                  [drag/1000 for drag in self.trajectory_data['drag_force']])
            self.drag_ax.relim()
            self.drag_ax.autoscale_view()
            
            # Update G-loading plot
            self.g_line.set_data(self.trajectory_data['time'], self.trajectory_data['g_loading'])
            self.g_ax.relim()
            self.g_ax.autoscale_view()
        
        return self.alt_line, self.vel_line, self.mach_line, self.dp_line, self.drag_line, self.g_line
    
    def add_trajectory_data(self, trajectory_data):
        """Add new trajectory data from the Python ODE solver"""
        try:
            # Extract data from the trajectory response
            positions = trajectory_data.get('positions', [])
            velocities = trajectory_data.get('velocities', [])
            mach_numbers = trajectory_data.get('mach_numbers', [])
            dynamic_pressures = trajectory_data.get('dynamic_pressures', [])
            drag_forces = trajectory_data.get('drag_forces', [])
            g_loadings = trajectory_data.get('g_loadings', [])
            altitudes = trajectory_data.get('altitudes', [])
            
            if not positions:
                return
            
            # Calculate time array (assuming uniform time steps)
            time_steps = len(positions)
            time_array = np.linspace(0, 1200, time_steps)  # 20 minutes max
            
            # Clear existing data
            self.clear_graphs()
            
            # Add new data
            self.trajectory_data['time'] = time_array.tolist()
            self.trajectory_data['altitude'] = altitudes if altitudes else [pos[2] for pos in positions]
            self.trajectory_data['velocity'] = velocities if velocities else [np.sqrt(v[0]**2 + v[1]**2) for v in velocities]
            self.trajectory_data['mach'] = mach_numbers if mach_numbers else [1.0] * time_steps
            self.trajectory_data['dynamic_pressure'] = dynamic_pressures if dynamic_pressures else [100] * time_steps
            self.trajectory_data['drag_force'] = drag_forces if drag_forces else [10] * time_steps
            self.trajectory_data['g_loading'] = g_loadings if g_loadings else [1.0] * time_steps
            
            # Update status
            self.status_label.config(text=f"Status: Trajectory data loaded ({time_steps} points)")
            
            # Update current values display
            if len(self.trajectory_data['altitude']) > 0:
                current_alt = self.trajectory_data['altitude'][-1] / 1000
                current_mach = self.trajectory_data['mach'][-1]
                current_g = self.trajectory_data['g_loading'][-1]
                
                self.alt_label.config(text=f"Altitude: {current_alt:.1f} km")
                self.mach_label.config(text=f"Mach: {current_mach:.2f}")
                self.g_label.config(text=f"G-Load: {current_g:.1f} g")
                
        except Exception as e:
            print(f"Error adding trajectory data: {e}")
            self.status_label.config(text=f"Status: Error loading data - {str(e)}")
    
    def clear_graphs(self):
        """Clear all graph data"""
        for key in self.trajectory_data:
            self.trajectory_data[key] = []
        
        self.status_label.config(text="Status: Graphs cleared")
        self.alt_label.config(text="Altitude: -- km")
        self.mach_label.config(text="Mach: --")
        self.g_label.config(text="G-Load: -- g")
    
    def export_data(self):
        """Export trajectory data to JSON file"""
        if len(self.trajectory_data['time']) == 0:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"trajectory_data_{timestamp}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(self.trajectory_data, f, indent=2)
            
            self.status_label.config(text=f"Status: Data exported to {filename}")
        except Exception as e:
            self.status_label.config(text=f"Status: Export failed - {str(e)}")
    
    def update_data_loop(self):
        """Background thread for updating data"""
        while self.running:
            time.sleep(0.1)  # Update every 100ms
    
    def close(self):
        """Clean up resources"""
        self.running = False
        if hasattr(self, 'ani'):
            self.ani.event_source.stop()
        plt.close(self.fig)

def create_trajectory_graphs():
    """Create and return a new trajectory graphs window"""
    root = tk.Tk()
    graphs = TrajectoryGraphs(root)
    return graphs

if __name__ == "__main__":
    # Test the graphs
    graphs = create_trajectory_graphs()
    graphs.root.mainloop()
