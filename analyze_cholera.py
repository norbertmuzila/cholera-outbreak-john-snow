#!/usr/bin/env python3
"""analyze_cholera.py

Reads PUMPS.DBF and DEATHS.dbf using simpledbf.Dbf5, converts to GeoDataFrames using
X_WGS84/Y_WGS84 with CRS EPSG:4326, performs a tabular grouping of deaths by STREET,
prints the top 5 streets by total deaths, exports GeoJSON files, and saves a Folium map.

Usage:
  python analyze_cholera.py --deaths DEATHS.dbf --pumps PUMPS.DBF --out analysis
"""
import argparse
from pathlib import Path
import sys

def import_or_exit(name, install_hint=None):
    try:
        return __import__(name)
    except Exception:
        print(f"Missing dependency: {name}.")
        if install_hint:
            print(install_hint)
        raise

pd = import_or_exit('pandas', "Install: python -m pip install pandas")
gpd = import_or_exit('geopandas', "Install: python -m pip install geopandas")
from shapely.geometry import Point

try:
    from simpledbf import Dbf5
except Exception:
    raise RuntimeError('simpledbf.Dbf5 is required; install with: python -m pip install simpledbf')

def read_dbf_as_df(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f'{path} not found')
    return Dbf5(str(path)).to_dataframe()

def df_to_gdf_wgs84(df, x_col='X_WGS84', y_col='Y_WGS84'):
    if x_col not in df.columns or y_col not in df.columns:
        raise KeyError(f'Expected coordinate columns {x_col}, {y_col} not found')
    df = df.copy()
    df[x_col] = pd.to_numeric(df[x_col], errors='coerce')
    df[y_col] = pd.to_numeric(df[y_col], errors='coerce')
    df = df.dropna(subset=[x_col, y_col])
    geom = gpd.points_from_xy(df[x_col], df[y_col])
    return gpd.GeoDataFrame(df, geometry=geom, crs='EPSG:4326')

def make_folium_map(deaths_gdf, pumps_gdf, out_html):
    try:
        import folium
        from folium.plugins import MarkerCluster
    except Exception:
        print('folium not installed; skipping map generation')
        return
    # center map
    mean_lon = deaths_gdf.geometry.x.mean()
    mean_lat = deaths_gdf.geometry.y.mean()
    m = folium.Map(location=[mean_lat, mean_lon], zoom_start=14)
    # add pumps with popups
    for _, r in pumps_gdf.iterrows():
        popup = folium.Popup(str(r.get('NAME', r.get('PUMP_ID', 'pump'))), parse_html=True)
        folium.CircleMarker(location=[r.geometry.y, r.geometry.x], radius=5, color='blue', fill=True, fill_opacity=0.8, popup=popup).add_to(m)
    # add deaths as clustered red markers
    cluster = MarkerCluster()
    for _, r in deaths_gdf.iterrows():
        folium.CircleMarker(location=[r.geometry.y, r.geometry.x], radius=3, color='red', fill=True, fill_opacity=0.5).add_to(cluster)
    cluster.add_to(m)
    m.save(out_html)
    print(f'Wrote Folium map to {out_html}')

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--deaths', default='DEATHS.dbf')
    p.add_argument('--pumps', default='PUMPS.DBF')
    p.add_argument('--out', default='analysis')
    args = p.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    print('Reading DBF files...')
    deaths_df = read_dbf_as_df(args.deaths)
    pumps_df = read_dbf_as_df(args.pumps)

    print('Converting to GeoDataFrames (X_WGS84/Y_WGS84, EPSG:4326)')
    deaths_gdf = df_to_gdf_wgs84(deaths_df, 'X_WGS84', 'Y_WGS84')
    pumps_gdf = df_to_gdf_wgs84(pumps_df, 'X_WGS84', 'Y_WGS84')

    # Tabular analysis: group deaths by STREET and sum COUNT
    if 'STREET' in deaths_gdf.columns and 'COUNT' in deaths_gdf.columns:
        grouped = deaths_gdf.groupby('STREET')['COUNT'].sum().sort_values(ascending=False)
        top5 = grouped.head(5)
        print('\nTop 5 streets by total deaths:')
        print(top5.to_string())
    else:
        print('STREET or COUNT column missing from DEATHS data; cannot group')

    # Export GeoJSONs
    deaths_geojson = out_dir / 'deaths.geojson'
    pumps_geojson = out_dir / 'pumps.geojson'
    print(f'Exporting GeoJSONs to {out_dir} ...')
    deaths_gdf.to_file(deaths_geojson, driver='GeoJSON')
    pumps_gdf.to_file(pumps_geojson, driver='GeoJSON')
    print(f'Wrote {deaths_geojson} and {pumps_geojson}')

    # Make folium map
    make_folium_map(deaths_gdf, pumps_gdf, str(out_dir / 'cholera_map.html'))

    print('Analysis complete. Outputs in:', out_dir)

if __name__ == '__main__':
    main()
