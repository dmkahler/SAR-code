# OFFLINE ERA5 PREPARATION FOR MINTPY / PYAPS (HYP3 WORKFLOW)

## Overview
When the Copernicus Climate Data Store (CDS) API is slow or congested, downloading
ERA5 files directly inside MintPy can stall processing. Instead, you can manually
download individual ERA5 GRIB files from the CDS web portal and prepare them for
offline use in MintPy/PyAPS.

## Method  
### Step 1: Extract Required UTC Dates and Rounded Hours

Use `get_era5_times.sh` to scan your ASF HyP3 folders, extract all unique acquisition timestamps, and round them to the nearest integer UTC hour (including midnight rollovers).

1. Save the script as `get_era5_times.sh` and make it executable:
   chmod +x get_era5_times.sh
2. Run it against your HyP3 products folder:
   ./get_era5_times.sh /path/to/hyp3_products
3. Note the printed Year, Month, Day, and Hour (UTC) values for each scene.

[Script: get_era5_times.sh]

### Step 2: Extract Bounding Box for CDS Download  
Use `get_bbox.py` to scan your HyP3 GeoTIFFs, convert their UTM coordinates
to WGS84, and round the outer extent to integer degrees (South and West rounded
down; North and East rounded up) to match PyAPS naming conventions.

1. Save the script as `get_hyp3_bbox.py`.
2. Activate your relevant Conda environment and run it on your HyP3 directory:
- - conda activate mintpy
- - python get_hyp3_bbox.py /path/to/hyp3_products
3. Enter the printed North, South, West, and East integer values into the CDS download form.

[Script: get_bbox.py]

### Step 3: Download Individual GRIB Files from CDS
From the CDS dataset "[ERA5 hourly data on pressure levels from 1940 to present](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels?tab=download)",
download **one** separate file per date/hour from Step 1 using these exact settings:

- Product type:      Reanalysis
- Variables:         Geopotential, Temperature, Specific humidity (all 3)
- Pressure levels:   All 37 levels (1 hPa to 1000 hPa)
- Date & Time:       Single Year, Month, Day, and rounded Hour (UTC) from Step 1
- Geographical area: Whole available region OR bounding box from step 2 with the values rounded outward to integer degrees (N, W, S, E)
- Data format:       GRIB (unarchived; if downloaded as .zip, extract first)

https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels?tab=download

### Step 4: Rename Files for MintPy/PyAPS
CDS downloads use arbitrary filenames. Use `rename_era5.py` to read the internal
GRIB headers (date, time, and bounding box) and rename every file to match the
exact `ERA5_*.grb` format PyAPS expects.

1. Save `rename_era5.py` in the directory containing your downloaded `.grib` files.
2. Activate your MintPy Conda environment and run the script:
   conda activate mintpy
   python rename_era5.py

[Script: rename_era5.py]

### Step 5: Place Files in <WEATHER_DIR> for Offline Use
1. Create an `ERA5` subfolder inside your MintPy weather directory and move all
   renamed `.grb` files into it:
   mkdir -p /path/to/weather_dir/ERA5
   mv ERA5_*.grb /path/to/weather_dir/ERA5/
2. Point MintPy to `weather_dir` in your `.cfg` template (or via `WEATHER_DIR`):
   mintpy.troposphericDelay.method     = pyaps
   mintpy.troposphericDelay.weatherDir = /path/to/weather_dir

MintPy will automatically detect the matching `ERA5_*.grb` files and skip the
CDS API download step completely.

## Conclusion  
Another option that has been suggested is to use the NASA Opera dataset.  

*This .md and related scripts were generated with Google Gemini based on prompts.*  
