#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# To prepare for MintPy and maintain compatability for the outputs with GIS.

# Clip a bunch of geotiffs to the same area
import os
import glob
from osgeo import gdal
gdal.UseExceptions()
import time
from multiprocessing import Pool

# custom function to reproject and crop
# Note: reprojection is needed so that output is compatible with Google Earth (kmz) format
# New parallel code
def crop_and_save(fn):
    base = os.path.splitext(fn)[0]
    print("Processing:", base)
    tout = base + ".trns.tif"
    wout = base + ".rprj.tif"
    
    try:
        ds = gdal.Translate(tout, fn, projWin=[ulx, uly, lrx, lry])
        ds = None  # close/flush before warping
        gdal.Warp(wout, tout, srcSRS='EPSG:32617', dstSRS='EPSG:4326',
                  xRes=dx, yRes=dy, cutlineDSName=clip, cropToCutline=True)
        os.remove(tout)
        print("done:", base)
    except Exception as e:
        print("FAILED:", fn, "->", e)
        with open("hyp3_errors.log", "a") as log:
            log.write(fn + "\n")

# list all image files
ls = glob.glob('/Volumes/dmk/InSAR/NewFreeport/2022east/hyp3/*/*.tif')
lt = [f for f in ls if '.rprj.' not in f and '.trns.' not in f] # this is to check and remove previously cropped and reprojected images from the list to be processed.
ls = lt
del(lt)
num_files = len(ls)
print("Number of files to process:", num_files)

# identify the area of interest to clip.  This was done in QGIS atop one of the unwrapped images.
# Note: aoi should have the latitude and longitude CRS (EPSG:4326)
clip = "/Volumes/dmk/InSAR/NewFreeport/gis/clip/aoi_w_cors.shp"

# pixel size:
# QGIS: Warp, properties, information, resolution
# gdalinfo: take translated example (e.g., from below or QGIS) and look for pixel size.
# Note: keep any negative signs
dx = 0.000428929531351461839
dy = -0.000428929531351461839

# determine the largest area covered by all input files
# This is sufficiently fast that it will be run single-thread
corners = [gdal.Info(f, format='json')['cornerCoordinates'] for f in ls]
ulx = max(corner['upperLeft'][0] for corner in corners)
uly = min(corner['upperLeft'][1] for corner in corners)
lrx = min(corner['lowerRight'][0] for corner in corners)
lry = max(corner['lowerRight'][1] for corner in corners)
del(corners)

#input_arguments = [ls, ulx, uly, lrx, lry, clip, dx, dy]

# Body of code:
if __name__ == '__main__':
    p = Pool()
    result = p.map(crop_and_save, ls)

    p.close()
    p.join()

