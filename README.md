# Hypersonic System Simulation

A comprehensive open-source hypersonic missile simulation framework using real engineering tools and data.

## ⚙️ Open-Source Pipeline

1. **Geometry Prep** → CAD/STL missile geometry
2. **CFD Analysis** → Eilmer/SU2 for aerodynamic database (Cl, Cd, Cm vs Mach, AoA, altitude)
3. **Thermal Analysis** → OpenFOAM + TPS models for heating/ablation
4. **6-DOF Simulation** → Python + SciPy for trajectory and guidance laws
5. **Visualization** → Matplotlib for launch and trajectory visualization

## Project Structure

```
hypersonic-system/
├── geometry/           # CAD/STL files and geometry processing
├── cfd/               # CFD analysis with Eilmer/SU2
├── thermal/           # Thermal analysis with OpenFOAM
├── simulation/        # 6-DOF trajectory simulation
├── data/              # Real HIFiRE and hypersonic data
├── visualization/     # Matplotlib plotting and visualization
├── config/            # Configuration files
└── requirements.txt   # Python dependencies
```

## Real Data Sources

- HIFiRE-1, HIFiRE-2, HIFiRE-5 flight test data
- X-43A and X-51A scramjet data
- Real missile aerodynamic coefficients
- Actual thermal protection system properties

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Run complete simulation pipeline
python main.py

# Run individual components
python simulation/trajectory_sim.py
python visualization/plot_launch.py
```

## Technologies Used

- **CFD**: Eilmer4, SU2
- **Thermal**: OpenFOAM, custom TPS models
- **Simulation**: Python, SciPy, NumPy
- **Visualization**: Matplotlib, Plotly
- **Geometry**: FreeCAD, Blender
