import glob
import os
import pygrib

def format_lat(lat):
    lat = int(round(lat))
    return f"N{lat}" if lat >= 0 else f"S{abs(lat)}"

def format_lon(lon):
    lon = int(round(lon))
    if lon > 180:
        lon -= 360
    return f"E{lon}" if lon >= 0 else f"W{abs(lon)}"

grib_files = glob.glob("*.grib") + glob.glob("*.grb")

for f in sorted(grib_files):
    if f.startswith("ERA5_") and f.endswith(".grb"):
        continue

    try:
        grbs = pygrib.open(f)
        msg = grbs[1]

        date_str = str(msg.validityDate)
        hour_str = f"{int(msg.validityTime // 100):02d}"

        s_lat = msg.latitudeOfLastGridPointInDegrees
        n_lat = msg.latitudeOfFirstGridPointInDegrees
        w_lon = msg.longitudeOfFirstGridPointInDegrees
        e_lon = msg.longitudeOfLastGridPointInDegrees

        if abs(n_lat - 90) < 0.5 and abs(s_lat - (-90)) < 0.5 and abs((e_lon - w_lon) % 360) < 0.5:
            new_name = f"ERA5_{date_str}_{hour_str}.grb"
        else:
            bbox_tag = f"{format_lat(s_lat)}_{format_lat(n_lat)}_{format_lon(w_lon)}_{format_lon(e_lon)}"
            new_name = f"ERA5_{bbox_tag}_{date_str}_{hour_str}.grb"

        grbs.close()

        print(f"Renaming: {f}  -->  {new_name}")
        os.rename(f, new_name)

    except Exception as e:
        print(f"Skipping {f} (error reading GRIB header: {e})")

