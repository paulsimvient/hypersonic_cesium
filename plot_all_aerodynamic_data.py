"""
Comprehensive Aerodynamic Data Visualization
Plots all available data from the hypersonic missile simulation
"""

import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import cm
import os

def load_aerodynamic_data():
    """Load aerodynamic database from JSON file"""
    try:
        with open('aerodynamic_database.json', 'r') as f:
            data = json.load(f)
        df = pd.DataFrame(data)
        print(f"✅ Loaded {len(df)} aerodynamic data points")
        print(f"   Mach range: {df['mach'].min():.1f} - {df['mach'].max():.1f}")
        print(f"   Alpha range: {df['alpha'].min():.1f}° - {df['alpha'].max():.1f}°")
        print(f"   Altitude range: {df['altitude'].min():.0f} - {df['altitude'].max():.0f} m")
        return df
    except FileNotFoundError:
        print("❌ aerodynamic_database.json not found")
        return None

def create_comprehensive_aerodynamic_plots(df):
    """Create comprehensive aerodynamic analysis plots"""
    print("\n📊 Creating comprehensive aerodynamic plots...")
    
    # Set up the plotting style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # Create figure with multiple subplots
    fig = plt.figure(figsize=(20, 24))
    fig.suptitle('Comprehensive Hypersonic Missile Aerodynamic Analysis', fontsize=20, fontweight='bold')
    
    # 1. Cl vs Alpha for different Mach numbers
    ax1 = plt.subplot(4, 3, 1)
    for mach in sorted(df['mach'].unique()):
        mach_data = df[df['mach'] == mach]
        ax1.plot(mach_data['alpha'], mach_data['cl'], 'o-', 
                label=f'Mach {mach}', linewidth=2, markersize=4)
    ax1.set_xlabel('Angle of Attack (degrees)')
    ax1.set_ylabel('Lift Coefficient (Cl)')
    ax1.set_title('Lift Coefficient vs Angle of Attack')
    ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax1.grid(True, alpha=0.3)
    
    # 2. Cd vs Mach for different angles of attack
    ax2 = plt.subplot(4, 3, 2)
    for alpha in sorted(df['alpha'].unique())[::2]:  # Skip some for clarity
        alpha_data = df[df['alpha'] == alpha]
        ax2.plot(alpha_data['mach'], alpha_data['cd'], 's-', 
                label=f'α = {alpha}°', linewidth=2, markersize=4)
    ax2.set_xlabel('Mach Number')
    ax2.set_ylabel('Drag Coefficient (Cd)')
    ax2.set_title('Drag Coefficient vs Mach Number')
    ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax2.grid(True, alpha=0.3)
    
    # 3. L/D ratio vs Alpha
    ax3 = plt.subplot(4, 3, 3)
    df['l_d_ratio'] = df['cl'] / df['cd'].replace(0, np.nan)
    for mach in sorted(df['mach'].unique())[::2]:
        mach_data = df[df['mach'] == mach]
        ax3.plot(mach_data['alpha'], mach_data['l_d_ratio'], 'd-', 
                label=f'Mach {mach}', linewidth=2, markersize=4)
    ax3.set_xlabel('Angle of Attack (degrees)')
    ax3.set_ylabel('Lift-to-Drag Ratio (L/D)')
    ax3.set_title('Lift-to-Drag Ratio vs Angle of Attack')
    ax3.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax3.grid(True, alpha=0.3)
    
    # 4. Cm vs Alpha
    ax4 = plt.subplot(4, 3, 4)
    for mach in sorted(df['mach'].unique())[::2]:
        mach_data = df[df['mach'] == mach]
        ax4.plot(mach_data['alpha'], mach_data['cm'], 'o-', 
                label=f'Mach {mach}', linewidth=2, markersize=4)
    ax4.set_xlabel('Angle of Attack (degrees)')
    ax4.set_ylabel('Moment Coefficient (Cm)')
    ax4.set_title('Moment Coefficient vs Angle of Attack')
    ax4.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax4.grid(True, alpha=0.3)
    
    # 5. 3D Scatter: Cl vs Mach vs Alpha
    ax5 = plt.subplot(4, 3, 5, projection='3d')
    scatter = ax5.scatter(df['mach'], df['alpha'], df['cl'], 
                         c=df['cl'], cmap='viridis', s=20)
    ax5.set_xlabel('Mach Number')
    ax5.set_ylabel('Angle of Attack (degrees)')
    ax5.set_zlabel('Lift Coefficient (Cl)')
    ax5.set_title('3D: Cl vs Mach vs Alpha')
    plt.colorbar(scatter, ax=ax5, label='Cl')
    
    # 6. Heatmap: Cl vs Mach vs Alpha
    ax6 = plt.subplot(4, 3, 6)
    pivot_cl = df.pivot_table(values='cl', index='alpha', columns='mach', aggfunc='mean')
    sns.heatmap(pivot_cl, annot=False, cmap='viridis', ax=ax6)
    ax6.set_title('Heatmap: Cl vs Mach vs Alpha')
    ax6.set_xlabel('Mach Number')
    ax6.set_ylabel('Angle of Attack (degrees)')
    
    # 7. Altitude effects on Cl
    ax7 = plt.subplot(4, 3, 7)
    for mach in [0.5, 2.0, 4.0, 6.0, 8.0]:
        mach_data = df[df['mach'] == mach]
        if not mach_data.empty:
            ax7.plot(mach_data['altitude'], mach_data['cl'], 'o-', 
                    label=f'Mach {mach}', linewidth=2, markersize=4)
    ax7.set_xlabel('Altitude (m)')
    ax7.set_ylabel('Lift Coefficient (Cl)')
    ax7.set_title('Lift Coefficient vs Altitude')
    ax7.legend()
    ax7.grid(True, alpha=0.3)
    
    # 8. Altitude effects on Cd
    ax8 = plt.subplot(4, 3, 8)
    for mach in [0.5, 2.0, 4.0, 6.0, 8.0]:
        mach_data = df[df['mach'] == mach]
        if not mach_data.empty:
            ax8.plot(mach_data['altitude'], mach_data['cd'], 's-', 
                    label=f'Mach {mach}', linewidth=2, markersize=4)
    ax8.set_xlabel('Altitude (m)')
    ax8.set_ylabel('Drag Coefficient (Cd)')
    ax8.set_title('Drag Coefficient vs Altitude')
    ax8.legend()
    ax8.grid(True, alpha=0.3)
    
    # 9. Performance envelope
    ax9 = plt.subplot(4, 3, 9)
    for mach in sorted(df['mach'].unique())[::2]:
        mach_data = df[df['mach'] == mach]
        ax9.plot(mach_data['cd'], mach_data['cl'], 'o-', 
                label=f'Mach {mach}', linewidth=2, markersize=4)
    ax9.set_xlabel('Drag Coefficient (Cd)')
    ax9.set_ylabel('Lift Coefficient (Cl)')
    ax9.set_title('Performance Envelope: Cl vs Cd')
    ax9.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax9.grid(True, alpha=0.3)
    
    # 10. Convergence analysis
    ax10 = plt.subplot(4, 3, 10)
    ax10.scatter(df['mach'], df['iterations'], c=df['alpha'], cmap='plasma', s=30)
    ax10.set_xlabel('Mach Number')
    ax10.set_ylabel('Iterations to Convergence')
    ax10.set_title('Convergence Analysis')
    ax10.grid(True, alpha=0.3)
    
    # 11. Mach number distribution
    ax11 = plt.subplot(4, 3, 11)
    ax11.hist(df['mach'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
    ax11.set_xlabel('Mach Number')
    ax11.set_ylabel('Frequency')
    ax11.set_title('Mach Number Distribution')
    ax11.grid(True, alpha=0.3)
    
    # 12. Alpha distribution
    ax12 = plt.subplot(4, 3, 12)
    ax12.hist(df['alpha'], bins=20, alpha=0.7, color='lightgreen', edgecolor='black')
    ax12.set_xlabel('Angle of Attack (degrees)')
    ax12.set_ylabel('Frequency')
    ax12.set_title('Angle of Attack Distribution')
    ax12.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('comprehensive_aerodynamic_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✅ Comprehensive aerodynamic plots saved as 'comprehensive_aerodynamic_analysis.png'")

def create_mach_specific_analysis(df):
    """Create detailed analysis for specific Mach numbers"""
    print("\n🚀 Creating Mach-specific analysis...")
    
    # Focus on key Mach numbers
    key_machs = [0.5, 2.0, 4.0, 6.0, 8.0]
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('Mach-Specific Aerodynamic Analysis', fontsize=16, fontweight='bold')
    
    for i, mach in enumerate(key_machs):
        row = i // 3
        col = i % 3
        ax = axes[row, col]
        
        mach_data = df[df['mach'] == mach]
        if not mach_data.empty:
            # Plot Cl, Cd, and Cm vs alpha
            ax.plot(mach_data['alpha'], mach_data['cl'], 'o-', label='Cl', linewidth=2)
            ax_twin = ax.twinx()
            ax_twin.plot(mach_data['alpha'], mach_data['cd'], 's-', color='red', label='Cd', linewidth=2)
            ax_twin.plot(mach_data['alpha'], mach_data['cm'], 'd-', color='green', label='Cm', linewidth=2)
            
            ax.set_xlabel('Angle of Attack (degrees)')
            ax.set_ylabel('Lift Coefficient (Cl)', color='blue')
            ax_twin.set_ylabel('Cd (red), Cm (green)', color='red')
            ax.set_title(f'Mach {mach} Analysis')
            ax.grid(True, alpha=0.3)
            
            # Add legend
            lines1, labels1 = ax.get_legend_handles_labels()
            lines2, labels2 = ax_twin.get_legend_handles_labels()
            ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    # Remove the last subplot if not needed
    if len(key_machs) < 6:
        axes[1, 2].remove()
    
    plt.tight_layout()
    plt.savefig('mach_specific_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✅ Mach-specific analysis saved as 'mach_specific_analysis.png'")

def create_altitude_analysis(df):
    """Create detailed altitude analysis"""
    print("\n🌍 Creating altitude analysis...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Altitude Effects on Aerodynamics', fontsize=16, fontweight='bold')
    
    altitudes = sorted(df['altitude'].unique())
    
    # 1. Cl vs Altitude for different Mach numbers
    ax1 = axes[0, 0]
    for mach in [0.5, 2.0, 4.0, 6.0, 8.0]:
        mach_data = df[df['mach'] == mach]
        if not mach_data.empty:
            ax1.plot(mach_data['altitude'], mach_data['cl'], 'o-', 
                    label=f'Mach {mach}', linewidth=2, markersize=6)
    ax1.set_xlabel('Altitude (m)')
    ax1.set_ylabel('Lift Coefficient (Cl)')
    ax1.set_title('Lift Coefficient vs Altitude')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Cd vs Altitude for different Mach numbers
    ax2 = axes[0, 1]
    for mach in [0.5, 2.0, 4.0, 6.0, 8.0]:
        mach_data = df[df['mach'] == mach]
        if not mach_data.empty:
            ax2.plot(mach_data['altitude'], mach_data['cd'], 's-', 
                    label=f'Mach {mach}', linewidth=2, markersize=6)
    ax2.set_xlabel('Altitude (m)')
    ax2.set_ylabel('Drag Coefficient (Cd)')
    ax2.set_title('Drag Coefficient vs Altitude')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. L/D ratio vs Altitude
    ax3 = axes[1, 0]
    for mach in [0.5, 2.0, 4.0, 6.0, 8.0]:
        mach_data = df[df['mach'] == mach]
        if not mach_data.empty:
            l_d_ratio = mach_data['cl'] / mach_data['cd'].replace(0, np.nan)
            ax3.plot(mach_data['altitude'], l_d_ratio, 'd-', 
                    label=f'Mach {mach}', linewidth=2, markersize=6)
    ax3.set_xlabel('Altitude (m)')
    ax3.set_ylabel('Lift-to-Drag Ratio (L/D)')
    ax3.set_title('Lift-to-Drag Ratio vs Altitude')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # 4. 3D surface plot of Cl vs Altitude vs Alpha for Mach 8
    ax4 = axes[1, 1]
    mach_8_data = df[df['mach'] == 8.0]
    if not mach_8_data.empty:
        alphas = mach_8_data['alpha'].unique()
        altitudes = mach_8_data['altitude'].unique()
        X, Y = np.meshgrid(altitudes, alphas)
        Z = np.zeros_like(X)
        
        for i, alpha in enumerate(alphas):
            for j, alt in enumerate(altitudes):
                data_point = mach_8_data[(mach_8_data['alpha'] == alpha) & (mach_8_data['altitude'] == alt)]
                if not data_point.empty:
                    Z[i, j] = data_point['cl'].iloc[0]
        
        surf = ax4.contourf(X, Y, Z, levels=20, cmap='viridis')
        ax4.set_xlabel('Altitude (m)')
        ax4.set_ylabel('Angle of Attack (degrees)')
        ax4.set_title('Cl vs Altitude vs Alpha (Mach 8.0)')
        plt.colorbar(surf, ax=ax4, label='Lift Coefficient (Cl)')
    
    plt.tight_layout()
    plt.savefig('altitude_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✅ Altitude analysis saved as 'altitude_analysis.png'")

def create_statistical_summary(df):
    """Create statistical summary of the data"""
    print("\n📈 Creating statistical summary...")
    
    # Calculate statistics
    stats = {
        'Total Cases': len(df),
        'Mach Range': f"{df['mach'].min():.1f} - {df['mach'].max():.1f}",
        'Alpha Range': f"{df['alpha'].min():.1f}° - {df['alpha'].max():.1f}°",
        'Altitude Range': f"{df['altitude'].min():.0f} - {df['altitude'].max():.0f} m",
        'Max Cl': f"{df['cl'].max():.4f}",
        'Min Cl': f"{df['cl'].min():.4f}",
        'Max Cd': f"{df['cd'].max():.4f}",
        'Min Cd': f"{df['cd'].min():.4f}",
        'Max L/D': f"{(df['cl'] / df['cd'].replace(0, np.nan)).max():.2f}",
        'Converged Cases': f"{df['converged'].sum()}/{len(df)}",
        'Avg Iterations': f"{df['iterations'].mean():.0f}"
    }
    
    # Create summary plot
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Statistical Summary of Aerodynamic Database', fontsize=16, fontweight='bold')
    
    # 1. Coefficient distributions
    ax1 = axes[0, 0]
    ax1.hist(df['cl'], bins=30, alpha=0.7, color='blue', label='Cl', edgecolor='black')
    ax1.hist(df['cd'], bins=30, alpha=0.7, color='red', label='Cd', edgecolor='black')
    ax1.set_xlabel('Coefficient Value')
    ax1.set_ylabel('Frequency')
    ax1.set_title('Distribution of Aerodynamic Coefficients')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Mach vs Alpha scatter
    ax2 = axes[0, 1]
    scatter = ax2.scatter(df['mach'], df['alpha'], c=df['cl'], cmap='viridis', s=30)
    ax2.set_xlabel('Mach Number')
    ax2.set_ylabel('Angle of Attack (degrees)')
    ax2.set_title('Mach vs Alpha (colored by Cl)')
    plt.colorbar(scatter, ax=ax2, label='Lift Coefficient (Cl)')
    ax2.grid(True, alpha=0.3)
    
    # 3. Convergence analysis
    ax3 = axes[1, 0]
    ax3.scatter(df['mach'], df['iterations'], c=df['alpha'], cmap='plasma', s=30)
    ax3.set_xlabel('Mach Number')
    ax3.set_ylabel('Iterations to Convergence')
    ax3.set_title('Convergence Analysis')
    ax3.grid(True, alpha=0.3)
    
    # 4. Statistics table
    ax4 = axes[1, 1]
    ax4.axis('off')
    table_data = [[k, v] for k, v in stats.items()]
    table = ax4.table(cellText=table_data, colLabels=['Metric', 'Value'], 
                     cellLoc='left', loc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    ax4.set_title('Database Statistics')
    
    plt.tight_layout()
    plt.savefig('statistical_summary.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✅ Statistical summary saved as 'statistical_summary.png'")
    
    # Print statistics
    print("\n📊 Database Statistics:")
    for key, value in stats.items():
        print(f"   {key}: {value}")

def main():
    """Main function to create all aerodynamic plots"""
    print("🚀 Starting Comprehensive Aerodynamic Data Analysis")
    print("="*60)
    
    # Load data
    df = load_aerodynamic_data()
    if df is None:
        return
    
    # Create all plots
    create_comprehensive_aerodynamic_plots(df)
    create_mach_specific_analysis(df)
    create_altitude_analysis(df)
    create_statistical_summary(df)
    
    print("\n🎯 All aerodynamic analysis plots completed!")
    print("📁 Generated files:")
    print("   - comprehensive_aerodynamic_analysis.png")
    print("   - mach_specific_analysis.png")
    print("   - altitude_analysis.png")
    print("   - statistical_summary.png")

if __name__ == "__main__":
    main()
