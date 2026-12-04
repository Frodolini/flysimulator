"""Lagar stord.txt: høgdedata for Stord-kartet i flysimulatoren.

Hentar terrengmodell (DTM) frå Kartverket via WCS, roterer han slik at
rullebane 33 på Sørstokken peikar langs spelet sin -Z-akse, og lagrar eit
481 x 481 rutenett (32 x 32 km) som Int16 i halvmeter, base64-koda.

Krev: pip install numpy scipy tifffile
Køyr:  python tools/lag_stord_terreng.py

Data: © Kartverket, CC BY 4.0.
"""
import base64
import subprocess

import numpy as np
import tifffile
from scipy.ndimage import gaussian_filter, map_coordinates

# Bane-tersklar på Sørstokken i EPSG:25833 (UTM 33)
THR15 = np.array([-41140.5, 6668316.9])
THR33 = np.array([-40596.8, 6667242.8])

SIZE, SEG = 32000, 480          # må stemme med MAP.size / MAP.seg i index.html
HALF_BBOX = 23000               # dekkjer det roterte kvadratet
PIX = 20                        # meter per piksel i nedlastinga


def main():
    cx, cy = (THR15 + THR33) / 2
    fwd = (THR15 - THR33) / np.linalg.norm(THR15 - THR33)   # spelet sin -Z
    right = np.array([fwd[1], -fwd[0]])                     # spelet sin +X

    n = 2 * HALF_BBOX // PIX
    bbox = f"{cx - HALF_BBOX:.0f},{cy - HALF_BBOX:.0f},{cx + HALF_BBOX:.0f},{cy + HALF_BBOX:.0f}"
    url = ("https://wcs.geonorge.no/skwms1/wcs.hoyde-dtm-nhm-25833?service=WCS&version=1.0.0"
           f"&request=GetCoverage&COVERAGE=NHM_DTM_25833&CRS=EPSG:25833&BBOX={bbox}"
           f"&WIDTH={n}&HEIGHT={n}&FORMAT=GeoTIFF")
    subprocess.run(["curl", "-s", "-o", "stord.tif", url], check=True)
    dem = tifffile.imread("stord.tif").astype(np.float64)

    minx, maxy = cx - HALF_BBOX, cy + HALF_BBOX
    cell = SIZE / SEG
    xs = -SIZE / 2 + np.arange(SEG + 1) * cell
    X, Z = np.meshgrid(xs, xs)                               # rader = z, kolonnar = x
    E = cx + (-Z) * fwd[0] + X * right[0]
    N = cy + (-Z) * fwd[1] + X * right[1]
    smooth = gaussian_filter(dem, 1.3)                       # unngå aliasing ved nedskalering
    rows = (maxy - N) / PIX - 0.5
    cols = (E - minx) / PIX - 0.5
    h = map_coordinates(smooth, [rows.ravel(), cols.ravel()], order=1, mode="nearest").reshape(X.shape)
    h[h <= 0.3] = -12                                        # sjø
    q = np.round(h * 2).astype("<i2")
    with open("stord.txt", "w") as f:
        f.write(base64.b64encode(q.tobytes()).decode())
    print(f"stord.txt: {q.shape}, {h.max():.0f} m høgaste punkt")


if __name__ == "__main__":
    main()
