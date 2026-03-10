#!/usr/bin/env python3
"""ghost_map.py

Read legacy ArcGIS DBF files with simpledbf, convert to GeoDataFrames with geopandas,
compute nearest pump for each death, and write output CSVs and an optional folium map.

Usage:
  python ghost_map.py --deaths DEATHS.dbf --pumps PUMPS.DBF --out outputs

If coordinate column names are non-standard the script will try to auto-detect
common column names (lon/lat, x/y, easting/northing, longitude/latitude).
You can override detected column names with --deaths-coords and --pumps-coords.
"""
import argparse
import os
import sys
from pathlib import Path

def import_or_exit(name, install_hint=None):
    try:
        return __import__(name)
    except Exception as e:
        print(f"Missing dependency: {name}.", file=sys.stderr)
        if install_hint:
            print(install_hint, file=sys.stderr)
        raise

pd = import_or_exit('pandas', "Install with: python -m pip install pandas")
gpd = import_or_exit('geopandas', "Install with: python -m pip install geopandas")
from shapely.geometry import Point

try:
    # simpledbf provides SimpleDBF or Dbf5 depending on version
    from simpledbf import SimpleDBF  # type: ignore
    def dbf_to_df(path):
        return SimpleDBF(path).to_dataframe()
except Exception:
    try:
        from simpledbf import Dbf5  # type: ignore
        def dbf_to_df(path):
            return Dbf5(path).to_dataframe()
    except Exception:
        def dbf_to_df(path):
            raise RuntimeError("simpledbf is required: python -m pip install simpledbf")

def find_coord_columns(df):
    # Return tuple (x_col, y_col) or (None, None)
    cols = [c.lower() for c in df.columns]
    name_map = {c.lower(): c for c in df.columns}

    pairs = [
        ('lon', 'lat'),
        ('x', 'y'),
        ('longitude', 'latitude'),
        ('easting', 'northing'),
        ('long', 'lat'),
    ]
    for a, b in pairs:
        if a in cols and b in cols:
            return name_map[a], name_map[b]
    # try any columns named like lon* and lat*
    lon = next((c for c in cols if c.startswith('lon') or c == 'longitude'), None)
    lat = next((c for c in cols if c.startswith('lat') or c == 'latitude'), None)
    if lon and lat:
        return name_map[lon], name_map[lat]
    return None, None

def df_to_gdf(df, x_col=None, y_col=None, crs='EPSG:4326'):
    if x_col is None or y_col is None:
        x_col, y_col = find_coord_columns(df)
        if x_col is None:
            raise ValueError('Could not auto-detect coordinate columns; please pass --deaths-coords or --pumps-coords')
    # convert to numeric
    df = df.copy()
    df[x_col] = pd.to_numeric(df[x_col], errors='coerce')
    df[y_col] = pd.to_numeric(df[y_col], errors='coerce')
    df = df.dropna(subset=[x_col, y_col])
    geom = gpd.points_from_xy(df[x_col], df[y_col])
    return gpd.GeoDataFrame(df, geometry=geom, crs=crs)

def sjoin_nearest_safe(left_gdf, right_gdf, how='left', max_distance=None):
    # geopandas.sjoin_nearest exists in modern geopandas; use it when available
    try:
        return gpd.sjoin_nearest(left_gdf, right_gdf, how=how, max_distance=max_distance, distance_col='distance')
    except Exception:
        # fallback: brute-force nearest using spatial index
        right_sindex = right_gdf.sindex
        right_geoms = right_gdf.geometry.values
        import numpy as np
        nearest_indexes = []
        distances = []
        for pt in left_gdf.geometry.values:
            if pt is None:
                nearest_indexes.append(None)
                distances.append(None)
                continue
            possible = list(right_sindex.nearest(pt.bounds, 1))
            if not possible:
                nearest_indexes.append(None)
                distances.append(None)
                continue
            idx = possible[0]
            nearest_indexes.append(idx)
            distances.append(pt.distance(right_geoms[idx]))
        right_sub = right_gdf.reset_index(drop=True).loc[[i for i in nearest_indexes if i is not None]]
        # attach via index mapping
        out = left_gdf.reset_index(drop=True).copy()
        # create columns from right_gdf with None default
        for col in right_gdf.columns:
            out[f'right_{col}'] = None
        for i, idx in enumerate(nearest_indexes):
            if idx is None:
                continue
            for col in right_gdf.columns:
                out.at[i, f'right_{col}'] = right_gdf.iloc[idx][col]
        out['distance'] = distances
        return out

def make_folium_map(deaths_gdf, pumps_gdf, out_html):
    try:
        import folium
    except Exception:
        print('folium not installed; skipping HTML map generation')
        return
    # center map on deaths mean
    mean_x = deaths_gdf.geometry.x.mean()
    mean_y = deaths_gdf.geometry.y.mean()
    m = folium.Map(location=[mean_y, mean_x], zoom_start=14)
    # add pumps
    for _, r in pumps_gdf.iterrows():
        folium.CircleMarker(location=[r.geometry.y, r.geometry.x], radius=5, color='blue', fill=True, fill_opacity=0.7,
                            popup=str(r.get('pump_id', r.name))).add_to(m)
    # add deaths (cluster maybe)
    from folium.plugins import MarkerCluster
    cluster = MarkerCluster()
    for _, r in deaths_gdf.iterrows():
        folium.CircleMarker(location=[r.geometry.y, r.geometry.x], radius=3, color='red', fill=True, fill_opacity=0.5).add_to(cluster)
    cluster.add_to(m)
    m.save(out_html)
    print(f'Wrote map HTML to {out_html}')

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--deaths', default='DEATHS.dbf', help='Path to DEATHS dbf')
    p.add_argument('--pumps', default='PUMPS.DBF', help='Path to PUMPS dbf')
    p.add_argument('--out', default='outputs', help='Output directory')
    p.add_argument('--deaths-coords', nargs=2, metavar=('XCOL','YCOL'), help='Override deaths coordinate columns (x y)')
    p.add_argument('--pumps-coords', nargs=2, metavar=('XCOL','YCOL'), help='Override pumps coordinate columns (x y)')
    p.add_argument('--crs', default='EPSG:4326', help='CRS for created GeoDataFrames (default EPSG:4326)')
    args = p.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # read DBFs
    print(f'Reading deaths DBF: {args.deaths}')
    deaths_df = dbf_to_df(args.deaths)
    print(f'Reading pumps DBF: {args.pumps}')
    pumps_df = dbf_to_df(args.pumps)

    deaths_x, deaths_y = (args.deaths_coords if args.deaths_coords else (None, None))
    pumps_x, pumps_y = (args.pumps_coords if args.pumps_coords else (None, None))

    deaths_gdf = df_to_gdf(deaths_df, deaths_x, deaths_y, crs=args.crs)
    pumps_gdf = df_to_gdf(pumps_df, pumps_x, pumps_y, crs=args.crs)

    # ensure pumps have an id
    if 'pump_id' not in pumps_gdf.columns:
        pumps_gdf = pumps_gdf.reset_index(drop=True)
        pumps_gdf['pump_id'] = pumps_gdf.index.astype(str)

    # nearest join: attach pump info to each death
    print('Performing nearest-pump spatial join...')
    joined = sjoin_nearest_safe(deaths_gdf, pumps_gdf[['pump_id','geometry']], how='left')

    # joined may contain pump_id in column 'pump_id' or 'pump_id_right' depending on method
    if 'pump_id' in joined.columns:
        joined['nearest_pump_id'] = joined['pump_id']
    else:
        # try common alternate
        for c in joined.columns:
            if c.endswith('pump_id'):
                joined['nearest_pump_id'] = joined[c]
                break
    # save deaths with nearest pump info
    deaths_out = out_dir / 'deaths_with_nearest_pump.csv'
    joined.drop(columns='geometry', errors='ignore').to_csv(deaths_out, index=False)
    print(f'Wrote {deaths_out}')

    # count deaths per pump
    counts = joined.groupby('nearest_pump_id').size().rename('death_count').reset_index()
    counts = counts.rename(columns={'nearest_pump_id':'pump_id'})
    pumps_counts = pumps_gdf.merge(counts, on='pump_id', how='left')
    pumps_counts['death_count'] = pumps_counts['death_count'].fillna(0).astype(int)
    pumps_out = out_dir / 'pumps_death_counts.csv'
    pumps_counts.drop(columns='geometry', errors='ignore').to_csv(pumps_out, index=False)
    print(f'Wrote {pumps_out}')

    # optional folium map
    try:
        make_folium_map(deaths_gdf, pumps_gdf, str(out_dir / 'ghost_map.html'))
    except Exception as e:
        print('Failed to create folium map:', e)

    print('Done.')

if __name__ == '__main__':
    main()
