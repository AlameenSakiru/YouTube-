# Video 13 style test (15 December 2026)

A 26-second test of the "weather office" look for the Carl D. Bradley film: `tools/gfx/v13_styletest.py` renders `video-13/style-test/style-test.mp4` (not in git).

## Sources used

| What | Where it came from | Licence and credit |
|---|---|---|
| The real map: U.S. Weather Bureau, Daily Weather Map, "Weather map for 1:00 A.M., E.S.T.", Tuesday 18 November 1958 | NOAA Central Library, U.S. Daily Weather Maps: `https://library.oarcloud.noaa.gov/docs.lib/htdocs/rescue/dwm/1958/19581118.pdf` (found through the library's index at library.noaa.gov). Main chart cropped from page 1 at 300 dpi: `video-13/footage/documents/daily-weather-map-1958-11-18-main.jpg` | U.S. federal work, public domain. Credit: NOAA Central Library, U.S. Daily Weather Maps (Data Imaging Project) |
| Hourly weather, 17 Nov 1958 18Z to 19 Nov 00Z: mean sea-level pressure, 10 m wind, instantaneous 10 m gust | ERA5 reanalysis, read from Google's public analysis-ready copy (ARCO-ERA5, `gcp-public-data-arco-era5`, full_37-1h-0p25deg-chunk-1.zarr-v3), cut to 32–56°N, 110–68°W: `video-13/data/era5-1958-11-17T18-19T00.npz` | CC BY 4.0. Credit: "Contains modified Copernicus Climate Change Service information 2026"; Hersbach et al. (2020), ERA5 hourly data, Copernicus Climate Change Service (C3S) / ECMWF |
| Coastlines, lakes, state and national borders | GSHHS (intermediate) shipped with basemap-data, as in earlier videos | Free (GSHHS, LGPL data) |

## What the data shows (check before using in the script)

- **The real 1958 map, 1:00 A.M. EST:** the low is centred over Minnesota at about 976 mb, with a cold front sweeping across northern Lake Michigan.
- **ERA5 at the same hour (06Z):** the low is at 973 hPa near 46.8°N 95.5°W, which agrees with the 1958 map.
- **ERA5 in the wreck area (about 45.5°N 86.1°W, an approximate area, never a pinpoint):**
  - **Wind:** rises from about 32 mph at 1 A.M. to about 40 mph by 11 A.M., and is about 42 mph sustained at 5:30 P.M. EST.
  - **Gusts:** about 45 mph at 1 A.M., about 58 mph by 11 A.M., and about 60 mph at 5:30 P.M.
  - **The low:** by then it has moved to about 53°N 89°W at 973–974 hPa.
- These are reanalysis values, a modern model anchored to the observations of the time, not measurements from the ship. The film must say "rebuilt from the weather records", never "recorded winds". ERA5 smooths peak winds, so the 1958 reports may give higher figures; show both with their sources.

## Look

- **Ground:** fog grey `#E3E7EB`.
- **Map colours:** water `#EDF0F3`, land `#D3D9DF`, graphite ink `#21262B`.
- **Wind:** one blue scale, used only for wind speed.
- **Accent:** signal red `#E03A22`, used only for the ship.
- **Type:** Inter for text, JetBrains Mono for numbers.
- **On every frame:** a source tag in the top left (DOCUMENT, DATA and so on), the channel slip in the bottom right, and light grain.
