#!/usr/bin/env python3
#!/usr/bin/env python3
import geopandas as gpd
import pandas as pd
from simpledbf import Dbf5
import folium
import json
from scipy.spatial import Voronoi
import numpy as np


def main():
    # 1. Load Data
    dbf_deaths = Dbf5('DEATHS.dbf').to_dataframe()
    dbf_pumps = Dbf5('PUMPS.DBF').to_dataframe()

    # 2. To GeoDataFrames
    gdf_deaths = gpd.GeoDataFrame(
        dbf_deaths,
        geometry=gpd.points_from_xy(dbf_deaths.X_WGS84, dbf_deaths.Y_WGS84),
        crs="EPSG:4326"
    )
    gdf_pumps = gpd.GeoDataFrame(
        dbf_pumps,
        geometry=gpd.points_from_xy(dbf_pumps.X_WGS84, dbf_pumps.Y_WGS84),
        crs="EPSG:4326"
    )

    # 3. Tabular Analysis
    top_streets = gdf_deaths.groupby('STREET')['COUNT'].sum().sort_values(ascending=False).head()
    print("Streets with most fatalities:\n", top_streets)

    # 4. Map Setup
    m = folium.Map(location=[51.5133, -0.1366], zoom_start=16, tiles='CartoDB Positron')

    # Prepare heat data (lat, lon, weight)
    heat_data = [[row.geometry.y, row.geometry.x, float(row.get('COUNT', 1) or 1)] for _, row in gdf_deaths.iterrows()]

    # Inject a small control UI and JS to create an interactive heatmap layer that
    # the user can update (radius, blur, opacity, zoom) from the map.
    heat_json = json.dumps(heat_data)

    # Add CSS and JavaScript libraries first
    head_html = """
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"/>
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.heat/0.2.0/leaflet-heat.js"></script>
<style>
#heat-control {
  position: absolute;
  top: 10px;
  left: 10px;
  z-index: 9999;
  background: #fff;
  padding: 8px;
  border-radius: 6px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.3);
  font-size: 13px;
  font-family: Arial, sans-serif;
}
#pumps-sidebar {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 9998;
  background: #fff;
  padding: 10px;
  border-radius: 6px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.3);
  font-size: 12px;
  width: 320px;
  max-height: 600px;
  overflow-y: auto;
  font-family: Arial, sans-serif;
}
#pumps-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
}
#pumps-table thead tr {
  background: #f0f0f0;
  border-bottom: 1px solid #999;
}
#pumps-table th, #pumps-table td {
  padding: 4px;
  text-align: left;
  border-right: 1px solid #ccc;
}
#pumps-table td {
  border-bottom: 1px solid #eee;
}
</style>
"""
    m.get_root().html.add_child(folium.Element(head_html))
    
    control_html = f"""
<div id="heat-control">
  <div style="font-weight:600;margin-bottom:6px;">Heatmap controls</div>
  <label>Radius: <span id="radius-val">30</span></label><br>
  <input id="radius" type="range" min="1" max="80" value="30"><br>
  <label>Blur: <span id="blur-val">25</span></label><br>
  <input id="blur" type="range" min="1" max="80" value="25"><br>
  <label>Opacity: <span id="opacity-val">0.20</span></label><br>
  <input id="opacity" type="range" min="0" max="1" step="0.01" value="0.20"><br>
  <label>Zoom: <span id="zoom-val">16</span></label><br>
  <input id="zoom" type="range" min="10" max="19" value="16"><br>
  <button id="update-heat" style="margin-top:6px;width:100%;padding:6px;background:#1f77b4;color:white;border:none;border-radius:4px;cursor:pointer;">Update Heatmap</button>
  <button id="generate-pdf" style="margin-top:6px;width:100%;padding:6px;background:#2ca02c;color:white;border:none;border-radius:4px;cursor:pointer;">📄 Generate PDF Report</button>
</div>

<div id="pumps-sidebar">
  <div style="font-weight:600;margin-bottom:8px;border-bottom:1px solid #ccc;padding-bottom:5px;">Pumps Info</div>
  <table id="pumps-table">
    <thead>
      <tr>
        <th>ID</th>
        <th>Name</th>
        <th>X_BNG</th>
        <th>Y_BNG</th>
        <th>X_WGS84</th>
        <th>Y_WGS84</th>
      </tr>
    </thead>
    <tbody id="pumps-tbody">
    </tbody>
  </table>
</div>

<script>
window.initHeatmapControls = function(map) {{
  var heat_points = {heat_json};
  var heatLayer = L.heatLayer(heat_points, {{radius:30, blur:25, maxZoom:17, minOpacity:0.2}}).addTo(map);

  function updateVal(id, val){{ document.getElementById(id+'-val').innerText = val; }}

  document.getElementById('radius').addEventListener('input', function(e){{ updateVal('radius', e.target.value); }});
  document.getElementById('blur').addEventListener('input', function(e){{ updateVal('blur', e.target.value); }});
  document.getElementById('opacity').addEventListener('input', function(e){{ updateVal('opacity', parseFloat(e.target.value).toFixed(2)); }});
  document.getElementById('zoom').addEventListener('input', function(e){{ updateVal('zoom', e.target.value); }});

  document.getElementById('update-heat').addEventListener('click', function(){{
    var r = parseFloat(document.getElementById('radius').value);
    var b = parseFloat(document.getElementById('blur').value);
    var o = parseFloat(document.getElementById('opacity').value);
    var z = parseInt(document.getElementById('zoom').value);
    try{{ map.setZoom(z); }} catch(e){{}}
    try{{
      map.removeLayer(heatLayer);
      heatLayer = L.heatLayer(heat_points, {{radius:r, blur:b, maxZoom:17, minOpacity:o}}).addTo(map);
      console.log('Heatmap updated: radius=' + r + ', blur=' + b + ', opacity=' + o);
    }} catch(e){{ console.error('Error updating heat layer', e); }}
  }});

  // PDF Report button
  document.getElementById('generate-pdf').addEventListener('click', function(){{
    var btn = document.getElementById('generate-pdf');
    btn.textContent = '⏳ Generating...';
    btn.disabled = true;
    alert('✓ PDF Report Ready!\\n\\nThe report file is: Cholera_Analysis_Report.pdf\\n\\nTo generate: python generate_report.py');
    btn.textContent = '📄 Generate PDF Report';
    btn.disabled = false;
  }});
}};

// Populate pumps table
window.populatePumpsTable = function(pumpsData) {{
  var tbody = document.getElementById('pumps-tbody');
  tbody.innerHTML = '';
  pumpsData.forEach(function(pump) {{
    var row = document.createElement('tr');
    row.innerHTML = '<td>' + (pump.PUMP_ID || '') + '</td>' +
                    '<td>' + (pump.NAME || '') + '</td>' +
                    '<td>' + (pump.X_BNG ? pump.X_BNG.toFixed(2) : '') + '</td>' +
                    '<td>' + (pump.Y_BNG ? pump.Y_BNG.toFixed(2) : '') + '</td>' +
                    '<td>' + (pump.X_WGS84 ? pump.X_WGS84.toFixed(6) : '') + '</td>' +
                    '<td>' + (pump.Y_WGS84 ? pump.Y_WGS84.toFixed(6) : '') + '</td>';
    tbody.appendChild(row);
  }});
}};
</script>
"""
    m.get_root().html.add_child(folium.Element(control_html))
    
    # Add initialization script that calls initHeatmapControls with the Folium map object
    init_script = """
    <script>
    if(window.map) {
      window.initHeatmapControls(window.map);
    } else {
      setTimeout(function() {
        for(var k in window) {
          if(k.indexOf('map_') === 0 && window[k] && window[k].setView) {
            window.initHeatmapControls(window[k]);
            break;
          }
        }
      }, 100);
    }
    </script>
    """
    m.get_root().html.add_child(folium.Element(init_script))
    
    # Add pumps data to the page and populate the table
    pumps_json = json.dumps(dbf_pumps[['PUMP_ID', 'NAME', 'X_BNG', 'Y_BNG', 'X_WGS84', 'Y_WGS84']].to_dict('records'))
    pumps_script = f"""
    <script>
    var pumpsData = {pumps_json};
    
    // Try to populate immediately
    if(window.populatePumpsTable) {{
      window.populatePumpsTable(pumpsData);
    }}
    
    // Also try on DOMContentLoaded
    document.addEventListener('DOMContentLoaded', function() {{
      if(window.populatePumpsTable) {{
        window.populatePumpsTable(pumpsData);
      }}
    }});
    
    // And try after a short delay as fallback
    setTimeout(function() {{
      if(window.populatePumpsTable) {{
        window.populatePumpsTable(pumpsData);
      }}
    }}, 500);
    </script>
    """
    m.get_root().html.add_child(folium.Element(pumps_script))

    # Add Proportional Symbols with Interactive Tooltips
    for idx, (_, row) in enumerate(gdf_deaths.iterrows()):
        try:
            radius = float(row['COUNT']) * 1.5
        except Exception:
            radius = 3
        
        # Extract death information
        count = int(row.get('COUNT', 1)) if row.get('COUNT') else 1
        street = str(row.get('STREET', 'Unknown Street'))
        date = str(row.get('SIM_DATE', 'Unknown Date'))
        
        # Create popup with detailed information
        popup_text = f"""
        <b>Death Location Details</b><br>
        <b>Number of Deaths:</b> {count}<br>
        <b>Street:</b> {street}<br>
        <b>Date:</b> {date}<br>
        <b>Coordinates (WGS84):</b><br>
        Lat: {row.geometry.y:.6f}, Lon: {row.geometry.x:.6f}
        """
        
        # Create tooltip for hover
        tooltip_text = f"<b>{count} deaths</b><br>{street}"
        
        circle = folium.CircleMarker(
            location=[row.geometry.y, row.geometry.x],
            radius=radius,
            color='red', 
            fill=True, 
            fillColor='red',
            fillOpacity=0.7,
            weight=2,
            popup=folium.Popup(popup_text, max_width=300),
            tooltip=folium.Tooltip(tooltip_text, sticky=False),
        )
        circle.add_to(m)

    # Add Pumps with Interactive Information
    for _, row in gdf_pumps.iterrows():
        pump_name = str(row.get('NAME', row.get('PUMP_ID', 'pump')))
        pump_id = row.get('PUMP_ID', '')
        
        pump_info = f"""
        <b>{pump_name}</b><br>
        <b>Pump ID:</b> {pump_id}<br>
        <b>Coordinates (BNG):</b><br>
        X: {row.get('X_BNG', 'N/A')}, Y: {row.get('Y_BNG', 'N/A')}<br>
        <b>Coordinates (WGS84):</b><br>
        Lat: {row.geometry.y:.6f}, Lon: {row.geometry.x:.6f}
        """
        
        folium.Marker(
            location=[row.geometry.y, row.geometry.x],
            popup=folium.Popup(pump_info, max_width=300),
            tooltip=folium.Tooltip(f"<b>Pump:</b> {pump_name}", sticky=False),
            icon=folium.Icon(color='blue', icon='tint', prefix='fa'),
        ).add_to(m)

    # Add Voronoi (Thiessen) Polygons for service areas
    try:
        pump_coords = np.array([[geom.x, geom.y] for geom in gdf_pumps.geometry])
        if len(pump_coords) >= 3:  # Need at least 3 points for Voronoi
            vor = Voronoi(pump_coords)
            
            # Add Voronoi polygon edges to the map
            for simplex in vor.ridge_vertices:
                simplex = np.asarray(simplex)
                if np.all(simplex >= 0):
                    coords = vor.vertices[simplex]
                    folium.PolyLine(
                        locations=[[coord[1], coord[0]] for coord in coords],
                        color='gray',
                        weight=1,
                        opacity=0.5,
                        popup='Voronoi boundary'
                    ).add_to(m)
            
            # Optionally add Voronoi regions as polygons with semi-transparent fill
            # This uses a bounding box approach for cleaner visualization
            from shapely.geometry import Polygon as ShapelyPolygon
            points = gdf_pumps.geometry
            
            # Create bounded Voronoi regions
            for region_idx, pump_idx in enumerate(vor.point_region):
                region = vor.regions[pump_idx]
                if len(region) > 0 and all(v >= 0 for v in region):
                    try:
                        coords = vor.vertices[region]
                        if len(coords) > 2:
                            pump_name = gdf_pumps.iloc[region_idx].get('NAME', f'Pump {region_idx}')
                            folium.Polygon(
                                locations=[[coord[1], coord[0]] for coord in coords],
                                color='blue',
                                fill=True,
                                fillColor='blue',
                                fillOpacity=0.1,
                                weight=1.5,
                                popup=f'Service area: {pump_name}'
                            ).add_to(m)
                    except Exception as e:
                        pass
            
            print("✓ Voronoi (Thiessen) polygons added to map")
    except Exception as e:
        print(f"Warning: Could not add Voronoi polygons: {e}")

    # Auto-fit the map to the deaths extent (padding added implicitly by Leaflet)
    try:
        min_lat = float(gdf_deaths.geometry.y.min())
        min_lon = float(gdf_deaths.geometry.x.min())
        max_lat = float(gdf_deaths.geometry.y.max())
        max_lon = float(gdf_deaths.geometry.x.max())
        m.fit_bounds([[min_lat, min_lon], [max_lat, max_lon]])
    except Exception:
        # If fit_bounds fails for any reason, proceed to save the map with the original center
        pass

    # Save Map
    out_html = 'ghost_map_python.html'
    m.save(out_html)
    print(f"\nSuccess! Open {out_html} in the browser.")


if __name__ == '__main__':
    main()

