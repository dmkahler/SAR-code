#!/usr/bin/env python3
import glob
import math
import os
import sys
from osgeo import gdal

gdal.UseExceptions()

def get_wgs84_bounds(tif_path):
    # gdal.Info automatically reprojects the extent to WGS84 (Lon, Lat)
    info = gdal.Info(tif_path, format="json")
    coords = info["wgs84Extent"]["coordinates"][0]

    lons = [pt[0] for pt in coords]
    lats = [pt[1] for pt in coords]
    return min(lats), max(lats), min(lons), max(lons)

def main():
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."

    tifs = glob.glob(os.path.join(target_dir, "**", "*.tif"), recursive=True)
    if not tifs:
        print(f"No .tif files found in: {target_dir}")
        sys.exit(1)

    south_list, north_list, west_list, east_list = [], [], [], []

    for tif in tifs:
        try:
            s, n, w, e = get_wgs84_bounds(tif)
            south_list.append(s)
            north_list.append(n)
            west_list.append(w)
            east_list.append(e)
        except Exception as err:
            print(f"Warning: Skipping {os.path.basename(tif)} ({err})")

    whole_s = math.floor(min(south_list))
    whole_n = math.ceil(max(north_list))
    whole_w = math.floor(min(west_list))
    whole_e = math.ceil(max(east_list))

    print(f"Scanned {len(south_list)} GeoTIFF(s)")
    print(f"Exact Extent (WGS84)     -> North: {max(north_list):.4f}, South: {min(south_list):.4f}, West: {min(west_list):.4f}, East: {max(east_list):.4f}")
    print(f"CDS Integer Bounding Box -> North: {whole_n}, South: {whole_s}, West: {whole_w}, East: {whole_e}")

if __name__ == "__main__":
    main()

