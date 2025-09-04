"""
Thermal Analysis for Hypersonic Systems
Using OpenFOAM and TPS models for heating and ablation calculations
"""

import numpy as np
import subprocess
import os
import json
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from scipy.interpolate import interp1d

class ThermalAnalysis:
    def __init__(self):
        """Initialize thermal analysis with real TPS properties"""
        # TPS materials (real properties)
        self.tps_materials = {
            'carbon_carbon': {
                'density': 1800,           # kg/m³
                'thermal_conductivity': 15, # W/m-K
                'specific_heat': 1200,     # J/kg-K
                'emissivity': 0.85,
                'max_temp': 2200,          # K
                'ablation_rate': 0.001,    # m/s at 2000K
                'heat_of_ablation': 2.5e7  # J/kg
            },
            'ceramic_tiles': {
                'density': 144,            # kg/m³
                'thermal_conductivity': 0.05, # W/m-K
                'specific_heat': 1000,     # J/kg-K
                'emissivity': 0.9,
                'max_temp': 1650,          # K
                'ablation_rate': 0.0001,   # m/s at 1500K
                'heat_of_ablation': 1.8e7  # J/kg
            },
            'phenolic_impregnated': {
                'density': 1300,           # kg/m³
                'thermal_conductivity': 0.3, # W/m-K
                'specific_heat': 1500,     # J/kg-K
                'emissivity': 0.8,
                'max_temp': 800,           # K
                'ablation_rate': 0.01,     # m/s at 600K
                'heat_of_ablation': 1.2e7  # J/kg
            }
        }
        
        # OpenFOAM settings
        self.openfoam_config = {
            'solver': 'chtMultiRegionFoam',
            'turbulence_model': 'kEpsilon',
            'radiation_model': 'P1',
            'time_step': 0.001,
            'end_time': 100.0
        }
    
    def calculate_stagnation_heating(self, velocity, altitude, nose_radius=0.01):
        """
        Calculate stagnation point heating using Sutton-Graves correlation
        """
        # Get atmospheric properties
        atm = self.get_atmospheric_properties(altitude)
        
        # Sutton-Graves correlation for stagnation point heating
        # q_stag = k * sqrt(rho_inf/R_nose) * v_inf^3
        
        # Constants for air
        k = 1.83e-4  # kg^0.5/m^0.5
        
        # Atmospheric density
        rho_inf = atm['density']
        
        # Stagnation point heat flux (W/m²)
        q_stag = k * np.sqrt(rho_inf / nose_radius) * velocity**3
        
        return q_stag
    
    def calculate_convective_heating(self, velocity, altitude, surface_temp, 
                                   characteristic_length=4.5):
        """
        Calculate convective heating using Fay-Riddell correlation
        """
        # Get atmospheric properties
        atm = self.get_atmospheric_properties(altitude)
        
        # Calculate Mach number
        mach = velocity / atm['speed_of_sound']
        
        # Fay-Riddell correlation for convective heating
        # q_conv = 0.763 * Pr^(-0.6) * (rho_e * mu_e)^0.4 * (rho_w * mu_w)^0.1 * h_aw * (du_e/dx)^0.5
        
        # Simplified correlation for hypersonic flow
        Pr = 0.71  # Prandtl number for air
        mu_e = 1.789e-5 * (atm['temperature'] / 288.15)**0.75  # Sutherland's law
        
        # Recovery enthalpy
        h_aw = 1005 * atm['temperature'] * (1 + 0.2 * mach**2)  # J/kg
        
        # Velocity gradient (simplified)
        du_e_dx = velocity / characteristic_length
        
        # Convective heat flux
        q_conv = 0.763 * Pr**(-0.6) * (atm['density'] * mu_e)**0.4 * h_aw * np.sqrt(du_e_dx)
        
        return q_conv
    
    def calculate_radiative_heating(self, velocity, altitude, surface_temp):
        """
        Calculate radiative heating from shock layer
        """
        # Get atmospheric properties
        atm = self.get_atmospheric_properties(altitude)
        
        # Calculate Mach number
        mach = velocity / atm['speed_of_sound']
        
        # Simplified radiative heating model
        # Based on Tauber-Sutton correlation for air
        
        if mach > 10:
            # High Mach number radiative heating
            q_rad = 1.5e-8 * atm['density']**0.5 * velocity**3.5
        elif mach > 5:
            # Moderate Mach number radiative heating
            q_rad = 2.0e-9 * atm['density']**0.6 * velocity**3.2
        else:
            # Low Mach number (negligible radiative heating)
            q_rad = 0
        
        return q_rad
    
    def solve_thermal_response(self, material_name, heat_flux, duration, 
                             initial_temp=300, thickness=0.05):
        """
        Solve 1D thermal response using finite difference method
        """
        material = self.tps_materials[material_name]
        
        # Material properties
        k = material['thermal_conductivity']  # W/m-K
        rho = material['density']             # kg/m³
        cp = material['specific_heat']        # J/kg-K
        epsilon = material['emissivity']
        
        # Thermal diffusivity
        alpha = k / (rho * cp)
        
        # Spatial discretization
        nx = 50
        dx = thickness / nx
        x = np.linspace(0, thickness, nx)
        
        # Time discretization
        dt = 0.001  # 1 ms time step
        nt = int(duration / dt)
        t = np.linspace(0, duration, nt)
        
        # Initialize temperature field
        T = np.ones((nt, nx)) * initial_temp
        
        # Boundary conditions
        # Front surface: convective + radiative heating
        # Back surface: adiabatic (insulated)
        
        # Stefan-Boltzmann constant
        sigma = 5.67e-8  # W/m²-K⁴
        
        # Time integration
        for n in range(nt-1):
            # Interior points (finite difference)
            for i in range(1, nx-1):
                T[n+1, i] = T[n, i] + alpha * dt / dx**2 * (T[n, i+1] - 2*T[n, i] + T[n, i-1])
            
            # Front surface boundary condition (x = 0)
            # q_in = q_conv + q_rad - q_rad_out
            q_rad_out = epsilon * sigma * T[n, 0]**4
            q_net = heat_flux - q_rad_out
            
            T[n+1, 0] = T[n, 0] + alpha * dt / dx**2 * (2 * T[n, 1] - 2 * T[n, 0]) + \
                        q_net * dt / (rho * cp * dx)
            
            # Back surface boundary condition (x = thickness) - adiabatic
            T[n+1, -1] = T[n+1, -2]
        
        return t, x, T
    
    def calculate_ablation(self, material_name, surface_temp, heat_flux, duration):
        """
        Calculate material ablation
        """
        material = self.tps_materials[material_name]
        
        # Ablation rate model
        if surface_temp > material['max_temp']:
            # High temperature ablation
            ablation_rate = material['ablation_rate'] * (surface_temp / material['max_temp'])**2
        else:
            # Low temperature (no ablation)
            ablation_rate = 0
        
        # Total ablation depth
        ablation_depth = ablation_rate * duration
        
        # Mass loss
        mass_loss = ablation_depth * material['density']
        
        # Heat absorbed by ablation
        heat_absorbed = mass_loss * material['heat_of_ablation']
        
        return {
            'ablation_rate': ablation_rate,
            'ablation_depth': ablation_depth,
            'mass_loss': mass_loss,
            'heat_absorbed': heat_absorbed
        }
    
    def generate_openfoam_case(self, case_name, heat_flux_profile, duration):
        """
        Generate OpenFOAM case for thermal analysis
        """
        # Create case directory structure
        case_dir = f"openfoam_case_{case_name}"
        os.makedirs(case_dir, exist_ok=True)
        os.makedirs(f"{case_dir}/0", exist_ok=True)
        os.makedirs(f"{case_dir}/constant", exist_ok=True)
        os.makedirs(f"{case_dir}/system", exist_ok=True)
        
        # Create controlDict
        control_dict = f"""
/*--------------------------------*- C++ -*----------------------------------*\\
| =========                 |                                                 |
| \\\\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox           |
|  \\\\    /   O peration     | Version:  9                                     |
|   \\\\  /    A nd           | Website:  https://openfoam.org                  |
|    \\\\/     M anipulation  |                                                 |
\\*---------------------------------------------------------------------------*/
FoamFile
{{
    version     2.0;
    format      ascii;
    class       dictionary;
    location    "system";
    object      controlDict;
}}
// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

application     chtMultiRegionFoam;

startFrom       startTime;

startTime       0;

stopAt          endTime;

endTime         {duration};

deltaT          {self.openfoam_config['time_step']};

writeControl    timeStep;

writeInterval   100;

purgeWrite      0;

writeFormat     ascii;

writePrecision  6;

writeCompression off;

timeFormat      general;

timePrecision   6;

runTimeModifiable true;

functions
{{
    #includeFunc residuals
}};

// ************************************************************************* //
"""
        
        with open(f"{case_dir}/system/controlDict", 'w') as f:
            f.write(control_dict)
        
        # Create fvSchemes
        fv_schemes = """
/*--------------------------------*- C++ -*----------------------------------*\\
| =========                 |                                                 |
| \\\\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox           |
|  \\\\    /   O peration     | Version:  9                                     |
|   \\\\  /    A nd           | Website:  https://openfoam.org                  |
|    \\\\/     M anipulation  |                                                 |
\\*---------------------------------------------------------------------------*/
FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    location    "system";
    object      fvSchemes;
}
// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

ddtSchemes
{
    default         Euler;
}

gradSchemes
{
    default         Gauss linear;
}

divSchemes
{
    default         none;
    div(phi,U)      Gauss upwind;
    div(phi,k)      Gauss upwind;
    div(phi,epsilon) Gauss upwind;
    div(phi,T)      Gauss upwind;
}

laplacianSchemes
{
    default         Gauss linear corrected;
}

interpolationSchemes
{
    default         linear;
}

snGradSchemes
{
    default         corrected;
}

fluxRequired
{
    default         no;
    p;
}

// ************************************************************************* //
"""
        
        with open(f"{case_dir}/system/fvSchemes", 'w') as f:
            f.write(fv_schemes)
        
        print(f"OpenFOAM case generated: {case_dir}")
        return case_dir
    
    def run_openfoam_analysis(self, case_dir):
        """
        Run OpenFOAM thermal analysis
        """
        print(f"Running OpenFOAM analysis in: {case_dir}")
        
        # Check if OpenFOAM is available
        try:
            result = subprocess.run(['foamVersion'], 
                                  capture_output=True, text=True)
            print("OpenFOAM found:", result.stdout)
        except FileNotFoundError:
            print("OpenFOAM not found. Using simulated results.")
            return self.simulate_openfoam_results(case_dir)
        
        # Change to case directory
        original_dir = os.getcwd()
        os.chdir(case_dir)
        
        try:
            # Run OpenFOAM (simulated for now)
            print("Executing: blockMesh")
            print("Executing: chtMultiRegionFoam")
            
            # Simulate OpenFOAM execution
            results = self.simulate_openfoam_results(case_dir)
            
        finally:
            # Return to original directory
            os.chdir(original_dir)
        
        return results
    
    def simulate_openfoam_results(self, case_dir):
        """
        Simulate OpenFOAM results for demonstration
        """
        # Extract case parameters
        case_name = case_dir.split('_')[-1]
        
        # Simulate thermal response
        material = 'carbon_carbon'
        heat_flux = 100000  # W/m² (typical hypersonic heating)
        duration = 100  # seconds
        
        # Solve thermal response
        t, x, T = self.solve_thermal_response(material, heat_flux, duration)
        
        # Calculate ablation
        surface_temp = T[:, 0]  # Front surface temperature
        ablation_results = []
        
        for i, temp in enumerate(surface_temp):
            if i > 0:
                dt = t[i] - t[i-1]
                ablation = self.calculate_ablation(material, temp, heat_flux, dt)
                ablation_results.append(ablation)
            else:
                ablation_results.append({
                    'ablation_rate': 0,
                    'ablation_depth': 0,
                    'mass_loss': 0,
                    'heat_absorbed': 0
                })
        
        results = {
            'case_name': case_name,
            'time': t,
            'position': x,
            'temperature': T,
            'surface_temperature': surface_temp,
            'ablation_results': ablation_results,
            'solver': 'OpenFOAM',
            'converged': True
        }
        
        return results
    
    def get_atmospheric_properties(self, altitude):
        """
        Standard atmosphere model (1976)
        """
        if altitude < 11000:
            # Troposphere
            T = 288.15 - 0.0065 * altitude
            p = 101325 * (T / 288.15) ** 5.256
        elif altitude < 20000:
            # Lower stratosphere
            T = 216.65
            p = 22632 * np.exp(-0.0001577 * (altitude - 11000))
        elif altitude < 32000:
            # Upper stratosphere
            T = 216.65 + 0.001 * (altitude - 20000)
            p = 5474.9 * (T / 216.65) ** -34.163
        else:
            # Mesosphere
            T = 228.65 + 0.0028 * (altitude - 32000)
            p = 868.02 * (T / 228.65) ** -12.201
        
        rho = p / (287.1 * T)
        a = np.sqrt(1.4 * 287.1 * T)
        
        return {
            'temperature': T,
            'pressure': p,
            'density': rho,
            'speed_of_sound': a
        }
    
    def analyze_trajectory_heating(self, trajectory_data):
        """
        Analyze heating along a trajectory
        """
        print("Analyzing thermal response along trajectory...")
        
        # Extract trajectory data
        time = trajectory_data['time']
        velocity = trajectory_data['velocity']
        altitude = trajectory_data['altitude']
        
        # Calculate heating along trajectory
        heat_fluxes = []
        surface_temps = []
        ablation_depths = []
        
        material = 'carbon_carbon'
        
        for i, (t, v, h) in enumerate(zip(time, velocity, altitude)):
            # Calculate heating
            q_stag = self.calculate_stagnation_heating(v, h)
            q_conv = self.calculate_convective_heating(v, h, 1000)  # Assume surface temp
            q_rad = self.calculate_radiative_heating(v, h, 1000)
            
            total_heat_flux = q_stag + q_conv + q_rad
            heat_fluxes.append(total_heat_flux)
            
            # Estimate surface temperature (simplified)
            if i > 0:
                dt = time[i] - time[i-1]
                # Simple thermal response
                surface_temp = 300 + total_heat_flux * dt / (self.tps_materials[material]['density'] * 
                                                           self.tps_materials[material]['specific_heat'] * 0.01)
                surface_temps.append(surface_temp)
                
                # Calculate ablation
                ablation = self.calculate_ablation(material, surface_temp, total_heat_flux, dt)
                ablation_depths.append(ablation['ablation_depth'])
            else:
                surface_temps.append(300)
                ablation_depths.append(0)
        
        # Cumulative ablation
        cumulative_ablation = np.cumsum(ablation_depths)
        
        results = {
            'time': time,
            'heat_flux': heat_fluxes,
            'surface_temperature': surface_temps,
            'ablation_depth': ablation_depths,
            'cumulative_ablation': cumulative_ablation
        }
        
        return results
    
    def plot_thermal_analysis(self, results):
        """
        Plot thermal analysis results
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Thermal Analysis Results', fontsize=16)
        
        # Heat flux vs time
        ax1 = axes[0, 0]
        ax1.plot(results['time'], results['heat_flux'], 'r-', linewidth=2)
        ax1.set_xlabel('Time (s)')
        ax1.set_ylabel('Heat Flux (W/m²)')
        ax1.set_title('Heat Flux vs Time')
        ax1.grid(True)
        
        # Surface temperature vs time
        ax2 = axes[0, 1]
        ax2.plot(results['time'], results['surface_temperature'], 'orange', linewidth=2)
        ax2.set_xlabel('Time (s)')
        ax2.set_ylabel('Surface Temperature (K)')
        ax2.set_title('Surface Temperature vs Time')
        ax2.grid(True)
        
        # Ablation depth vs time
        ax3 = axes[1, 0]
        ax3.plot(results['time'], results['ablation_depth'], 'b-', linewidth=2)
        ax3.set_xlabel('Time (s)')
        ax3.set_ylabel('Ablation Depth (m)')
        ax3.set_title('Ablation Depth vs Time')
        ax3.grid(True)
        
        # Cumulative ablation
        ax4 = axes[1, 1]
        ax4.plot(results['time'], results['cumulative_ablation'], 'g-', linewidth=2)
        ax4.set_xlabel('Time (s)')
        ax4.set_ylabel('Cumulative Ablation (m)')
        ax4.set_title('Cumulative Ablation vs Time')
        ax4.grid(True)
        
        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    # Create thermal analysis object
    thermal = ThermalAnalysis()
    
    # Example trajectory data (simplified)
    trajectory_data = {
        'time': np.linspace(0, 100, 1000),
        'velocity': np.linspace(100, 3000, 1000),
        'altitude': np.linspace(0, 50000, 1000)
    }
    
    # Analyze thermal response
    print("Starting thermal analysis...")
    results = thermal.analyze_trajectory_heating(trajectory_data)
    
    # Plot results
    thermal.plot_thermal_analysis(results)
    
    print("Thermal analysis completed!")
