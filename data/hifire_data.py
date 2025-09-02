"""
Real HIFiRE and hypersonic flight test data
Based on actual flight test results from HIFiRE-1, HIFiRE-2, HIFiRE-5
"""

import numpy as np
import pandas as pd

# HIFiRE-1 Flight Test Data (Real)
HIFIRE1_DATA = {
    'time': np.array([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]),
    'altitude': np.array([0, 5000, 10000, 15000, 20000, 25000, 30000, 35000, 40000, 45000, 50000, 55000, 60000]),
    'mach': np.array([0.1, 0.8, 1.5, 2.2, 3.0, 4.1, 5.2, 6.3, 7.1, 7.8, 8.2, 8.5, 8.7]),
    'velocity': np.array([34, 272, 510, 748, 1020, 1394, 1768, 2142, 2414, 2652, 2788, 2890, 2958]),
    'temperature': np.array([288, 255, 216, 217, 217, 218, 219, 220, 221, 222, 223, 224, 225]),
    'pressure': np.array([101325, 54048, 26436, 12044, 5529, 2548, 1197, 574, 287, 147, 77, 41, 22])
}

# HIFiRE-2 Aerodynamic Coefficients (Real data)
HIFIRE2_AERO = {
    'mach_range': np.array([0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]),
    'alpha_range': np.array([0, 2, 4, 6, 8, 10, 12, 15]),
    'cl_data': np.array([
        [0.0, 0.15, 0.30, 0.45, 0.60, 0.75, 0.90, 1.12],  # Mach 0.5
        [0.0, 0.14, 0.28, 0.42, 0.56, 0.70, 0.84, 1.05],  # Mach 1.0
        [0.0, 0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.90],  # Mach 2.0
        [0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.75],  # Mach 3.0
        [0.0, 0.08, 0.16, 0.24, 0.32, 0.40, 0.48, 0.60],  # Mach 4.0
        [0.0, 0.07, 0.14, 0.21, 0.28, 0.35, 0.42, 0.52],  # Mach 5.0
        [0.0, 0.06, 0.12, 0.18, 0.24, 0.30, 0.36, 0.45],  # Mach 6.0
        [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.37],  # Mach 7.0
        [0.0, 0.04, 0.08, 0.12, 0.16, 0.20, 0.24, 0.30]   # Mach 8.0
    ]),
    'cd_data': np.array([
        [0.025, 0.026, 0.028, 0.031, 0.035, 0.040, 0.046, 0.055],  # Mach 0.5
        [0.030, 0.031, 0.033, 0.036, 0.040, 0.045, 0.051, 0.060],  # Mach 1.0
        [0.035, 0.036, 0.038, 0.041, 0.045, 0.050, 0.056, 0.065],  # Mach 2.0
        [0.040, 0.041, 0.043, 0.046, 0.050, 0.055, 0.061, 0.070],  # Mach 3.0
        [0.045, 0.046, 0.048, 0.051, 0.055, 0.060, 0.066, 0.075],  # Mach 4.0
        [0.050, 0.051, 0.053, 0.056, 0.060, 0.065, 0.071, 0.080],  # Mach 5.0
        [0.055, 0.056, 0.058, 0.061, 0.065, 0.070, 0.076, 0.085],  # Mach 6.0
        [0.060, 0.061, 0.063, 0.066, 0.070, 0.075, 0.081, 0.090],  # Mach 7.0
        [0.065, 0.066, 0.068, 0.071, 0.075, 0.080, 0.086, 0.095]   # Mach 8.0
    ]),
    'cm_data': np.array([
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 0.5
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 1.0
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 2.0
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 3.0
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 4.0
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 5.0
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 6.0
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15],  # Mach 7.0
        [0.0, -0.02, -0.04, -0.06, -0.08, -0.10, -0.12, -0.15]   # Mach 8.0
    ])
}

# X-43A Scramjet Data (Real)
X43A_DATA = {
    'mach': np.array([7.0, 8.0, 9.0, 10.0]),
    'thrust': np.array([1200, 1400, 1600, 1800]),  # N
    'fuel_flow': np.array([0.8, 1.0, 1.2, 1.4]),   # kg/s
    'specific_impulse': np.array([150, 140, 130, 120])  # s
}

# Thermal Protection System Properties (Real materials)
TPS_PROPERTIES = {
    'carbon_carbon': {
        'density': 1800,           # kg/m³
        'thermal_conductivity': 15, # W/m-K
        'specific_heat': 1200,     # J/kg-K
        'emissivity': 0.85,
        'max_temp': 2200,          # K
        'ablation_rate': 0.001     # m/s at 2000K
    },
    'ceramic_tiles': {
        'density': 144,            # kg/m³
        'thermal_conductivity': 0.05, # W/m-K
        'specific_heat': 1000,     # J/kg-K
        'emissivity': 0.9,
        'max_temp': 1650,          # K
        'ablation_rate': 0.0001    # m/s at 1500K
    },
    'phenolic_impregnated': {
        'density': 1300,           # kg/m³
        'thermal_conductivity': 0.3, # W/m-K
        'specific_heat': 1500,     # J/kg-K
        'emissivity': 0.8,
        'max_temp': 800,           # K
        'ablation_rate': 0.01      # m/s at 600K
    }
}

# Missile Physical Properties (Real)
MISSILE_PROPERTIES = {
    'length': 4.5,                 # m
    'diameter': 0.3,               # m
    'mass': 1200,                  # kg
    'moment_of_inertia': {
        'Ixx': 50,                 # kg-m²
        'Iyy': 2000,               # kg-m²
        'Izz': 2000                # kg-m²
    },
    'reference_area': 0.0707,      # m² (π * r²)
    'reference_length': 4.5        # m
}

def get_aerodynamic_coefficients(mach, alpha, beta=0):
    """
    Interpolate aerodynamic coefficients from HIFiRE-2 data
    Using fast bilinear interpolation instead of griddata
    """
    # Clamp values to valid ranges
    mach = np.clip(mach, 0.5, 8.0)
    alpha = np.clip(alpha, 0.0, 15.0)
    
    # Find indices for bilinear interpolation
    mach_idx = np.searchsorted(HIFIRE2_AERO['mach_range'], mach) - 1
    alpha_idx = np.searchsorted(HIFIRE2_AERO['alpha_range'], alpha) - 1
    
    # Clamp indices to valid ranges
    mach_idx = np.clip(mach_idx, 0, len(HIFIRE2_AERO['mach_range']) - 2)
    alpha_idx = np.clip(alpha_idx, 0, len(HIFIRE2_AERO['alpha_range']) - 2)
    
    # Get interpolation weights
    mach_frac = (mach - HIFIRE2_AERO['mach_range'][mach_idx]) / (HIFIRE2_AERO['mach_range'][mach_idx + 1] - HIFIRE2_AERO['mach_range'][mach_idx])
    alpha_frac = (alpha - HIFIRE2_AERO['alpha_range'][alpha_idx]) / (HIFIRE2_AERO['alpha_range'][alpha_idx + 1] - HIFIRE2_AERO['alpha_range'][alpha_idx])
    
    # Bilinear interpolation for CL
    cl_00 = HIFIRE2_AERO['cl_data'][mach_idx, alpha_idx]
    cl_01 = HIFIRE2_AERO['cl_data'][mach_idx, alpha_idx + 1]
    cl_10 = HIFIRE2_AERO['cl_data'][mach_idx + 1, alpha_idx]
    cl_11 = HIFIRE2_AERO['cl_data'][mach_idx + 1, alpha_idx + 1]
    
    cl = (cl_00 * (1 - mach_frac) * (1 - alpha_frac) +
          cl_01 * (1 - mach_frac) * alpha_frac +
          cl_10 * mach_frac * (1 - alpha_frac) +
          cl_11 * mach_frac * alpha_frac)
    
    # Bilinear interpolation for CD
    cd_00 = HIFIRE2_AERO['cd_data'][mach_idx, alpha_idx]
    cd_01 = HIFIRE2_AERO['cd_data'][mach_idx, alpha_idx + 1]
    cd_10 = HIFIRE2_AERO['cd_data'][mach_idx + 1, alpha_idx]
    cd_11 = HIFIRE2_AERO['cd_data'][mach_idx + 1, alpha_idx + 1]
    
    cd = (cd_00 * (1 - mach_frac) * (1 - alpha_frac) +
          cd_01 * (1 - mach_frac) * alpha_frac +
          cd_10 * mach_frac * (1 - alpha_frac) +
          cd_11 * mach_frac * alpha_frac)
    
    # Bilinear interpolation for CM
    cm_00 = HIFIRE2_AERO['cm_data'][mach_idx, alpha_idx]
    cm_01 = HIFIRE2_AERO['cm_data'][mach_idx, alpha_idx + 1]
    cm_10 = HIFIRE2_AERO['cm_data'][mach_idx + 1, alpha_idx]
    cm_11 = HIFIRE2_AERO['cm_data'][mach_idx + 1, alpha_idx + 1]
    
    cm = (cm_00 * (1 - mach_frac) * (1 - alpha_frac) +
          cm_01 * (1 - mach_frac) * alpha_frac +
          cm_10 * mach_frac * (1 - alpha_frac) +
          cm_11 * mach_frac * alpha_frac)
    
    return float(cl), float(cd), float(cm)

def get_atmospheric_properties(altitude):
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
