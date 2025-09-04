#!/usr/bin/env python3
"""
Test script for open-source tools integration
"""

import subprocess
import sys
import os

def test_tool(tool_name, command):
    """Test if a tool is available and working"""
    try:
        print(f"Testing {tool_name}...")
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✓ {tool_name} is working")
            return True
        else:
            print(f"✗ {tool_name} failed")
            return False
    except FileNotFoundError:
        print(f"✗ {tool_name} not found in PATH")
        return False
    except Exception as e:
        print(f"✗ {tool_name} error: {e}")
        return False

def test_openfoam():
    """Test OpenFOAM by checking if executables exist"""
    print("Testing OpenFOAM...")
    try:
        # Check if OpenFOAM executables exist
        result1 = subprocess.run(['which', 'simpleFoam'], capture_output=True, text=True)
        result2 = subprocess.run(['which', 'blockMesh'], capture_output=True, text=True)
        
        if result1.returncode == 0 and result2.returncode == 0:
            print(f"✓ OpenFOAM is working (simpleFoam: {result1.stdout.strip()}, blockMesh: {result2.stdout.strip()})")
            return True
        else:
            print("✗ OpenFOAM executables not found")
            return False
    except Exception as e:
        print(f"✗ OpenFOAM error: {e}")
        return False

def main():
    print("Open Source Tools Integration Test")
    print("=" * 40)
    
    # Test SU2
    su2_working = test_tool("SU2", ["SU2_CFD", "--help"])
    print()
    
    # Test OpenFOAM
    openfoam_working = test_openfoam()
    print()
    
    all_working = su2_working and openfoam_working
    
    if all_working:
        print("🎉 SUCCESS: All open-source tools are properly installed!")
        print("You can now run the hypersonic simulation with real CFD and thermal analysis.")
        print()
        print("Next steps:")
        print("1. Run: python3 test_system.py")
        print("2. Run: python3 main.py")
        print("3. Check results in the output directory")
    else:
        print("⚠️  WARNING: Some tools are not working.")
        print("The simulation will fall back to simulated results for missing tools.")
    
    print("\n" + "=" * 40)

if __name__ == "__main__":
    main()
