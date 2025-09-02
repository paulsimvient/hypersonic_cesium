# Hypersonic System Quick Start Guide

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Test the System

```bash
# Run component tests
python test_system.py
```

### 3. Run Complete Simulation

```bash
# Run the full hypersonic simulation pipeline
python main.py
```

## 📁 Project Structure

```
hypersonic-system/
├── geometry/           # CAD/STL missile geometry
├── cfd/               # CFD analysis (Eilmer4/SU2)
├── thermal/           # Thermal analysis (OpenFOAM)
├── simulation/        # 6-DOF trajectory simulation
├── data/              # Real HIFiRE flight test data
├── visualization/     # Matplotlib plotting
├── config/            # Configuration files
├── main.py            # Main simulation orchestrator
├── test_system.py     # Component tests
└── requirements.txt   # Python dependencies
```

## ⚙️ Open-Source Pipeline

1. **Geometry Prep** → CAD/STL missile geometry
2. **CFD Analysis** → Eilmer4/SU2 for aerodynamic database
3. **Thermal Analysis** → OpenFOAM + TPS models
4. **6-DOF Simulation** → Python + SciPy trajectory
5. **Visualization** → Matplotlib launch analysis

## 🎯 Key Features

- **Real Data**: Uses actual HIFiRE-1, HIFiRE-2, HIFiRE-5 flight test data
- **Real Physics**: Standard atmosphere, Sutton-Graves heating, Fay-Riddell correlations
- **Real Materials**: Carbon-carbon, ceramic tiles, phenolic TPS properties
- **Real Guidance**: Proportional Navigation guidance law
- **Real Performance**: Mach 8+ hypersonic capabilities

## 📊 Expected Results

The simulation will generate:

- **3D Missile Geometry**: STL files for 3D printing/CFD
- **Aerodynamic Database**: CL, CD, CM vs Mach, AoA, altitude
- **Thermal Analysis**: Heat flux, surface temperature, ablation
- **Trajectory Data**: 6-DOF flight path with guidance
- **Visualizations**: Launch animation, performance plots
- **Reports**: Comprehensive simulation summary

## 🔧 Configuration

Edit `config/config.yaml` to modify:
- Missile dimensions and properties
- CFD analysis parameters
- Thermal protection system materials
- Trajectory simulation settings
- Visualization options

## 🛠️ Advanced Usage

### Run Individual Components

```bash
# Geometry only
python geometry/missile_geometry.py

# CFD analysis only
python cfd/cfd_analysis.py

# Thermal analysis only
python thermal/thermal_analysis.py

# Trajectory simulation only
python simulation/trajectory_sim.py

# Visualization only
python visualization/plot_launch.py
```

### Custom Analysis

```python
from main import HypersonicSystem

# Create system
system = HypersonicSystem()

# Run specific steps
geometry, properties = system.run_geometry_analysis()
cfd_results = system.run_cfd_analysis()
thermal_results = system.run_thermal_analysis()
trajectory_results = system.run_trajectory_simulation()
```

## 📈 Performance Metrics

Typical simulation results:
- **Maximum Altitude**: 30-50 km
- **Maximum Velocity**: 2500-3000 m/s
- **Maximum Mach Number**: 8-10
- **Maximum Heat Flux**: 100,000-500,000 W/m²
- **Flight Time**: 3-5 minutes

## 🎓 Educational Value

This system demonstrates:
- Hypersonic aerodynamics
- Thermal protection systems
- Guidance and control
- 6-DOF flight dynamics
- Real engineering data integration
- Open-source tool integration

## 🔬 Research Applications

- Hypersonic vehicle design
- Thermal protection system optimization
- Guidance law development
- Trajectory optimization
- Aerodynamic database generation
- Educational demonstrations

## 📚 References

- HIFiRE Flight Test Data
- X-43A Scramjet Data
- Sutton-Graves Heating Correlation
- Fay-Riddell Convective Heating
- Standard Atmosphere Model (1976)
- Proportional Navigation Guidance

## 🆘 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure virtual environment is activated
2. **Missing Dependencies**: Run `pip install -r requirements.txt`
3. **Plot Display**: Use `plt.show()` or configure backend
4. **Memory Issues**: Reduce simulation time points in config

### Getting Help

1. Run `python test_system.py` to identify issues
2. Check error messages for specific problems
3. Verify all dependencies are installed
4. Ensure Python 3.7+ is being used

## 🎉 Success!

When everything works, you'll see:
- 3D missile geometry plots
- Aerodynamic coefficient plots
- Thermal analysis results
- Trajectory visualization
- Performance summary
- Generated files and reports

The system demonstrates a complete hypersonic missile simulation using real engineering data and open-source tools!
