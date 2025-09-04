import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
import glob

# Set style for better looking plots
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def load_aerodynamic_data():
    """Load aerodynamic database from JSON file"""
    with open('aerodynamic_database.json', 'r') as f:
        data = json.load(f)
    return pd.DataFrame(data)

def parse_config_filename(filename):
    """Parse SU2 config filename to extract parameters"""
    # Example: su2_config_mach_5.0_alpha_0.0_alt_40000.cfg
    parts = filename.replace('.cfg', '').split('_')
    mach = float(parts[3])
    alpha = float(parts[5])
    alt = float(parts[7])
    return mach, alpha, alt

def get_config_files():
    """Get all SU2 config files and their parameters"""
    config_files = glob.glob('su2_config_mach_*.cfg')
    config_data = []
    
    for file in config_files:
        try:
            mach, alpha, alt = parse_config_filename(file)
            config_data.append({
                'filename': file,
                'mach': mach,
                'alpha': alpha,
                'altitude': alt
            })
        except:
            continue
    
    return pd.DataFrame(config_data)

def create_aerodynamic_plots(df):
    """Create comprehensive aerodynamic plots for Mach 8.0 (highest missile level)"""
    
    # Filter for Mach 8.0 data (highest missile level)
    mach_8_data = df[df['mach'] == 8.0]
    
    # Create figure with subplots
    fig = plt.figure(figsize=(20, 16))
    
    # 1. Cl vs Alpha for different altitudes at Mach 8.0
    plt.subplot(2, 3, 1)
    for alt in sorted(mach_8_data['altitude'].unique()):
        alt_data = mach_8_data[mach_8_data['altitude'] == alt]
        plt.plot(alt_data['alpha'], alt_data['cl'], 'o-', label=f'Altitude {alt}m', linewidth=2, markersize=6)
    plt.xlabel('Angle of Attack (degrees)')
    plt.ylabel('Lift Coefficient (Cl)')
    plt.title('Lift Coefficient vs Angle of Attack\nMach 8.0 (Highest Missile Level)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 2. Cd vs Alpha for different altitudes at Mach 8.0
    plt.subplot(2, 3, 2)
    for alt in sorted(mach_8_data['altitude'].unique()):
        alt_data = mach_8_data[mach_8_data['altitude'] == alt]
        plt.plot(alt_data['alpha'], alt_data['cd'], 's-', label=f'Altitude {alt}m', linewidth=2, markersize=6)
    plt.xlabel('Angle of Attack (degrees)')
    plt.ylabel('Drag Coefficient (Cd)')
    plt.title('Drag Coefficient vs Angle of Attack\nMach 8.0 (Highest Missile Level)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 3. Cm vs Alpha for different altitudes at Mach 8.0
    plt.subplot(2, 3, 3)
    for alt in sorted(mach_8_data['altitude'].unique()):
        alt_data = mach_8_data[mach_8_data['altitude'] == alt]
        plt.plot(alt_data['alpha'], alt_data['cm'], '^-', label=f'Altitude {alt}m', linewidth=2, markersize=6)
    plt.xlabel('Angle of Attack (degrees)')
    plt.ylabel('Moment Coefficient (Cm)')
    plt.title('Moment Coefficient vs Angle of Attack\nMach 8.0 (Highest Missile Level)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 4. Cl/Cd ratio vs Alpha (L/D ratio)
    plt.subplot(2, 3, 4)
    for alt in sorted(mach_8_data['altitude'].unique()):
        alt_data = mach_8_data[mach_8_data['altitude'] == alt]
        ld_ratio = alt_data['cl'] / alt_data['cd']
        plt.plot(alt_data['alpha'], ld_ratio, 'd-', label=f'Altitude {alt}m', linewidth=2, markersize=6)
    plt.xlabel('Angle of Attack (degrees)')
    plt.ylabel('Lift-to-Drag Ratio (Cl/Cd)')
    plt.title('Lift-to-Drag Ratio vs Angle of Attack\nMach 8.0 (Highest Missile Level)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 5. 3D surface plot of Cl vs Alpha vs Altitude
    ax5 = plt.subplot(2, 3, 5, projection='3d')
    alphas = mach_8_data['alpha'].unique()
    altitudes = mach_8_data['altitude'].unique()
    X, Y = np.meshgrid(alphas, altitudes)
    Z = np.zeros_like(X)
    
    for i, alt in enumerate(altitudes):
        for j, alpha in enumerate(alphas):
            data_point = mach_8_data[(mach_8_data['altitude'] == alt) & (mach_8_data['alpha'] == alpha)]
            if not data_point.empty:
                Z[i, j] = data_point['cl'].iloc[0]
    
    surf = ax5.plot_surface(X, Y, Z, cmap='viridis', alpha=0.8)
    ax5.set_xlabel('Angle of Attack (degrees)')
    ax5.set_ylabel('Altitude (m)')
    ax5.set_zlabel('Lift Coefficient (Cl)')
    ax5.set_title('3D Surface: Cl vs Alpha vs Altitude\nMach 8.0 (Highest Missile Level)')
    
    # 6. Convergence analysis
    plt.subplot(2, 3, 6)
    converged_data = mach_8_data[mach_8_data['converged'] == True]
    failed_data = mach_8_data[mach_8_data['converged'] == False]
    
    if not converged_data.empty:
        plt.scatter(converged_data['alpha'], converged_data['iterations'], 
                   c='green', label='Converged', alpha=0.7, s=50)
    if not failed_data.empty:
        plt.scatter(failed_data['alpha'], failed_data['iterations'], 
                   c='red', label='Failed', alpha=0.7, s=50)
    
    plt.xlabel('Angle of Attack (degrees)')
    plt.ylabel('Iterations to Convergence')
    plt.title('Convergence Analysis\nMach 8.0 (Highest Missile Level)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('mach_8_0_aerodynamic_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_mach_comparison_plots(df):
    """Create plots comparing different Mach numbers"""
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Get unique Mach numbers
    mach_numbers = sorted(df['mach'].unique())
    
    # 1. Cl vs Alpha for different Mach numbers (at sea level)
    ax1 = axes[0, 0]
    for mach in mach_numbers:
        mach_data = df[(df['mach'] == mach) & (df['altitude'] == 0)]
        if not mach_data.empty:
            ax1.plot(mach_data['alpha'], mach_data['cl'], 'o-', 
                    label=f'Mach {mach}', linewidth=2, markersize=6)
    ax1.set_xlabel('Angle of Attack (degrees)')
    ax1.set_ylabel('Lift Coefficient (Cl)')
    ax1.set_title('Lift Coefficient vs Angle of Attack\nSea Level (0m altitude)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Cd vs Alpha for different Mach numbers (at sea level)
    ax2 = axes[0, 1]
    for mach in mach_numbers:
        mach_data = df[(df['mach'] == mach) & (df['altitude'] == 0)]
        if not mach_data.empty:
            ax2.plot(mach_data['alpha'], mach_data['cd'], 's-', 
                    label=f'Mach {mach}', linewidth=2, markersize=6)
    ax2.set_xlabel('Angle of Attack (degrees)')
    ax2.set_ylabel('Drag Coefficient (Cd)')
    ax2.set_title('Drag Coefficient vs Angle of Attack\nSea Level (0m altitude)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. L/D ratio vs Mach number (at different angles of attack)
    ax3 = axes[1, 0]
    alpha_values = [0, 4, 8, 12]
    for alpha in alpha_values:
        alpha_data = df[(df['alpha'] == alpha) & (df['altitude'] == 0)]
        if not alpha_data.empty:
            ld_ratio = alpha_data['cl'] / alpha_data['cd']
            ax3.plot(alpha_data['mach'], ld_ratio, '^-', 
                    label=f'Alpha {alpha}°', linewidth=2, markersize=6)
    ax3.set_xlabel('Mach Number')
    ax3.set_ylabel('Lift-to-Drag Ratio (Cl/Cd)')
    ax3.set_title('Lift-to-Drag Ratio vs Mach Number\nSea Level (0m altitude)')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # 4. Heatmap of Cl values
    ax4 = axes[1, 1]
    pivot_data = df[df['altitude'] == 0].pivot_table(
        values='cl', index='alpha', columns='mach', aggfunc='mean'
    )
    sns.heatmap(pivot_data, annot=True, fmt='.3f', cmap='RdBu_r', ax=ax4)
    ax4.set_title('Lift Coefficient Heatmap\nSea Level (0m altitude)')
    ax4.set_xlabel('Mach Number')
    ax4.set_ylabel('Angle of Attack (degrees)')
    
    plt.tight_layout()
    plt.savefig('mach_comparison_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_altitude_analysis(df):
    """Create comprehensive altitude-specific analysis for Mach 8.0"""
    
    fig, axes = plt.subplots(3, 2, figsize=(16, 18))
    
    altitudes = sorted(df['altitude'].unique())
    mach_8_data = df[df['mach'] == 8.0]
    
    # 1. Cl vs Altitude for different angles of attack
    ax1 = axes[0, 0]
    alpha_values = sorted(mach_8_data['alpha'].unique())
    for alpha in alpha_values:
        alpha_data = mach_8_data[mach_8_data['alpha'] == alpha]
        ax1.plot(alpha_data['altitude'], alpha_data['cl'], 'o-', 
                label=f'Alpha {alpha}°', linewidth=2, markersize=6)
    ax1.set_xlabel('Altitude (m)')
    ax1.set_ylabel('Lift Coefficient (Cl)')
    ax1.set_title('Lift Coefficient vs Altitude\nMach 8.0 (Highest Missile Level)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Cd vs Altitude for different angles of attack
    ax2 = axes[0, 1]
    for alpha in alpha_values:
        alpha_data = mach_8_data[mach_8_data['alpha'] == alpha]
        ax2.plot(alpha_data['altitude'], alpha_data['cd'], 's-', 
                label=f'Alpha {alpha}°', linewidth=2, markersize=6)
    ax2.set_xlabel('Altitude (m)')
    ax2.set_ylabel('Drag Coefficient (Cd)')
    ax2.set_title('Drag Coefficient vs Altitude\nMach 8.0 (Highest Missile Level)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. L/D ratio vs Altitude
    ax3 = axes[1, 0]
    for alpha in alpha_values:
        alpha_data = mach_8_data[mach_8_data['alpha'] == alpha]
        ld_ratio = alpha_data['cl'] / alpha_data['cd']
        ax3.plot(alpha_data['altitude'], ld_ratio, '^-', 
                label=f'Alpha {alpha}°', linewidth=2, markersize=6)
    ax3.set_xlabel('Altitude (m)')
    ax3.set_ylabel('Lift-to-Drag Ratio (Cl/Cd)')
    ax3.set_title('Lift-to-Drag Ratio vs Altitude\nMach 8.0 (Highest Missile Level)')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # 4. Heatmap of Cl values vs Altitude and Alpha
    ax4 = axes[1, 1]
    pivot_data = mach_8_data.pivot_table(
        values='cl', index='alpha', columns='altitude', aggfunc='mean'
    )
    sns.heatmap(pivot_data, annot=True, fmt='.3f', cmap='RdBu_r', ax=ax4)
    ax4.set_title('Lift Coefficient Heatmap\nMach 8.0 (Highest Missile Level)')
    ax4.set_xlabel('Altitude (m)')
    ax4.set_ylabel('Angle of Attack (degrees)')
    
    # 5. Cm vs Altitude for different angles of attack
    ax5 = axes[2, 0]
    for alpha in alpha_values:
        alpha_data = mach_8_data[mach_8_data['alpha'] == alpha]
        ax5.plot(alpha_data['altitude'], alpha_data['cm'], 'd-', 
                label=f'Alpha {alpha}°', linewidth=2, markersize=6)
    ax5.set_xlabel('Altitude (m)')
    ax5.set_ylabel('Moment Coefficient (Cm)')
    ax5.set_title('Moment Coefficient vs Altitude\nMach 8.0 (Highest Missile Level)')
    ax5.legend()
    ax5.grid(True, alpha=0.3)
    
    # 6. 3D surface plot of Cl vs Altitude vs Alpha
    ax6 = axes[2, 1]
    alphas = mach_8_data['alpha'].unique()
    altitudes = mach_8_data['altitude'].unique()
    X, Y = np.meshgrid(altitudes, alphas)
    Z = np.zeros_like(X)
    
    for i, alpha in enumerate(alphas):
        for j, alt in enumerate(altitudes):
            data_point = mach_8_data[(mach_8_data['alpha'] == alpha) & (mach_8_data['altitude'] == alt)]
            if not data_point.empty:
                Z[i, j] = data_point['cl'].iloc[0]
    
    surf = ax6.contourf(X, Y, Z, levels=20, cmap='viridis')
    ax6.set_xlabel('Altitude (m)')
    ax6.set_ylabel('Angle of Attack (degrees)')
    ax6.set_title('Contour: Cl vs Altitude vs Alpha\nMach 8.0 (Highest Missile Level)')
    plt.colorbar(surf, ax=ax6, label='Lift Coefficient (Cl)')
    
    plt.tight_layout()
    plt.savefig('altitude_analysis_mach_8_0.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_vtk_analysis_summary():
    """Create summary of VTK file generation capabilities"""
    print("\nVTK File Generation Analysis:")
    print("=" * 50)
    print("✓ SU2 Configuration includes VTK output:")
    print("  - VOLUME_FILENAME= flow.vtk")
    print("  - SURFACE_FILENAME= surface_flow.vtk")
    print("  - OUTPUT_FORMAT= PARAVIEW")
    print("  - OUTPUT_FILES= RESTART, SURFACE, VOLUME")
    print("\nVTK files will be generated for each simulation case")
    print("Files can be opened in ParaView for 3D visualization")

def create_config_file_summary():
    """Create a summary of all configuration files"""
    config_df = get_config_files()
    
    print("SU2 Configuration Files Summary:")
    print("=" * 50)
    print(f"Total configuration files: {len(config_df)}")
    print(f"Mach number range: {config_df['mach'].min()} - {config_df['mach'].max()}")
    print(f"Angle of attack range: {config_df['alpha'].min()}° - {config_df['alpha'].max()}°")
    print(f"Altitude range: {config_df['altitude'].min()}m - {config_df['altitude'].max()}m")
    
    print("\nMach numbers available:", sorted(config_df['mach'].unique()))
    print("Angles of attack available:", sorted(config_df['alpha'].unique()))
    print("Altitudes available:", sorted(config_df['altitude'].unique()))
    
    return config_df

def main():
    """Main function to create all plots"""
    print("Loading aerodynamic data...")
    df = load_aerodynamic_data()
    
    print(f"Loaded {len(df)} data points")
    print(f"Mach numbers in data: {sorted(df['mach'].unique())}")
    print(f"Angles of attack in data: {sorted(df['alpha'].unique())}")
    print(f"Altitudes in data: {sorted(df['altitude'].unique())}")
    
    # Create configuration file summary
    config_df = create_config_file_summary()
    
    # Create VTK analysis summary
    create_vtk_analysis_summary()
    
    print("\nCreating aerodynamic plots...")
    
    # Create Mach 8.0 specific analysis (highest missile level)
    create_aerodynamic_plots(df)
    
    # Create Mach comparison plots
    create_mach_comparison_plots(df)
    
    # Create enhanced altitude analysis for Mach 8.0
    create_altitude_analysis(df)
    
    print("\nAll plots have been created and saved:")
    print("- mach_8_0_aerodynamic_analysis.png")
    print("- mach_comparison_analysis.png") 
    print("- altitude_analysis_mach_8_0.png")
    
    # Print summary statistics for Mach 8.0
    mach_8_data = df[df['mach'] == 8.0]
    if not mach_8_data.empty:
        print(f"\nMach 8.0 (Highest Missile Level) Summary Statistics:")
        print(f"Number of cases: {len(mach_8_data)}")
        print(f"Converged cases: {len(mach_8_data[mach_8_data['converged'] == True])}")
        print(f"Cl range: {mach_8_data['cl'].min():.4f} - {mach_8_data['cl'].max():.4f}")
        print(f"Cd range: {mach_8_data['cd'].min():.4f} - {mach_8_data['cd'].max():.4f}")
        print(f"L/D ratio range: {(mach_8_data['cl']/mach_8_data['cd']).min():.2f} - {(mach_8_data['cl']/mach_8_data['cd']).max():.2f}")
        print(f"Altitude range: {mach_8_data['altitude'].min():.0f}m - {mach_8_data['altitude'].max():.0f}m")

if __name__ == "__main__":
    main()
