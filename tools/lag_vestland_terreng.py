"""Lagar vestland.bin: terrenget for flysimulatoren (Bergen–Sandnes).

Hentar terrengmodell (DTM) frå Kartverket via WCS (EPSG:25832, 50 m), og
reknar han om til spelet sitt lokale rutenett:

- Lokal transversal Mercator, lat 59,59°, lon 5,42° (nord er tilnærma rett −Z)
- x = aust, z = sør, i meter. Rutenett 100 m, x frå −36 til +36 km, z frå −97 til +90 km
- 721 × 1871 punkt, Int16 i halvmeter (little-endian), rader = z, kolonnar = x
- Sjø (≤ 0,3 m) blir sett til −12 m

Krev: pip install numpy scipy tifffile pyproj
Køyr:  python tools/lag_vestland_terreng.py

Data: © Kartverket, CC BY 4.0.
"""
import subprocess

import numpy as np
import tifffile
from pyproj import CRS, Transformer
from scipy.ndimage import gaussian_filter, map_coordinates

LOC = CRS.from_proj4("+proj=tmerc +lat_0=59.59 +lon_0=5.42 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs")
X0, X1, Z0, Z1, CELL = -36000, 36000, -97000, 90000, 100   # må stemme med WORLD i index.html
BBOX = (257100, 6519300, 339200, 6710100)                   # EPSG:25832, dekkjer heile området
PIX = 50
PARTS = 4                                                   # WCS-en vil ha mindre bitar


def hent_dtm():
    minx, miny, maxx, maxy = BBOX
    w, h = (maxx - minx) // PIX, (maxy - miny) // PIX
    rows = []
    for k in range(PARTS):
        y1 = maxy - k * h // PARTS * PIX
        y0 = maxy - (k + 1) * h // PARTS * PIX
        url = ("https://wcs.geonorge.no/skwms1/wcs.hoyde-dtm-nhm-25832?service=WCS&version=1.0.0"
               f"&request=GetCoverage&COVERAGE=NHM_DTM_25832&CRS=EPSG:25832&BBOX={minx},{y0},{maxx},{y1}"
               f"&WIDTH={w}&HEIGHT={(y1 - y0) // PIX}&FORMAT=GeoTIFF")
        subprocess.run(["curl", "-s", "-o", f"del{k}.tif", url], check=True)
        rows.append(tifffile.imread(f"del{k}.tif").astype(np.float64))
    return np.vstack(rows)


def main():
    dem = hent_dtm()
    minx, maxy = BBOX[0], BBOX[3]
    to32 = Transformer.from_crs(LOC, 25832, always_xy=True)
    xs = np.arange(X0, X1 + 1, CELL)
    zs = np.arange(Z0, Z1 + 1, CELL)
    X, Z = np.meshgrid(xs, zs)
    E, N = to32.transform(X.ravel(), (-Z).ravel())
    smooth = gaussian_filter(dem, 0.9)
    h = map_coordinates(smooth, [(maxy - np.asarray(N)) / PIX - 0.5, (np.asarray(E) - minx) / PIX - 0.5],
                        order=1, mode="nearest").reshape(X.shape)
    h[h <= 0.3] = -12
    q = np.round(h * 2).astype("<i2")
    q.tofile("vestland.bin")
    print(f"vestland.bin: {q.shape}, høgaste punkt {h.max():.0f} m")


if __name__ == "__main__":
    main()
