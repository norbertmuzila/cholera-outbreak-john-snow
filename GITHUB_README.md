# 1854 London Cholera Outbreak - Interactive GIS Analysis

A comprehensive spatial analysis of the 1854 cholera outbreak in London's Soho district, validating John Snow's groundbreaking epidemiological hypothesis using Python, GIS, and interactive web mapping.

**[View Live Demo](#quick-start)** | **[Download](#installation)** | **[Documentation](#documentation)**

---

## 🎯 Project Overview

This project reproduces and extends John Snow's famous cholera analysis using modern GIS tools and Python. It demonstrates:

- **Spatial clustering** of death locations using kernel density estimation
- **Proportional symbol mapping** to visualize death counts by location
- **Voronoi/Thiessen polygon analysis** to show water pump service areas
- **Interactive web mapping** with hover tooltips and detailed popups
- **Comprehensive reporting** with statistical findings and methodology

### Key Finding

**93 deaths** concentrated on **Broad Street** in a single outbreak, with the epidemic centered on the **Broad Street Pump** - validating Snow's hypothesis that contaminated water, not miasma (bad air), caused cholera transmission.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR-USERNAME/Ghost_Map2017.git
   cd Ghost_Map2017
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate the interactive map:**
   ```bash
   python ghost_map_python.py
   ```
   This creates `ghost_map_python.html` - open it in your web browser!

5. **Generate the PDF report (optional):**
   ```bash
   python generate_report.py
   ```
   This creates `Cholera_Analysis_Report.pdf`

---

## 📊 Features

### Interactive Map (`ghost_map_python.html`)

#### Left Panel - Heatmap Controls
- **Radius slider** (1-80 px) - Adjust kernel density estimation radius
- **Blur slider** (1-80 px) - Control smoothing of the density surface
- **Opacity slider** (0.0-1.0) - Transparency of the heatmap overlay
- **Zoom slider** (10-19) - Fit the map to specific zoom level
- **Update Heatmap button** - Apply slider changes
- **Generate PDF Report button** - Information about the analysis report

#### Map Canvas
- **Kernel Density Heatmap** - Red/orange overlay showing death concentration (hottest at Broad Street)
- **Red circles** - Death locations, sized proportional to death count at that location
- **Blue markers** - Water pump locations (13 total)
- **Gray lines** - Voronoi polygon boundaries showing pump service areas

#### Right Panel - Pumps Info Table
Scrollable table showing all 13 water pumps:
- **ID** - Pump identifier
- **Name** - Pump location name
- **X_BNG, Y_BNG** - British National Grid coordinates
- **X_WGS84, Y_WGS84** - WGS84 (GPS) coordinates

#### Interactive Elements

**Hover over red circles:**
```
┌─────────────────────┐
│ 93 deaths           │
│ Broad Street        │
└─────────────────────┘
```

**Click on red circles** to see detailed popup with:
- Number of deaths
- Street name
- Date
- GPS coordinates

**Hover over blue pump markers:**
```
┌─────────────────────┐
│ Pump: Broad Street  │
└─────────────────────┘
```

**Click on pump markers** to see:
- Pump name and ID
- British National Grid coordinates
- WGS84 coordinates

### PDF Report (`Cholera_Analysis_Report.pdf`)

Comprehensive 15+ page report including:
- **Executive Summary** - Project overview and key finding
- **Methodology** - All 6 analysis steps explained
- **Key Findings** - Statistical results and interpretation
- **Tables** - Top 10 streets by deaths; all pump locations
- **Conclusions** - Supporting John Snow's hypothesis
- **How to Use the Map** - Instructions for interactive features

---

## 📁 File Structure

```
Ghost_Map2017/
├── ghost_map_python.py          # Main script to generate interactive map
├── generate_report.py            # Script to generate PDF report
├── analyze_cholera.py            # Statistical analysis script
├── ghost_map.py                  # Original GIS analysis script
├── DEATHS.dbf                    # Death locations database
├── PUMPS.DBF                     # Pump locations database
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── README.md                     # User guide
├── QGIS_STEPS_COMPLETED.md       # QGIS methodology mapping
├── PROJECT_COMPLETION_SUMMARY.md # Project overview
└── Ghost_Map.png                 # Historical map image
```

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | Python 3.8+ | Data processing and analysis |
| **Spatial Data** | GeoPandas | Working with GIS data |
| **Data Reading** | simpledbf | Reading legacy ArcGIS DBF files |
| **Spatial Analysis** | SciPy, Shapely | Voronoi polygons and geometry |
| **Web Mapping** | Folium | Interactive web map generation |
| **Reporting** | reportlab | PDF document generation |
| **Frontend** | Leaflet.js, HTML5 | Map rendering and interaction |
| **GIS Reference** | QGIS | Workflow inspiration |

---

## 📊 Analysis Methodology

### Step 1: Data Preparation
- Load DEATHS.dbf (554 death records with coordinates)
- Load PUMPS.dbf (13 water pump locations)
- Convert to GeoDataFrames with WGS84 coordinates (EPSG:4326)

### Step 2: Tabular Analysis
- Group deaths by STREET field
- Sum COUNT values to get fatalities per street
- Identify Broad Street as the epicenter (93 deaths)

### Step 3: Proportional Symbols Mapping
- Create circle markers for each death location
- Scale radius proportional to death count
- Red color distinguishes deaths from pumps (blue)

### Step 4: Kernel Density Estimation
- Apply Gaussian kernel density estimation to death points
- Weight each point by death count
- Generate smooth density surface with interactive controls

### Step 5: Service Area Analysis
- Compute Voronoi (Thiessen) diagram for pump locations
- Each polygon represents nearest-neighbor service area
- Overlay deaths onto service areas for analysis

### Step 6: Spatial Statistics
- Calculate weighted mean center of deaths
- Compute distances from mean to nearest pump
- Perform spatial joins to quantify deaths per pump area

---

## 📈 Key Results

| Metric | Value |
|--------|-------|
| **Total Deaths Recorded** | 554 |
| **Deaths on Broad Street** | 93 (16.8%) |
| **Streets Affected** | 50+ |
| **Water Pumps Analyzed** | 13 |
| **Outbreak Duration** | August-September 1854 |
| **Key Location** | Broad Street Pump, Soho, London |

### Top 5 Streets by Fatalities
1. Broad Street - 93 deaths
2. Berwick Street - 48 deaths
3. Marshall Street - 39 deaths
4. Saint Anns Court - 27 deaths
5. Wardour Street - 24 deaths

---

## 🎓 Historical Context

In 1854, John Snow proposed a radical theory: cholera spreads through **contaminated water**, not through the air (miasma theory). This analysis validates his hypothesis:

1. **Death cluster** at Broad Street Pump (not random)
2. **Few deaths** in Broad Street Pump service area outside the cluster
3. **Nearby pumps** (Golden Square, Oxford Street) had far fewer associated deaths

Snow's recommendation to remove the Broad Street Pump handle is considered the birth of modern epidemiology.

---

## 🔧 Usage Examples

### Generate map and open in browser (Windows)
```bash
python ghost_map_python.py
start ghost_map_python.html
```

### Generate map and open in browser (Mac/Linux)
```bash
python ghost_map_python.py
open ghost_map_python.html  # Mac
xdg-open ghost_map_python.html  # Linux
```

### Generate PDF report
```bash
python generate_report.py
```

### Re-run analysis with custom parameters
Edit `ghost_map_python.py` and modify:
- Heatmap radius, blur, opacity defaults
- Voronoi polygon styling
- Death circle sizing

---

## 📝 Data Sources

- **DEATHS.dbf** - Historical cholera death locations in Soho, 1854
  - Columns: DEATH_ID, COUNT, X_BNG, Y_BNG, X_WGS84, Y_WGS84, STREET, SIM_DATE

- **PUMPS.dbf** - Water pump locations in London, 1854
  - Columns: PUMP_ID, NAME, X_BNG, Y_BNG, X_WGS84, Y_WGS84

Both datasets use dual coordinate systems:
- **British National Grid (BNG)** - EPSG:27700 (metric projection)
- **WGS84** - EPSG:4326 (GPS/Web standard)

---

## 🐛 Troubleshooting

### Map doesn't display
- Ensure you're opening `ghost_map_python.html` in a modern web browser (Chrome, Firefox, Safari, Edge)
- Check browser console (F12) for JavaScript errors
- Verify internet connection for CDN resources (Leaflet, Font Awesome)

### Pumps info table is empty
- Ensure `PUMPS.DBF` file is in the same directory as the script
- Verify the file isn't corrupted: `python -c "from simpledbf import Dbf5; print(Dbf5('PUMPS.DBF').to_dataframe())"`

### PDF report won't generate
- Ensure `reportlab` is installed: `pip install reportlab`
- Verify `DEATHS.dbf` and `PUMPS.DBF` are present
- Check disk space and write permissions

### Performance issues with large maps
- Reduce heatmap radius for faster rendering
- Close other applications
- Use Chrome/Firefox (best performance)

---

## 📚 Documentation

- **README.md** - User guide and quick start
- **QGIS_STEPS_COMPLETED.md** - QGIS methodology mapping
- **PROJECT_COMPLETION_SUMMARY.md** - Project overview
- **Code comments** - Inline documentation in Python scripts

---

## 🤝 Contributing

Contributions welcome! Areas for enhancement:
- [ ] Add directional distribution ellipse
- [ ] Hot spot analysis (Gi* statistic)
- [ ] Time-series animation
- [ ] Mortality rate regression analysis
- [ ] 3D terrain visualization
- [ ] Mobile responsive design

---

## 📄 License

This project is provided for educational purposes.

Historical data sourced from John Snow's original research and modern GIS datasets.

---

## 🙏 Acknowledgments

- **John Snow** - Original cholera investigation and hypothesis (1854)
- **GeoPandas** - For excellent GIS tools in Python
- **Folium** - For beautiful interactive mapping
- **Leaflet.js** - For robust web mapping library

---

## 📧 Contact & Support

For issues, questions, or suggestions:
1. Check the **Troubleshooting** section
2. Review **Methodology** for technical details
3. Open an issue on GitHub

---

## 📊 Map Preview

The interactive map includes:
- **Kernel density heatmap** showing death concentration
- **Proportional circles** at each death location
- **Pump markers** with service area boundaries (Voronoi)
- **Interactive controls** for real-time parameter adjustment
- **Hover tooltips** for quick information
- **Click popups** for detailed data

### Features at a Glance
✅ Heatmap with adjustable parameters (radius, blur, opacity)
✅ Proportional symbol mapping (death counts)
✅ Voronoi service area analysis
✅ Pump information sidebar table
✅ Interactive tooltips on hover
✅ Detailed popups on click
✅ PDF report generation
✅ Comprehensive documentation

---

**Generated using Python GIS tools. Analysis validates John Snow's 1854 cholera hypothesis.** 🗺️🔬

Last updated: March 2026
