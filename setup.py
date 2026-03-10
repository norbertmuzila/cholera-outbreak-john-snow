#!/usr/bin/env python3
"""
Setup script for 1854 London Cholera Outbreak - Interactive GIS Analysis
This script automates the setup process for running the analysis.
"""

import os
import sys
import subprocess

def main():
    print("=" * 70)
    print("1854 LONDON CHOLERA OUTBREAK - INTERACTIVE GIS ANALYSIS")
    print("Setup and Installation Script")
    print("=" * 70)
    print()
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ ERROR: Python 3.7+ is required.")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    
    print(f"✓ Python version: {sys.version.split()[0]}")
    print()
    
    # Check required data files
    print("Checking data files...")
    required_files = ['DEATHS.dbf', 'PUMPS.DBF']
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file} found")
        else:
            print(f"❌ {file} NOT found")
            sys.exit(1)
    print()
    
    # Install dependencies
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        sys.exit(1)
    print()
    
    # Generate map
    print("Generating interactive map...")
    try:
        from simpledbf import Dbf5
        import geopandas as gpd
        subprocess.check_call([sys.executable, "ghost_map_python.py"])
        print("✓ Map generated: ghost_map_python.html")
    except Exception as e:
        print(f"❌ Failed to generate map: {e}")
        sys.exit(1)
    print()
    
    # Summary
    print("=" * 70)
    print("SETUP COMPLETE! 🎉")
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. Open 'ghost_map_python.html' in your web browser")
    print("2. Explore the interactive map:")
    print("   - Adjust heatmap parameters on the left")
    print("   - View pump information on the right")
    print("   - Hover over points for quick info")
    print("   - Click on points for detailed information")
    print()
    print("Optional:")
    print("   - Generate PDF report: python generate_report.py")
    print()
    print("For more information, see README.md or GITHUB_README.md")
    print()

if __name__ == "__main__":
    main()
