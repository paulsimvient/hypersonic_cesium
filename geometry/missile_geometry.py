"""
Missile Geometry Generation and Processing
CAD/STL geometry creation for hypersonic missile
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import json
import os

class MissileGeometry:
    def __init__(self):
        """Initialize missile geometry with real dimensions"""
        # Missile physical properties (based on real hypersonic vehicles)
        self.length = 4.5          # m
        self.diameter = 0.3        # m
        self.nose_length = 0.6     # m (13% of total length)
        self.body_length = 3.3     # m (73% of total length)
        self.tail_length = 0.6     # m (13% of total length)
        
        # Nose cone parameters
        self.nose_radius = 0.01    # m (nose tip radius)
        self.nose_shape = 'ogive'  # 'conical', 'ogive', 'power_series'
        
        # Control surfaces
        self.canard_count = 4      # Number of canards
        self.canard_span = 0.15    # m
        self.canard_chord = 0.08   # m
        self.canard_position = 0.8 # Fraction of body length from nose
        
        # Fins
        self.fin_count = 4         # Number of fins
        self.fin_span = 0.2        # m
        self.fin_chord = 0.12      # m
        self.fin_position = 0.95   # Fraction of body length from nose
        
        # Engine nozzle
        self.nozzle_exit_diameter = 0.25  # m
        self.nozzle_length = 0.4   # m
        
    def generate_nose_cone(self, num_points=100):
        """
        Generate nose cone geometry
        """
        x = np.linspace(0, self.nose_length, num_points)
        y = np.zeros_like(x)
        z = np.zeros_like(x)
        
        if self.nose_shape == 'conical':
            # Conical nose
            radius = self.diameter / 2
            for i, xi in enumerate(x):
                if xi <= self.nose_length:
                    r = radius * (xi / self.nose_length)
                    y[i] = r
                    z[i] = 0
        
        elif self.nose_shape == 'ogive':
            # Ogive nose (tangent ogive)
            radius = self.diameter / 2
            rho = (self.nose_length**2 + radius**2) / (2 * radius)
            
            for i, xi in enumerate(x):
                if xi <= self.nose_length:
                    r = np.sqrt(rho**2 - (self.nose_length - xi)**2) + radius - rho
                    y[i] = r
                    z[i] = 0
        
        elif self.nose_shape == 'power_series':
            # Power series nose (parabolic)
            radius = self.diameter / 2
            for i, xi in enumerate(x):
                if xi <= self.nose_length:
                    r = radius * (xi / self.nose_length)**2
                    y[i] = r
                    z[i] = 0
        
        return x, y, z
    
    def generate_body_section(self, start_x, length, num_points=50):
        """
        Generate cylindrical body section
        """
        x = np.linspace(start_x, start_x + length, num_points)
        y = np.full_like(x, self.diameter / 2)
        z = np.zeros_like(x)
        
        return x, y, z
    
    def generate_tail_section(self, start_x, num_points=50):
        """
        Generate tail section with nozzle
        """
        x = np.linspace(start_x, start_x + self.tail_length, num_points)
        y = np.zeros_like(x)
        z = np.zeros_like(x)
        
        # Taper from body diameter to nozzle exit diameter
        for i, xi in enumerate(x):
            t = (xi - start_x) / self.tail_length
            radius = (self.diameter / 2) * (1 - t) + (self.nozzle_exit_diameter / 2) * t
            y[i] = radius
            z[i] = 0
        
        return x, y, z
    
    def generate_canards(self, x_position):
        """
        Generate canard control surfaces
        """
        canards = []
        
        for i in range(self.canard_count):
            angle = 2 * np.pi * i / self.canard_count
            
            # Canard vertices (simplified rectangular shape)
            x_canard = np.array([x_position, x_position + self.canard_chord, 
                               x_position + self.canard_chord, x_position])
            y_canard = np.array([0, 0, self.canard_span, self.canard_span])
            z_canard = np.array([0, 0, 0, 0])
            
            # Rotate around body axis
            cos_angle = np.cos(angle)
            sin_angle = np.sin(angle)
            
            y_rot = y_canard * cos_angle - z_canard * sin_angle
            z_rot = y_canard * sin_angle + z_canard * cos_angle
            
            canards.append({
                'x': x_canard,
                'y': y_rot,
                'z': z_rot,
                'angle': angle
            })
        
        return canards
    
    def generate_fins(self, x_position):
        """
        Generate tail fins
        """
        fins = []
        
        for i in range(self.fin_count):
            angle = 2 * np.pi * i / self.fin_count
            
            # Fin vertices (simplified trapezoidal shape)
            x_fin = np.array([x_position, x_position + self.fin_chord, 
                            x_position + self.fin_chord, x_position])
            y_fin = np.array([0, 0, self.fin_span, self.fin_span])
            z_fin = np.array([0, 0, 0, 0])
            
            # Rotate around body axis
            cos_angle = np.cos(angle)
            sin_angle = np.sin(angle)
            
            y_rot = y_fin * cos_angle - z_fin * sin_angle
            z_rot = y_fin * sin_angle + z_fin * cos_angle
            
            fins.append({
                'x': x_fin,
                'y': y_rot,
                'z': z_rot,
                'angle': angle
            })
        
        return fins
    
    def generate_complete_geometry(self):
        """
        Generate complete missile geometry
        """
        # Generate main body sections
        x_nose, y_nose, z_nose = self.generate_nose_cone()
        
        x_body, y_body, z_body = self.generate_body_section(
            self.nose_length, self.body_length
        )
        
        x_tail, y_tail, z_tail = self.generate_tail_section(
            self.nose_length + self.body_length
        )
        
        # Combine all sections
        x_main = np.concatenate([x_nose, x_body, x_tail])
        y_main = np.concatenate([y_nose, y_body, y_tail])
        z_main = np.concatenate([z_nose, z_body, z_tail])
        
        # Generate control surfaces
        canard_x = self.nose_length + self.body_length * self.canard_position
        canards = self.generate_canards(canard_x)
        
        fin_x = self.nose_length + self.body_length * self.fin_position
        fins = self.generate_fins(fin_x)
        
        geometry = {
            'main_body': {
                'x': x_main,
                'y': y_main,
                'z': z_main
            },
            'canards': canards,
            'fins': fins,
            'dimensions': {
                'length': self.length,
                'diameter': self.diameter,
                'nose_length': self.nose_length,
                'body_length': self.body_length,
                'tail_length': self.tail_length
            }
        }
        
        return geometry
    
    def create_stl_vertices(self, geometry):
        """
        Create STL vertices for 3D printing or CFD
        """
        # This is a simplified STL generation
        # In practice, you would use a proper CAD library like FreeCAD or Blender
        
        vertices = []
        faces = []
        
        # Main body (simplified as a series of cylinders)
        x_main = geometry['main_body']['x']
        y_main = geometry['main_body']['y']
        z_main = geometry['main_body']['z']
        
        # Create cylindrical body segments
        num_segments = 20
        for i in range(len(x_main) - 1):
            x1, y1, z1 = x_main[i], y_main[i], z_main[i]
            x2, y2, z2 = x_main[i+1], y_main[i+1], z_main[i+1]
            
            # Create circular cross-sections
            for j in range(num_segments):
                angle1 = 2 * np.pi * j / num_segments
                angle2 = 2 * np.pi * (j + 1) / num_segments
                
                # Vertices for this segment
                v1 = [x1, y1 * np.cos(angle1), y1 * np.sin(angle1)]
                v2 = [x1, y1 * np.cos(angle2), y1 * np.sin(angle2)]
                v3 = [x2, y2 * np.cos(angle2), y2 * np.sin(angle2)]
                v4 = [x2, y2 * np.cos(angle1), y2 * np.sin(angle1)]
                
                vertices.extend([v1, v2, v3, v4])
                
                # Create two triangular faces
                face1 = [len(vertices) - 4, len(vertices) - 3, len(vertices) - 2]
                face2 = [len(vertices) - 4, len(vertices) - 2, len(vertices) - 1]
                faces.extend([face1, face2])
        
        return vertices, faces
    
    def export_to_stl(self, filename, geometry):
        """
        Export geometry to STL file
        """
        vertices, faces = self.create_stl_vertices(geometry)
        
        # Write STL file
        with open(filename, 'w') as f:
            f.write("solid missile\n")
            
            for face in faces:
                # Calculate face normal (simplified)
                v1 = vertices[face[0]]
                v2 = vertices[face[1]]
                v3 = vertices[face[2]]
                
                # Calculate normal vector
                u = [v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]]
                v = [v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2]]
                
                normal = [
                    u[1] * v[2] - u[2] * v[1],
                    u[2] * v[0] - u[0] * v[2],
                    u[0] * v[1] - u[1] * v[0]
                ]
                
                # Normalize
                norm = np.sqrt(sum(n**2 for n in normal))
                normal = [n/norm for n in normal]
                
                f.write(f"  facet normal {normal[0]:.6f} {normal[1]:.6f} {normal[2]:.6f}\n")
                f.write("    outer loop\n")
                f.write(f"      vertex {v1[0]:.6f} {v1[1]:.6f} {v1[2]:.6f}\n")
                f.write(f"      vertex {v2[0]:.6f} {v2[1]:.6f} {v2[2]:.6f}\n")
                f.write(f"      vertex {v3[0]:.6f} {v3[1]:.6f} {v3[2]:.6f}\n")
                f.write("    endloop\n")
                f.write("  endfacet\n")
            
            f.write("endsolid missile\n")
        
        print(f"STL file exported: {filename}")
    
    def export_to_json(self, filename, geometry):
        """
        Export geometry to JSON for other applications
        """
        with open(filename, 'w') as f:
            json.dump(geometry, f, indent=2, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else x)
        
        print(f"JSON file exported: {filename}")
    
    def plot_3d_geometry(self, geometry):
        """
        Plot 3D geometry using matplotlib
        """
        fig = plt.figure(figsize=(15, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        # Plot main body
        x_main = geometry['main_body']['x']
        y_main = geometry['main_body']['y']
        z_main = geometry['main_body']['z']
        
        ax.plot(x_main, y_main, z_main, 'b-', linewidth=3, label='Main Body')
        
        # Plot canards
        for i, canard in enumerate(geometry['canards']):
            x_canard = canard['x']
            y_canard = canard['y']
            z_canard = canard['z']
            
            ax.plot(x_canard, y_canard, z_canard, 'r-', linewidth=2, 
                   label=f'Canard {i+1}' if i == 0 else "")
        
        # Plot fins
        for i, fin in enumerate(geometry['fins']):
            x_fin = fin['x']
            y_fin = fin['y']
            z_fin = fin['z']
            
            ax.plot(x_fin, y_fin, z_fin, 'g-', linewidth=2, 
                   label=f'Fin {i+1}' if i == 0 else "")
        
        # Set labels and title
        ax.set_xlabel('Length (m)')
        ax.set_ylabel('Width (m)')
        ax.set_zlabel('Height (m)')
        ax.set_title('Hypersonic Missile Geometry')
        
        # Set equal aspect ratio
        ax.set_box_aspect([1, 1, 1])
        
        # Add legend
        ax.legend()
        
        plt.tight_layout()
        plt.show()
    
    def plot_2d_profiles(self, geometry):
        """
        Plot 2D profiles (top, side, front views)
        """
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        fig.suptitle('Missile 2D Profiles', fontsize=16)
        
        x_main = geometry['main_body']['x']
        y_main = geometry['main_body']['y']
        z_main = geometry['main_body']['z']
        
        # Side view (X-Z plane)
        axes[0].plot(x_main, z_main, 'b-', linewidth=2)
        axes[0].set_xlabel('Length (m)')
        axes[0].set_ylabel('Height (m)')
        axes[0].set_title('Side View')
        axes[0].grid(True)
        axes[0].set_aspect('equal')
        
        # Top view (X-Y plane)
        axes[1].plot(x_main, y_main, 'b-', linewidth=2)
        axes[1].set_xlabel('Length (m)')
        axes[1].set_ylabel('Width (m)')
        axes[1].set_title('Top View')
        axes[1].grid(True)
        axes[1].set_aspect('equal')
        
        # Front view (Y-Z plane)
        axes[2].plot(y_main, z_main, 'b-', linewidth=2)
        axes[2].set_xlabel('Width (m)')
        axes[2].set_ylabel('Height (m)')
        axes[2].set_title('Front View')
        axes[2].grid(True)
        axes[2].set_aspect('equal')
        
        plt.tight_layout()
        plt.show()
    
    def calculate_geometric_properties(self, geometry):
        """
        Calculate geometric properties (volume, surface area, etc.)
        """
        x_main = geometry['main_body']['x']
        y_main = geometry['main_body']['y']
        
        # Calculate volume (simplified as sum of cylindrical segments)
        volume = 0
        for i in range(len(x_main) - 1):
            dx = x_main[i+1] - x_main[i]
            r1 = y_main[i]
            r2 = y_main[i+1]
            
            # Volume of truncated cone
            segment_volume = np.pi * dx * (r1**2 + r1*r2 + r2**2) / 3
            volume += segment_volume
        
        # Calculate surface area (simplified)
        surface_area = 0
        for i in range(len(x_main) - 1):
            dx = x_main[i+1] - x_main[i]
            r1 = y_main[i]
            r2 = y_main[i+1]
            
            # Surface area of truncated cone
            segment_area = np.pi * (r1 + r2) * np.sqrt(dx**2 + (r2 - r1)**2)
            surface_area += segment_area
        
        # Add control surface areas
        canard_area = self.canard_count * self.canard_span * self.canard_chord
        fin_area = self.fin_count * self.fin_span * self.fin_chord
        total_surface_area = surface_area + canard_area + fin_area
        
        properties = {
            'volume': volume,
            'surface_area': total_surface_area,
            'length': self.length,
            'diameter': self.diameter,
            'aspect_ratio': self.length / self.diameter,
            'wetted_area': surface_area,
            'canard_area': canard_area,
            'fin_area': fin_area
        }
        
        return properties

if __name__ == "__main__":
    # Create missile geometry
    missile = MissileGeometry()
    
    # Generate complete geometry
    print("Generating missile geometry...")
    geometry = missile.generate_complete_geometry()
    
    # Plot geometry
    missile.plot_3d_geometry(geometry)
    missile.plot_2d_profiles(geometry)
    
    # Calculate properties
    properties = missile.calculate_geometric_properties(geometry)
    print("\nGeometric Properties:")
    for key, value in properties.items():
        print(f"{key}: {value:.4f}")
    
    # Export files
    missile.export_to_stl("missile_geometry.stl", geometry)
    missile.export_to_json("missile_geometry.json", geometry)
    
    print("\nGeometry generation completed!")
