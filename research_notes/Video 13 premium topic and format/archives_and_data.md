# Archives, documents and data sets for a premium, data-driven Great Lakes shipwreck video (video 13), and which ones the channel may use

Research date: 15 December 2026. Licence rule applied: only public domain (PD), CC0 or CC BY (with credit). CC BY-SA, NC and ND are not allowed. No TV footage or other channels' footage.

**How these notes were gathered**
- **Fetched or queried directly in this session:**
  - Internet Archive search and metadata APIs (archive.org)
  - Library of Congress picture-search JSON (www.loc.gov/pictures, which also rate-limits)
  - www.glerl.noaa.gov (ice data page, plus a 2006 paper PDF)
  - www.weather.gov (the 1913 storm retrospective PDF)
  - thunderbay.noaa.gov
  - archives.gov (National Archives at Chicago finding aid)
- **Blocked by this session's network allowlist, so known only from search-engine extracts (marked "search extract"):**
  - psl.noaa.gov, ncei.noaa.gov, library.noaa.gov, ngdc.noaa.gov, historicalcharts.noaa.gov, nauticalcharts.noaa.gov, ndbc.noaa.gov, wpc.ncep.noaa.gov, oceanexplorer.noaa.gov, photolib.noaa.gov
  - rda.ucar.edu, sketchfab.com (and its API), ntsb.gov, catalog.archives.gov, HathiTrust, Google Books, data.gov, history.uscg.mil
  - greatlakes.bgsu.edu, wisconsinshipwrecks.org, mpl.org, wisconsinhistory.org, mnhs.org, michigan.gov
  - The proxy said not to probe for other hosts, so I stopped. A person can open all of these normally.
- **Refused or broken here:**
  - greatlakeships.org (Alpena) and maritimehistoryofthegreatlakes.ca both gave HTTP 403.
  - noaa.gov/digital-library gave 403 to curl.
  - The NWS Marquette "fitz_*" pages gave 404; they appear to have moved.
  - weather.gov without "www" failed DNS.
- **Not touched, as instructed:** dvidshub.net, dco.uscg.mil, Wikipedia/Wikimedia and YouTube watch pages.
- **Earlier notes this builds on (not repeated here):**
  - `research_notes/World shipwreck channel launch plan/archives_and_licences.md`: NARA, LOC, NOAA, Prelinger and newsreel rules.
  - `video-12/research/photos.md`: rights for Milwaukee Public Library, Wisconsin Historical Society, Alpena, Detroit Public Library and Michigan Tech.

**Verdict key**
- **ALLOWED:** PD, CC0 or CC BY, with credit.
- **CHECK ITEM:** the licence varies by item, or I could not see it. Allowed only after someone reads the item page.
- **ASK PERMISSION:** the holder requires written permission. Not allowed until it is granted.
- **NOT ALLOWED:** NC, ND or BY-SA material, paid newsreels, or TV footage.

---

## Key Question 1: Historical weather. Can we get the real pressure and wind field for the nights of 27–28 Nov 1905, 9–11 Nov 1913, 11 Nov 1940, 18 Nov 1958, 29 Nov 1966 and 10 Nov 1975? Which sources, formats and licences?

### Takeaway
Yes, for every one of the six storms. The NOAA-CIRES-DOE 20th Century Reanalysis v3 (20CRv3) covers 1836–2015 and gives a gridded pressure and wind field for all six nights. The NCAR copy is licensed CC BY 4.0, and the NOAA PSL copy is federal data that asks only for an acknowledgment. ERA5 adds a sharper hourly field for 1940, 1958, 1966 and 1975 under CC BY 4.0.

The real, hand-drawn US Weather Bureau "Daily Weather Map" for each date is scanned by the NOAA Central Library and is a federal work. That gives a premium "real map of that night, then the rebuilt storm" treatment, using only allowed material.

NWS has already published model reconstructions of the 1913 and 1940 storms, built from 20CR. The NWS slides are federal works. The 1975 study is a NOAA staff paper, but the journal (AMS) holds copyright on its printed figures, so use it for facts, not for its images.

### Cited Findings

**A. 20th Century Reanalysis version 3 (20CRv3): the rebuilt pressure and wind field for any night since 1836**
- **What it is.** NOAA-CIRES-DOE Twentieth Century Reanalysis Version 3, DOI 10.5065/H93G-WS83, on the NCAR Research Data Archive (dataset d131003). — [NCAR RDA data access](https://rda.ucar.edu/datasets/d131003/dataaccess) (search extract); [GDEX](https://gdex.ucar.edu/datasets/d131003/dataaccess/) (search extract)
- **Years.**
  - 20CRv3.SI covers 1836–1980 and 20CRv3.MO covers 1981–2015, so all six storm dates are inside the data. — [Nordata 20CRv3 annex](https://nordata.physics.utoronto.ca/en/inventory/datasets/1349) (search extract)
  - One UCAR metadata record gives an earlier begin date (1805-12-31), so check the README. — [data.ucar.edu record](https://data.ucar.edu/dataset/noaa-cires-doe-twentieth-century-reanalysis-version-3) (search extract)
- **Grid.** A NOAA ERDDAP listing names the product "8x Daily NOAA/CIRES/DOE 20th Century Reanalysis V3 … 1.0°". That is 3-hourly data on a 1-degree grid. — [NOAA GEO-IDE UAF ERDDAP](https://upwell.pfeg.noaa.gov/erddap/griddap/noaa_psl_77cd_9edf_ff33.html) (search extract)
- **Formats and download:**
  - NCAR RDA: HTTPS or Globus download, GRIB-to-netCDF conversion on request, and OPeNDAP access. — [NCAR RDA](https://rda.ucar.edu/datasets/d131003/dataaccess) (search extract)
  - ERDDAP griddap: subset by time and area, so one night over the Great Lakes is a small request. — [ERDDAP](https://upwell.pfeg.noaa.gov/erddap/griddap/noaa_psl_77cd_9edf_ff33.html) (search extract)
  - NERSC portal: NetCDF-4 "everymember_anal_netcdf" (less convenient). — [NERSC 20CR portal](https://portal.nersc.gov/project/20C_Reanalysis/) (search extract)
  - No dedicated AWS bucket for 20CRv3 was found. The NOAA bucket noaa-reanalyses-pds holds observations, not 20CR output. — [AWS registry NNJA](https://registry.opendata.aws/noaa-reanalyses-pds/) (search extract)
- **Licence and credit:**
  - NCAR RDA lists the legal constraint as **Creative Commons Attribution 4.0 International**. — [NCAR RDA](https://rda.ucar.edu/datasets/d131003/dataaccess) (search extract)
  - The NCAR citation is Slivinski et al. (2019), DOI 10.5065/H93G-WS83.
  - PSL asks that V3 products include an acknowledgment of the funders: US DOE Office of Science (BER), NOAA Climate Program Office and the NOAA Physical Sciences Laboratory. — [PSL 20CR citation page](https://psl.noaa.gov/data/20thC_Rean/reference/) (search extract)
  - For plots made on the PSL site, PSL's example credit is "Image provided by the NOAA Physical Sciences Laboratory, Boulder Colorado from their Web site at https://psl.noaa.gov/". — [PSL reanalysis page](https://psl.noaa.gov/data/reanalysis.html) (search extract)
- **Already used for Great Lakes storms:**
  - NWS Detroit's 1913 retrospective cites Compo et al. 2011 (20CR). — [NWS 1913 retrospective PDF](https://www.weather.gov/media/greatlakes/1913Retrospective.pdf) (fetched)
  - NWS's Michael Dutter used 20CR for the 1940 Armistice Day storm. — [Dutter 2015 presentation](https://www.weather.gov/media/grr/GLOM2015/Presentations/Dutter_ArmisticeDayStorm.pdf) (search extract)

**B. ERA5 (ECMWF / Copernicus): sharper reanalysis from 1940 onward**
- **Years.** ERA5 hourly data on single levels runs from 1940 to the present. — [Copernicus CDS: ERA5 complete](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-complete) (search extract)
- **Licence.**
  - ECMWF says it "is committed to providing open data under the Creative Commons Attribution (CC-BY-4.0) licence", which allows commercial use with credit. — [ECMWF](https://www.ecmwf.int/node/37372) (search extract)
  - The suggested credit is "Generated using Copernicus Climate Change Service data [Year]" under CC BY 4.0. — [Purdue RCAC ERA5 page](https://docs.rcac.purdue.edu/datasets/meteorological/ERA5) (search extract)
  - The CC-BY licence page on Copernicus: [CC-BY licence (rev. 1)](https://ewds.climate.copernicus.eu/licences/cc-by) (search extract)
- **Access.** There is an AWS Open Data registry entry for ERA5. — [registry.opendata.aws/ecmwf-era5](https://registry.opendata.aws/ecmwf-era5) (search extract)

**C. The real weather maps of each night: NOAA Central Library "U.S. Daily Weather Maps"**
- **What it is.** The Signal Office began publishing these maps (as the War Department Maps) on 1 January 1871. — [NOAA Central Library: Daily Weather Maps](https://library.noaa.gov/weather-climate/daily-weather-maps) (search extract)
- **Coverage:**
  - Daily maps from April 1871 to April 1968.
  - Weekly compilations from May 1968 to December 2002.
  - Recent maps from January 2003 to the present.
  - So 1905, 1913, 1940, 1958 and 1966 are in the daily series, and 10 Nov 1975 is in the weekly series.
  - Source: [NOAA Central Library](https://library.noaa.gov/weather-climate/daily-weather-maps) (search extract)
  - Older library pages gave "1871–2002" instead, so check the live page.
- **Formats.** DjVu and PDF. Some dates do not have both. PDFs can be much larger than the DjVu files. — [NOAA Central Library](https://library.noaa.gov/weather-climate/daily-weather-maps) (search extract)
- **Credit requested.** "Please credit the NOAA Central Library Data Imaging Project when using these weather maps." — [NOAA Central Library](https://library.noaa.gov/weather-climate/daily-weather-maps) (search extract); [archived project page](https://webarchive.library.unt.edu/web/20201218035539/http://docs.lib.noaa.gov/rescue/dwm/data_rescue_daily_weather_maps.html)
- **Weekly series for recent years.** WPC keeps weekly PDFs, also on FTP at ftp.wpc.ncep.noaa.gov/dwm/. Older WPC pages say only about six months are kept there. — [WPC Daily Weather Map PDFs](https://www.wpc.ncep.noaa.gov/dailywxmap/pdffiles.html) (search extract)
- **Example of one of these maps in use.** A news story reproduced NOAA's daily weather map for 7 a.m. EST, 10 Nov 1975. — [MPR News, 2026](https://www.mprnews.org/story/2026/11/10/more-than-half-a-century-later-edmund-fitzgeralds-final-moments-remain-a-mystery) (search extract)
- **A Canadian alternative for 1929–1940.** Internet Archive holds "Daily Weather Map", Canada, Dept. of Transport, Meteorological Division, published daily 1929–1940. It is in the noaa-central collection. — [archive.org metadata: pub_daily-weather-map](https://archive.org/metadata/pub_daily-weather-map) (fetched)
  - The API did not return individual issues, so I could not confirm a copy for 11 Nov 1940.

**D. Monthly Weather Review issues for the storm months (US Weather Bureau publications)**
- **November 1913.** Monthly Weather Review vol. 41, no. 11, is on Internet Archive.
  - Identifier: sim_monthly-weather-review_1913-11_41_11.
  - 171 page images, 81 MB PDF, not access-restricted.
  - Source: [archive.org item](https://archive.org/details/sim_monthly-weather-review_1913-11_41_11); [metadata API](https://archive.org/metadata/sim_monthly-weather-review_1913-11_41_11) (fetched)
- **November 1905.** Vol. 33, no. 11 (sim_monthly-weather-review_1905-11_33_11), PDF available. This is the Mataafa storm month. — [archive.org item](https://archive.org/details/sim_monthly-weather-review_1905-11_33_11) (fetched metadata)

**E. Published reconstructions of specific storms (use them for facts and as checks; rebuild the graphics ourselves)**
- **1913 storm: NWS Detroit, "The 'White Hurricane' Storm of November 1913 – A Numerical Model Retrospective"** (Wagenmaker and Mann). — [PDF](https://www.weather.gov/media/greatlakes/1913Retrospective.pdf) (fetched)
  - **Models used:** WRF for the atmosphere and the NOAA GLERL Donelan Wave Model (GDM) for the waves.
  - **The low:** the actual low passed directly over Erie, PA at about 969 mb at 8 pm Sunday 9 Nov, "deepening 31 millibars in 24 hrs". The simulation had 974 mb.
  - **Next morning:** by 8 am Monday 10 Nov the centre was north of Toronto at 975 mb.
  - **Third-party content:** the original hand-drawn 1913 maps shown are "courtesy of Environment Canada - Toronto". That is not a US federal work, so check before reusing them.
- **1940 Armistice Day storm: NWS presentation by Michael Dutter.** — [Dutter presentation](https://www.weather.gov/media/grr/GLOM2015/Presentations/Dutter_ArmisticeDayStorm.pdf); [Dutter 1940 PDF](https://www.weather.gov/media/arx/nov111940/Dutter_1940_ArmisticeDayStorm.pdf) (search extracts)
  - It uses 20CR and compares the result with 1941 "Knarr report" surface analyses.
  - It notes "nearly 12 mb of deepening in 6 hours" between 06 and 12 UTC.
  - It includes wave-height maps for 12 and 21 UTC.
- **1975 Fitzgerald storm: Hultquist, Dutter and Schwab, BAMS 87(5), 2006.** — [GLERL copy](https://www.glerl.noaa.gov/pubs/fulltext/2006/20060016.pdf) (fetched)
  - **Authors:** NOAA NWS and GLERL staff.
  - **Models:** RAMS at 5 km grid spacing, started from the NCEP–NCAR Global Reanalysis, plus a GLERL wave model.
  - **The low:** 1000 hPa at 1200 UTC on 9 Nov, then 993 hPa at 0000 UTC on 10 Nov (over Iowa), then 982 hPa near Marquette by 1200 UTC on 10 Nov, later 978 hPa.
  - **The loss:** "approximately 0015 UTC (7:15 p.m. EST) 11 November 1975".
  - **The route:** Fig. 2 plots "the most probable tracks and positions" of the Fitzgerald and the Arthur M. Anderson, from position reports and the NTSB report. The final position is given as 46.99°N, 85.11°W.
  - **Rights:** the PDF is marked "©2006 American Meteorological Society". It also says AMS gave permission to post the copy on glerl.noaa.gov.

**F. Lake ice charts (NOAA GLERL)**
- **Great Lakes Ice Cover Database, 1973–2025.** — [GLERL ice data page](https://www.glerl.noaa.gov/data/ice/) (fetched)
  - Formats: ASCII grids, ArcGIS shapefiles and JPEG chart images, as zip files by decade (for example glicd/grids/grid1973_1979.zip).
  - Also: daily average ice cover per lake (.txt) and annual maximum ice cover (1973 to present).
  - Direct file URLs, so a script can download them.
- **Data sources:** the Canadian Ice Service for 1973–1988 and the US National Ice Center from 1989. The page shows no licence statement. — [GLERL ice data page](https://www.glerl.noaa.gov/data/ice/) (fetched)
- **Older ice data is held at NSIDC:**
  - G00494: 1963–1973 aerial photos
  - G00486: 1973–2002 NWS/NIC weekly charts
  - G00805: 1961–2004 Coast Guard reports
  - Source: [GLERL ice data page](https://www.glerl.noaa.gov/data/ice/) (fetched)
- GLERL also has a 1975 season page (shapefiles, ASCII, JPG). — [GLERL 1975 ice season](https://www.glerl.noaa.gov/data/ice/glicd.php?year=1975) (search extract)

**G. Buoys and observations**
- Only "a few surface observations" were available at the height of the 1975 storm. That is why the 2006 study used a model hindcast. — [GLERL copy of Hultquist et al. 2006](https://www.glerl.noaa.gov/pubs/fulltext/2006/20060016.pdf) (fetched)
- In 1913 there were "virtually no observations over water like the buoy observations of today". Wind and wave figures come from survivors' estimates. — [NWS 1913 retrospective](https://www.weather.gov/media/greatlakes/1913Retrospective.pdf) (fetched)
- NDBC lake buoys 45001 (Mid Superior) and 45004 (East Superior) exist today and are seasonal. One climatology page lists their data from 1995. — [NDBC Great Lakes](https://www.ndbc.noaa.gov/mobile/region.php?reg=great_lakes); [GLOS ERDDAP](https://seagull-erddap.glos.org/erddap/info/obs_177/index.html); [Lake Erie WX climatology](https://www.lakeeriewx.com/CaseStudies/GreatLakesClimatology/LakeSuperiorClimatology.html) (search extracts)

### Inferences

**Night-by-night coverage**

| Storm night | 20CRv3 (1°, 3-hourly) | ERA5 (hourly) | Real Weather Bureau map | Existing published reconstruction |
|---|---|---|---|---|
| 27–28 Nov 1905 (Mataafa storm) | Yes | No (starts 1940) | Yes, daily series | MWR Nov 1905 issue; no model study found |
| 9–11 Nov 1913 | Yes | No | Yes, daily series | NWS WRF + GLERL wave retrospective |
| 11 Nov 1940 | Yes | Yes | Yes, daily series; Canadian daily map series 1929–40 may also hold it | NWS Dutter, using 20CR |
| 18 Nov 1958 (Bradley) | Yes | Yes | Yes, daily series | None found |
| 29 Nov 1966 (Morrell) | Yes | Yes | Yes, daily series (ends April 1968) | None found |
| 10 Nov 1975 (Fitzgerald) | Yes | Yes | Yes, weekly compilation | Hultquist et al. 2006 (©AMS) |

**Never-done angles**
- **No reconstruction published for 1958 and 1966.** No study rebuilding the Bradley (1958) or Morrell (1966) storms was found. Animating the 20CRv3 or ERA5 pressure and wind field for those nights would likely be a first.
- **Matching our data against the hand-drawn map.** Show the real hand-drawn Weather Bureau map, then dissolve it into our own animated isobars from 20CRv3. This matches what NWS did for 1913, but on our own graphics.

**Licence verdicts**

| Source | Verdict |
|---|---|
| 20CRv3 from NCAR RDA (CC BY 4.0) or NOAA PSL (federal) | ALLOWED with credit: "20th Century Reanalysis V3, NOAA PSL / CIRES / DOE (Slivinski et al. 2019)", plus the funding acknowledgment PSL asks for. |
| ERA5 | ALLOWED (CC BY 4.0) with the Copernicus credit. Confirm the licence shown on the CDS dataset page before publishing. |
| NOAA Central Library Daily Weather Maps | ALLOWED (US Weather Bureau federal work). Credit "NOAA Central Library Data Imaging Project". |
| MWR 1905 and 1913 issues | ALLOWED (Weather Bureau publication, and published before 1931 in any case). |
| NWS 1913 and 1940 slide decks | ALLOWED for NWS-made graphics (federal works). The Environment Canada maps inside the 1913 deck are CHECK ITEM. A 1913 Canadian government map is very likely out of copyright, but the channel's own reconstruction is cleaner. |
| Hultquist 2006 BAMS paper | CHECK ITEM. The authors are federal staff, which points to public domain, but the printed paper carries an AMS copyright notice. Use it as a cited fact source and redraw everything from raw data. Do not lift its figures. |
| GLERL ice grids from 1989 on (US National Ice Center) | ALLOWED. |
| GLERL ice grids 1973–1988 (Canadian Ice Service) | CHECK ITEM. |

**Other notes**
- **Ice is not relevant here.** None of the six storms were in ice season, so ice data only matters if video 13 is a winter wreck.
- **Practical pipeline, using the channel's own Python tools:**
  1. Pull 20CRv3 or ERA5 for one night and the Great Lakes box (about 41–50°N, 75–93°W) as netCDF.
  2. Read it with xarray.
  3. Draw isobars and wind streaks with cairo.
  4. Lay the NCEI bathymetry from Key Question 2 underneath.
  5. Keep the file sizes small by subsetting through ERDDAP or OPeNDAP rather than downloading whole years.

### Gaps
- No live page of library.noaa.gov, psl.noaa.gov, rda.ucar.edu or the Copernicus CDS could be opened (host blocked). Licence wording, file links and the exact 20CRv3 start date come from search extracts.
- No test download of a 20CRv3 subset or a Daily Weather Map PDF was possible. Confirm that the 10 Nov 1913 and 18 Nov 1958 map files actually exist before planning shots.
- I did not verify ERA5's grid spacing this session. It is widely cited as 0.25°.
- NCEP–NCAR Reanalysis 1 (used by the 1975 study) was not checked for start year or terms. It is NOAA data, so probably PD.
- NCEI hourly station data (for example Sault Ste. Marie, Marquette, Duluth in 1958–1975) could add real station readings to the graphics. It was not checked because ncei.noaa.gov was blocked.
- No buoy record exists for any of these storms (inference). NDBC first-deployment dates for 45001 and 45004 were not confirmed.
- The NWS Marquette Fitzgerald pages ("fitz_research", "fitz_obs") returned 404 and may have moved during the weather.gov redesign.
- No wave hindcast data set (as files) was found for 1905, 1958 or 1966. Only the 1913 and 1975 studies publish wave results, as figures.

---

## Key Question 2: Bathymetry, sonar and wreck data. What real lake-bed, sonar and 3D-scan data exist, and which carry CC BY or CC0 licences?

### Takeaway
- **Lake-bed and wreck-position data are clean.** NOAA's Great Lakes bathymetry grids, NOS hydrographic surveys (multibeam, backscatter and side-scan mosaics), the Office of Coast Survey Wrecks and Obstructions database and historical charts are all NOAA federal products. They are free to use with credit.
- **The best new find is HAER's measured drawings of Isle Royale shipwrecks.** The Glenlyon and the Chisholm–Cumberland site plans were made by the federal government and are public domain.
- **3D wreck models on Sketchfab must be checked one by one.** The 3DShipwrecks team mostly uses CC BY-ND (not allowed). Wisconsin-linked models include BY-NC-ND and "NoAI" notices. Thunder Bay sanctuary models (33, including the 1913 storm wreck Isaac M. Scott) have licences I could not read, because Sketchfab is blocked here.
- **No 3D model or public sonar data set was found for the Fitzgerald, Bradley, Morrell or Cedarville.**

### Cited Findings

**A. NOAA NCEI Great Lakes Bathymetry (the lake bed itself)**
- **Formats.** ARC ASCII, Binary Float, GeoTIFF, NetCDF, GRD98 and XYZ, plus a contours shapefile. — [NCEI Great Lakes Bathymetry](https://www.ncei.noaa.gov/products/great-lakes-bathymetry) (search extract)
- **Lake Superior.** The grid is 3 arc-second (about 90 m). The Superior compilation is listed as "partially completed". — [NCEI](https://www.ncei.noaa.gov/products/great-lakes-bathymetry); [data.gov: Bathymetry of Lake Superior](https://catalog.data.gov/dataset/bathymetry-of-lake-superior) (search extracts)
- **Datum.** NAD 83 horizontal; IGLD85 (lake level) vertical. — [NCEI](https://www.ncei.noaa.gov/products/great-lakes-bathymetry) (search extract)
- **Download.** The "Grid Extract" interactive map makes and downloads subsets for each lake. — [NCEI](https://www.ncei.noaa.gov/products/great-lakes-bathymetry) (search extract)
- **Other lakes.** Lake Huron has its own record. — [NCEI metadata: Bathymetry of Lake Huron](https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ngdc.mgg.dem:284/html) (search extract)
- **Other lake-bed models.** A USGS Lake Superior seamless topobathymetric DEM is listed on data.gov. — [data.gov](https://catalog.data.gov/dataset/lake-superior-seamless-topobathymetric-digital-elevation-model-shaded-relief-map) (search extract)

**B. NOS hydrographic and sanctuary sonar surveys (multibeam, backscatter, side-scan)**
- **Survey W00555 (Thunder Bay NMS multibeam, 2022 descriptive report).** — [W00555 DR PDF](https://data.ngdc.noaa.gov/platforms/ocean/nos/coast/W00001-W02000/W00555/DR/W00555_DR.pdf) (search extract)
  - Records are archived at NCEI.
  - It produced backscatter grids and processed GSF files.
- **Survey W00470 (2019).** It lists a multibeam backscatter mosaic in TIFF format. — [NCEI report W00470](https://www.ngdc.noaa.gov/nos/W00001-W02000/W00470.html) (search extract)
- **Side-scan mosaics.** NOS side-scan mosaics are distributed as TIFF; example survey H12133. — [NCEI report H12133](https://www.ngdc.noaa.gov/nos/H12001-H14000/H12133.html) (search extract)
- **NCCOS lake-bed mapping in Thunder Bay NMS:** multibeam and side-scan. — [NCCOS project page](https://coastalscience.noaa.gov/project/lakebed-mapping-in-thunder-bay-national-marine-sanctuary-lake-huron/) (search extract)
- **Wisconsin Shipwreck Coast NMS field report (2022).** — [WSCNMS field report PDF](https://sanctuaries.noaa.gov/media/docs/20221201-wscnms-field-report-final.pdf) (search extract)
- **Credits on the Thunder Bay sanctuary's own wreck pages vary** (Ironton page, fetched): [thunderbay.noaa.gov/shipwrecks/ironton.html](https://thunderbay.noaa.gov/shipwrecks/ironton.html)
  - The Ironton multibeam image is credited "Photo: Ocean Exploration Trust/NOAA".
  - Other images are credited "Photo: NOAA/Undersea Vehicles Program at University of North Carolina Wilmington".

**C. Real wreck positions: Office of Coast Survey Wrecks and Obstructions database**
- **Contents.** About 13,000 wreck features and 6,000 obstructions, combining AWOIS and Electronic Navigational Chart (ENC) data. — [InPort record](https://fisheries.noaa.gov/inport/item/39988); [nauticalcharts.noaa.gov](https://nauticalcharts.noaa.gov/data/wrecks-and-obstructions.html) (search extracts)
- **Formats.** KML, Excel and a map service.
- **Older data.** The legacy AWOIS Access database stopped being updated in 2016. It "is not a comprehensive record of wrecks and obstructions".
- Sources for both points: [InPort AWOIS](https://www.fisheries.noaa.gov/inport/item/39961) (search extracts)

**D. Historical nautical charts (for a period-correct base map)**
- **Contents.** The Office of Coast Survey Historical Map & Chart Collection holds over 35,000 maps and charts, mid-1700s to the 2020s. — [historicalcharts.noaa.gov via search](https://webarchive.library.unt.edu/eot2008/20090505232353/http://historicalcharts.noaa.gov/historicals/historical_zoom.asp) (search extract)
- **Rights.** NOAA says historical maps and charts on the site "are considered to be in the public domain" (search extract).
- **Not checked:** whether a 1958 Lake Michigan chart or a 1975 Lake Superior chart (US Lake Survey / NOS) is in that collection. Library catalogues list Lake Superior charts dated through 1973 and from 1976. — [TAMU catalog](https://libcat.library.tamu.edu/Record/in00002690961/Description) (search extract)

**E. HAER measured drawings of real Lake Superior wrecks (Library of Congress, fetched via LOC JSON)**
- **The records:** the "Shipwrecks of Isle Royale National Park" series.
  - HAER MI-51, the overview: [loc.gov/pictures/item/mi0295](https://www.loc.gov/pictures/collection/hh/item/mi0295/)
  - Glenlyon wreck site (MI-51-A), 3 sheets including site plans: [mi0296](https://www.loc.gov/pictures/collection/hh/item/mi0296/)
  - Chisholm–Cumberland wreck site (MI-51-B), 4 sheets including site plans: [mi0297](https://www.loc.gov/pictures/collection/hh/item/mi0297/)
- **Rights statement on the record (verbatim):** "No known restrictions on images made by the U.S. Government; images copied from other sources may be restricted." — [LOC JSON for mi0297](https://www.loc.gov/pictures/item/mi0297/?fo=json) (fetched)
- **Other matching records.** A search of LOC HABS/HAER for "shipwreck" returned 38 records, including USS Arizona (HAER HI) and Sub Marine Explorer (HAER CZ-5). — [LOC HABS/HAER search](https://www.loc.gov/pictures/search/?q=shipwreck&co=hh) (fetched)
- **The source study for these drawings.** The NPS Submerged Cultural Resources Study of Isle Royale (Lenihan, ed., 1987). — [webharvest.gov archived PDF](https://webharvest.gov/peth04/20041027165145/http://www.cr.nps.gov/history/online_books/isro/isro.pdf); [NPS SRC reports list](https://home.nps.gov/orgs/1635/srcreports.htm); [NPS Isle Royale shipwreck sources](https://www.nps.gov/isro/learn/historyculture/shipwrecks-sources.htm) (search extracts)
  - 570 pages, with Jerry Livingston as illustrator.
  - Its figure list includes "Isle Royale shipwrecks" and "Generation of line drawings".

**F. 3D photogrammetry models**
- **Thunder Bay NMS on Sketchfab (account "thunderbaynms", Alpena, premium account).** — [sketchfab.com/thunderbaynms/models](https://sketchfab.com/thunderbaynms/models); [ClickOnDetroit, 15 Apr 2025](https://www.clickondetroit.com/news/local/2025/04/15/explore-great-lakes-shipwrecks-virtually-with-new-3d-models) (search extracts)
  - The 2025 news report says "all 33 models" are on the sanctuary's Sketchfab page.
  - Examples: Albany (built from 1,403 images, 2024 season), the Joseph S. Fay port side, Duncan City, Defiance and Pewabic.
- **Isaac M. Scott (lost in Lake Huron in the 9 Nov 1913 storm, all 28 crew, 175 ft).** The model is credited "NOAA Thunder Bay NMS via Sketchfab". — [Terrain360 page](https://www.terrain360.com/thunder-bay/wrecks/isaac-m-scott/) (search extract)
- **Licences seen on nearby models:**
  - Joseph S. Fay: CC Attribution-NonCommercial. — [Sketchfab](https://sketchfab.com/3d-models/ss-joseph-s-fay-port-side-0e1a983112734b03a73d8366a9b8e1e4) (search extract)
  - A Florida Keys sanctuary model: CC Attribution-NonCommercial (search extract).
  - The licence on the Isaac M. Scott model and other thunderbaynms models was not visible in any extract.
- **3DShipwrecks.org.** "Most of the models created by the 3Dshipwrecks team are licensed under … CC-By-ND". The licence is listed per model. — [3dshipwrecks.org: using our models](https://3dshipwrecks.org/using-our-models/) (search extract)
- **Regina (lost in Lake Huron in the 1913 storm, 80 ft, about 8M-triangle model from 2,831 images).** The extracts disagree:
  - One extract listed it as "CC Attribution".
  - A second extract showed no licence and noted 3DShipwrecks' usual BY-ND.
  - Sources: [Sketchfab: Regina](https://sketchfab.com/3d-models/regina-c549e0047cf3413e9e66064f80baa52f); [3dshipwrecks.org Regina](https://3dshipwrecks.org/shipwreck-regina/) (search extracts)
- **Wisconsin Historical Society / Wisconsin Shipwreck Coast NMS models.** — [sketchfab.com/wishipwreckcoast](https://sketchfab.com/wishipwreckcoast); [Satisfaction tug](https://sketchfab.com/3d-models/satisfaction-tug-cbc0461a7ff340889b67af8cd85dfb4c) (search extracts)
  - Licences vary.
  - One WHS-related model is CC BY-NC-ND.
  - Several pages carry a "NoAI" notice saying the model may not be used "as inputs to generative AI programs".
- **Other Great Lakes models (licence not confirmed in extracts):**
  - Henry Chisholm (Lake Superior, 2,280 images): [Sketchfab](https://sketchfab.com/3d-models/ss-henry-chisholm-lake-superior-cee7477ebc424dc2ba182d53dca6e606)
  - City of Sheboygan (listed CC Attribution, lake not stated): [Sketchfab](https://www.sketchfab.com/3d-models/city-of-sheboygan-d8eb4bc9d97d4e8fb6bd731e5ef45950)
  - Lake Ontario models: Galloo Island wreck and Nellie P. Downey, both listed CC Attribution (search extracts).
- **How Sketchfab licensing works.** Each downloadable model is under either the Standard licence or a Creative Commons licence, and "the license you received the model under will always prevail". Whether a model can be downloaded at all depends on the uploader. — [Sketchfab licenses](https://sketchfab.com/licenses); [Sketchfab help](https://help.sketchfab.com/en/articles/16152217) (search extracts)
- **NOAA Ocean Exploration Photogrammetry Collection.** NOAA OE shares seafloor site models (hosted on Construkted Reality). No Great Lakes model was confirmed there. — [NOAA OE Photogrammetry Collection](https://oceanexplorer.noaa.gov/?p=17003) (search extract)
- **Raw 2017 Thunder Bay "Pushing the Boundaries" imagery.** The survey's oceanographic images and video are catalogued at NCEI and data.gov. The 2017 dives were planned "to create 3D photogrammetric models of wreck sites". — [NCEI accession 277795](https://ncei.noaa.gov/archive/archive-management-system/OAS/bin/prd/jquery/accession/details/277795); [data.gov](https://catalog.data.gov/dataset/oceanographic-images-and-videos-collected-during-the-pushing-the-boundaries-using-advance-08-30); [NOAA OE 2017 Phase IV](https://oceanexplorer.noaa.gov/explorations/17thunderbay/summaries/phase_4/phase_4.html) (search extracts)
- **NOAA 360° virtual dives of Thunder Bay ("Shipwreck Alley").** Linked from the sanctuary homepage. — [sanctuaries.noaa.gov/vr/thunder-bay/shipwreck-alley/](https://sanctuaries.noaa.gov/vr/thunder-bay/shipwreck-alley/) (fetched link from [thunderbay.noaa.gov](https://thunderbay.noaa.gov/))

**G. Fitzgerald wreck imagery from the official investigation**
- **The 1976 CURV III survey.** Between 20 and 28 May 1976 the vehicle made 12 dives, with 56 h 5 min of bottom time. It recorded 43,255 ft of videotape and 895 colour photographs. — [USCG MBI report text, page 48 (third-party transcription)](https://us-data.org/mi/glm/report/uscg/edmund-fitzgerald-1977/uscg-report-pp48.txt) (search extract)
  - The images appear in the MBI report (see Key Question 3, item A).

### Inferences

| Source | Verdict |
|---|---|
| NCEI Great Lakes bathymetry, NOS survey grids and mosaics (W00555, W00470 etc.), OCS Wrecks and Obstructions, NOAA historical charts | ALLOWED (NOAA federal data). Credit "NOAA NCEI" or "NOAA Office of Coast Survey". |
| HAER Isle Royale shipwreck drawings (Glenlyon, Chisholm–Cumberland) and the 1987 NPS Isle Royale study drawings | ALLOWED (federal; LOC "no known restrictions on images made by the U.S. Government"). Credit "Historic American Engineering Record, Library of Congress" and "National Park Service". |
| Thunder Bay NMS Sketchfab models (Isaac M. Scott etc.) | CHECK ITEM. Read the licence box on each model page. If it says CC BY or CC0, it is allowed. If it shows NC or the Standard licence, email the sanctuary. NOAA staff-made models should be PD, so a request may well succeed. |
| 3DShipwrecks.org models | NOT ALLOWED by default (mostly BY-ND). Regina is CHECK ITEM: the extracts conflict, so open the page. |
| Wisconsin Historical Society / WSC Sketchfab models | CHECK ITEM, leaning NOT ALLOWED (BY-NC-ND seen, and NoAI notices). Never feed them to Flow or any AI tool. |
| NOAA OE photogrammetry models and NCEI raw imagery | ALLOWED (NOAA). |
| Images credited "Ocean Exploration Trust/NOAA" | CHECK ITEM. OET terms may apply; prefer images credited to NOAA alone (see the earlier notes on OET). |
| Images credited to UNCW's Undersea Vehicles Program | CHECK ITEM. UNCW is a university partner, so these are not automatically federal works. |
| 1976 CURV III Fitzgerald stills inside the USCG MBI report | ALLOWED as part of a federal report. Mind the families' sensitivities: no human remains are shown in the official stills. |

**Never-done angles**
- **Our own 3D model from public-domain photos.** Build our own 3D model of a 1913 storm wreck from the public-domain NOAA raw photo sets (NCEI accession 277795), using free photogrammetry software. That gives a fully owned, public-domain-sourced scan with no licence doubt. It is labour-heavy, and it is only possible if the raw set includes the right wreck: Isaac M. Scott is in Thunder Bay, but I did not confirm which wrecks the 2017 set covers.
- **Real lake bed with real wreck positions.** Lay the NCEI 90 m grid as a dark 3D relief under the storm graphics, and drop real wreck positions from the OCS database onto it. This is a "map of the dead fleet" that no channel appears to have built from raw data (inference: no similar video was checked here).
- **HAER site plans with a narrated diver's path.** Animate the HAER Isle Royale site plans in cairo as engineering-drawing reveals.

### Gaps
- **Sketchfab could not be reached.** The licence of each thunderbaynms model, the Regina model and the WSC models is unconfirmed. A person needs to open each page, or the Sketchfab host must be allowed. Sketchfab's API (`/v3/models?user=thunderbaynms`) returns licence fields and would settle it in one request.
- **No public sonar or 3D data found for the big post-war wrecks** (Fitzgerald, Bradley, Morrell, Cedarville). The Fitzgerald site is protected by Ontario and its families. Recent imagery from private expeditions is copyrighted (inference; not checked).
- **Canadian bathymetry not checked.** NCEI's Lake Superior grid may include Canadian Hydrographic Service data, and its terms were not checked.
- **Raw imagery contents not opened.** NCEI accession 277795 was not opened (ncei.noaa.gov blocked), so the wrecks covered and the image counts are unknown.
- **1958 and 1975 charts unchecked.** Whether historicalcharts.noaa.gov holds a 1958 Lake Michigan or 1975 Lake Superior chart was not checked (host blocked).

---

## Key Question 3: Documents. Where can we get the official inquiry reports, testimony, registers and service reports, and are they public domain?

### Takeaway
- **Inquiry reports.** The US Coast Guard Marine Board report on the Edmund Fitzgerald (1977) is a free 123-page PDF on the Internet Archive (DTIC mirror). The NTSB report (MAR-78-3) is in the UNT web archive. The Morrell Marine Board report (1968) is a PDF at University of Wisconsin Digital Collections. All are US government works and public domain.
- **Fitzgerald testimony.** The full testimony (seven volumes) exists on microfilm at BGSU. It needs a visit or an order, and BGSU's reproduction terms apply.
- **Older records.** Life-Saving Service annual reports, Merchant Vessels of the United States registers, Monthly Weather Review and the Steamboat-Inspection Service history are on Internet Archive.
- **Station wreck reports and customs wreck reports.** NARA Chicago holds Life-Saving Service station wreck reports (1882–1920) and customs wreck reports, on paper and microfilm only.
- **No full online copy of the 1959 Bradley Marine Board report was found.**

### Cited Findings

**A. USCG Marine Board of Investigation (MBI) reports and NTSB reports**
- **Edmund Fitzgerald, USCG MBI report** ("SS EDMUND FITZGERALD Sinking in Lake Superior on 10 November 1975 with Loss of Life", dated 26 July 1977).
  - Internet Archive identifier DTIC_ADA049806.
  - 123 page images, 39 MB PDF, open access.
  - Collections: dticarchive / usgovernmentmirrors.
  - Source: [archive.org/details/DTIC_ADA049806](https://archive.org/details/DTIC_ADA049806); [metadata](https://archive.org/metadata/DTIC_ADA049806) (fetched)
- **Edmund Fitzgerald, NTSB Marine Accident Report NTSB-MAR-78-3** (adopted 4 May 1978).
  - Copy in the UNT web archive of the USCG-hosted PDF: [UNT archive PDF](https://webarchive.library.unt.edu/eot2008/20080917153707/http:/uscg.mil/history/WEBSHIPWRECKS/EdmundFitzgeraldNTSBReport.pdf) (search extract)
  - NTSB case page DCA76AM001: [ntsb.gov](https://www.ntsb.gov/investigations/pages/dca76am001.aspx) (blocked here)
  - NTSB recommendation letters M78-10 to M78-34: [UNT archive](https://webarchive.library.unt.edu/web/20090830201031/http:/ntsb.gov/Recs/letters/1978/M78_33_34.pdf) (search extract)
  - The two inquiries reached different conclusions. NTSB: "sudden massive flooding of the cargo hold" from the collapse of one or more hatch covers. USCG Marine Board: loss of buoyancy and stability from massive flooding of the cargo hold. — [WXYZ, which embeds the NTSB report](https://www.wxyz.com/news/read-the-entire-ntsb-report-on-the-wreck-of-the-edmund-fitzgerald); [TRID record of the USCG report](https://trid.trb.org/View/69706) (search extracts)
- **Edmund Fitzgerald testimony.** BGSU holds "Marine Board of Investigation: Sinking of the EDMUND FITZGERALD records" (GLMS 24), described as microfilm of the seven volumes. HathiTrust also catalogues the 1977 report. — [BGSU finding aid](https://lib-2023.bgsu.edu/findingaids/repositories/4/resources/177); [BGSU item GLMS 24](https://lib.bgsu.edu/finding_aids/items/show/738); [HathiTrust record](https://catalog.hathitrust.org/Record/002744583/Cite) (search extracts)
- **Daniel J. Morrell, USCG MBI report and Commandant's action** (dated 4 March 1968). — [UW asset PDF](https://asset.library.wisc.edu/1711.dl/27SDBX5PQW3WN8M/E/file-747d3.pdf?dl); [UWDC record](https://digital.library.wisc.edu/1711.dl/GYPMTV77OV52587) (search extracts)
  - Public hearings were held in Cleveland from 5 December 1966 to 21 March 1967.
  - The NTSB's 1968 letter on the Morrell: [UNT archive M68_1_2](https://webarchive.library.unt.edu/eot2008/20090118102820/http:/ntsb.gov/Recs/letters/1968/M68_1_2.pdf) (search extract)
- **Carl D. Bradley.**
  - The Commandant's action (July 1959) on the Marine Board record exists only as a third-party transcription. — [us-data.org transcription](https://us-data.org/mi/glm/shipwrecks/carl-d-bradley/bradley-investigation.txt) (search extract)
  - A July 1959 AP story says the board found no evidence of negligence by licensed personnel. — [us-data.org](https://us-data.org/mi/glm/shipwrecks/carl-d-bradley/milwaukee-sent-07241959.txt) (search extract)
  - No full PDF of the report was found.
- **USCG "Proceedings of the Marine Safety Council" magazine** carried summaries of these cases, for example Jan 1960 (Bradley), Jul 1968 (Morrell) and Sep–Dec 1977 (Fitzgerald). They are hosted on dco.uscg.mil. — URLs seen in search results, not fetched by instruction.

**B. Life-Saving Service, Steamboat Inspection and Lake Carriers' Association reports**
- **Annual Report of the US Life-Saving Service.** Many years are on Internet Archive. — [archive.org search API results](https://archive.org/advancedsearch.php?q=title%3A%28%22life-saving+service%22%29+AND+mediatype%3Atexts&fl%5B%5D=identifier&rows=20&output=json) (fetched)
  - Examples: 1876 (annualreportope07servgoog), 1885 (annualreportope04servgoog), 1889 (annualreporto301888unit), 1891, 1893, 1896, 1902 (two copies), and fiscal year 1909 (annualreportofun00unit_2, from the Coast Guard Heritage Museum).
  - One copy ("sketch-of-the-united-states-lifesaving-watermark") carries a CC BY-NC-ND licence: an uploader's tag on a 1884 public-domain text.
  - The fiscal year 1906 report (which would cover the Nov 1905 storm) and the 1914 report (covering 1913) were not found in Internet Archive by title search.
- **Steamboat-Inspection Service; its history, activities and organization** (1922). Several archive.org copies, for example cu31924019221039. — [archive.org](https://archive.org/details/cu31924019221039) (fetched search)
- **Lake Carriers' Association annual report 1913, with "The Great November Storm" on pp. 150–153:**
  - A text transcription is at us-data.org: [us-data.org LCA 1913](https://us-data.org/mi/glm/report/lca-1913/index.html); [p. 150](https://us-data.org/mi/glm/report/lca-1913/p-150.txt) (search extracts)
  - Page images are on Maritime History of the Great Lakes, for example [item 125020](https://images.maritimehistoryofthegreatlakes.ca/125020/page/33) (search extract; host refused this session).

**C. Ship registers and lighthouse lists**
- **Merchant Vessels of the United States** (annual register, from 1867): many years are on Internet Archive. — [archive.org API results](https://archive.org/advancedsearch.php?q=title%3A%28%22merchant+vessels+of+the+united+states%22%29&fl%5B%5D=identifier&rows=25&output=json) (fetched)
  - Examples: the 45th annual list (1913), merchantvesselso46unit (1914), 1888, 1901 and 1902.
  - The 1956 volume is "inlibrary/printdisabled", so it is lend-only.
  - HathiTrust holds the series too, for example the 1867–68 volume in full view. — [HathiTrust](https://catalog.hathitrust.org/Record/008967083); [MHGL guide to US ship documentation](https://stories.maritimehistoryofthegreatlakes.ca/?p=232) (search extracts)
- **Light list: Great Lakes, US and Canada, Ninth Coast Guard District (1947)** on archive.org (lightlist00unkngoog). — [archive.org](https://archive.org/details/lightlist00unkngoog) (fetched search)

**D. National Archives (original wreck reports)**
- **NARA Chicago holds** (finding aid fetched: [archives.gov/chicago/finding-aids/wreck-reports.html](https://www.archives.gov/chicago/finding-aids/wreck-reports.html)):
  - RG 26, Entry 81: Journal of Shipwrecks, 1840–1933
  - RG 26, Entry 241B: Wreck Reports of Stations, 1882–1920 (Chicago, Cleveland, Milwaukee, Duluth and others)
  - RG 36 Customs wreck reports: Duluth 1871–1901, Chicago 1879–1897, Cleveland 1893–1900, plus Detroit, Milwaukee, Port Huron, Sault Ste. Marie and Toledo series up to 1943
  - Microfilm T729: Marine Casualties on the Great Lakes 1863–1873
  - Microfilm T925 and T926: USCG Casualty and Wreck Reports 1913–1939, with index
- **Not online.** The page says nothing is digitized, apart from one National Archives Identifier (69804871, Port Huron).
- **Station logbooks.** Life-Saving Station logs for the Chicago and Cleveland districts, 1876–1943, are at NARA Great Lakes. — [archived NARA page](https://webarchive.library.unt.edu/web/20090115055305/http://www.archives.gov/great-lakes/finding-aids/life-saving-station-logs.html) (search extract)
- **BGSU** has a filmed copy of Cleveland Life-Saving wreck reports 1883–1899. — [BGSU finding aid](https://lib-2023.bgsu.edu/findingaids/repositories/4/resources/2238) (search extract)

**E. Newspapers**
- **Chronicling America date range.** The collection now runs to 1963. Since the 2016 scope change, 1923–1963 papers are added only if state partners show they are not under copyright. — [NEH: Expanding our current scope](https://www.neh.gov/news/expanding-our-current-scope-ndnp); [LOC blog 2022](https://blogs.loc.gov/headlinesandheroes/2022/09/chronicling-america-celebrates-two-major-milestones/); [LOC 2025 upgrade release](https://www.loc.gov/item/prn-25-045) (search extracts)
  - This closes a gap from the earlier notes.
- **LOC's rights statement for Chronicling America** is quoted in the earlier notes: [LOC rights & access](https://www.loc.gov/collections/chronicling-america/about-this-collection/rights-and-access/).

### Inferences

| Source | Verdict |
|---|---|
| USCG MBI reports (Fitzgerald on archive.org, Morrell at UW), NTSB MAR-78-3, NTSB letters | ALLOWED (federal works). Show real pages as "document" shots and credit "US Coast Guard" / "NTSB". The 1976 Navy CURV III stills inside the report are federal too. |
| Fitzgerald MBI testimony (BGSU microfilm) | The content is federal and PD. BGSU's reproduction terms ask for permission before publishing, so ASK PERMISSION, or request the same transcripts from NARA or the USCG (inference). |
| Life-Saving Service annual reports, Steamboat-Inspection history, Merchant Vessels of the US, light lists, Monthly Weather Review | ALLOWED (federal; most were published before 1931). |
| Lake Carriers' Association 1913 annual report | ALLOWED (published in 1914, so public domain in the US). Use page images, not the us-data.org transcription, and check the licence on the MHGL item page before downloading its scans. |
| Later LCA reports (published 1931 and after) | CHECK ITEM (may still be in copyright). |
| NARA Chicago wreck reports | ALLOWED (federal records). They need an on-site visit or a paid reproduction order, so plan around 2–6 weeks (inference). |
| Third-party transcriptions (us-data.org) | Use only to find page numbers. Don't show them on screen as if they were the document. |

**Never-done angles**
- **The investigation's own pages as graphics.** Plot the route from the inquiry's own positions: the NTSB and MBI reports give times and positions for the Fitzgerald and the Anderson, and the 2006 paper gives the final position 46.99°N, 85.11°W. Place those points on the NCEI bathymetry with the 20CRv3 storm moving over them, and insert scanned report pages at the moments each position was logged.
- **Wreck reports for the 1905 and 1913 storms.** Order the NARA T925 microfilm (1913–1939 casualty reports) and the station wreck reports for the 1905 and 1913 storms. Real handwritten wreck reports on screen are rarely shown by other channels (inference; no competitor review done here).

### Gaps
- **Bradley full report.** The full 1959 Bradley MBI report and the testimony transcripts for the Bradley and Morrell inquiries were not located online.
- **HathiTrust and Google Books.** Both were blocked, so their Life-Saving Service, Lake Carriers' Association and Steamboat Inspection holdings (including the 1906 and 1914 reports) were not confirmed.
- **Other report types not researched.** Lighthouse Board annual reports, Supervising Inspector General annual reports and court records (for example limitation-of-liability suits after the Fitzgerald) were not researched within this session's time budget.
- **The NTSB site itself was not reachable.**

---

## Key Question 4: Photos and film. What is public domain at each archive, and what is not?

### Takeaway
- **Free to use, at scale:**
  - Library of Congress Detroit Publishing glass negatives of lake freighters (hundreds of items, "no known restrictions").
  - HABS/HAER (federal).
  - NOAA and NARA federal material (see the earlier notes).
- **Permission needed first:** every Great Lakes regional archive checked. This includes BGSU, Alpena (Thunder Bay Research Collection), the Milwaukee Public Library, the Wisconsin Historical Society, UW-Superior, the Minnesota Historical Society and the Archives of Michigan (Michiganology). Michiganology bans commercial use outright.
- **Maritime History of the Great Lakes** labels each item, with anything from public domain to CC BY-NC-ND.
- **Film:** Prelinger home movies of the Soo Locks exist but show no licence. The 1958 Bradley newsreel material found was Pathé (paid) and Chicago Film Archives items with no rights stated.

### Cited Findings

**A. Library of Congress (fetched via the LOC pictures JSON)**
- **Detroit Publishing Company.**
  - A "freighter" search returns 427 items, for example "[Freighter in Poe Lock, looking down, Sault Ste. Marie, Mich.]" (1903–10, LC-D4-36253). — [LOC det search](https://www.loc.gov/pictures/search/?q=freighter&co=det); [item 2016810108](https://www.loc.gov/pictures/collection/det/item/2016810108/) (fetched)
  - "Whaleback" returns 20 items, for example "Whaleback Str. Pathfinder in the locks" (c1905). — [item 2016796700](https://www.loc.gov/pictures/collection/det/item/2016796700/) (fetched)
  - The rights statement "No known restrictions on publication" was verified in the earlier notes: [video-12 photos notes](../../video-12/research/photos.md)
- **HABS: Au Sable Light Station, Lake Superior.** — [mi0225](https://www.loc.gov/pictures/collection/hh/item/mi0225/) (fetched)
- **HAER: Dry Dock Engine Works, Detroit** (an engine builder for lake ships). — [mi0680](https://www.loc.gov/pictures/collection/hh/item/mi0680/) (fetched)
- **LOC's server.** The www.loc.gov JSON was intermittently empty or refused (403 to WebFetch, and empty bodies) during this session. Plan downloads slowly.

**B. Regional Great Lakes archives: rights terms**
- **BGSU Historical Collections of the Great Lakes:**
  - Contact HCGL "in advance for permission before publishing, broadcasting, or other uses outside fair use".
  - Restrictions are handled case by case.
  - Reproductions are for research, teaching or private study.
  - Source: [BGSU HCGL Use and Reproduction](https://www.bgsu.edu/library/cac/collections/hcgl/use) (search extract)
  - BGSU's framework adds that it "cannot provide permission to publish materials for which it is not the copyright holder". — [BGSU rights framework](https://www.bgsu.edu/library/special-collections-and-libraries/policies/rights--permissions--and-reproductions-policy.html) (search extract)
- **Alpena County George N. Fletcher Public Library, Great Lakes Maritime Collection (co-managed with Thunder Bay NMS):**
  - Contact: tbrc@alpenalibrary.org. — [thunderbay.noaa.gov maritime collection page](https://thunderbay.noaa.gov/heritage/maritime-collection-archive.html) (fetched)
  - Uses beyond research need the rightsholder's permission (earlier notes).
- **Milwaukee Public Library and Wisconsin Historical Society:** permission is required. See the earlier notes: [video-12 photos notes](../../video-12/research/photos.md).
- **UW-Superior Lake Superior Maritime Collections.** Any publication needs permission "for each item used", with a credit to UW-Superior Special Collections. — [UW-Superior fees page](https://library.uwsuper.edu/specialcollections/fees); [St. Catherine exhibit using LSMC images](https://omeka.reclaim.stkate.edu/items/show/4926) (search extracts)
- **University of Wisconsin Digital Collections.** It "generally do[es] not own the rights to materials in these collections". Consult the item's rights information. — [UW Libraries copyright page](https://library.wisc.edu/uwdcc/documentation/copyright) (search extract)
- **Minnesota Historical Society:**
  - Commercial use or publication must be pre-approved, and "many — but not all — uses" carry licensing fees.
  - Permission is one-time, one-project.
  - Sources: [MNHS copyright](https://www.mnhs.org/copyright); [MNHS photo use guide](https://libguides.mnhs.org/photouse/cond) (search extracts)
  - The Minnesota Digital Library has "Wreck of the 'Mataafa' in the harbor, Duluth", 30 Nov 1905 (Northeast Minnesota Historical Collections), with rights not seen. — [MDL nemhc:2200](https://collection.mndigital.org/catalog/nemhc:2200?pn=false) (search extract)
- **Archives of Michigan / Michiganology.** The terms require prior written permission to copy, distribute or publish, and "Use of content for commercial purposes … is prohibited." — [Michiganology terms](https://michiganology.org/terms-of-service) (search extract)
- **Maritime History of the Great Lakes.** Licences are labelled per item. Examples seen: "Attribution-NonCommercial-NoDerivatives", "Attribution only", and "Public domain: Copyright has expired". Some items say the copyright status is unknown. — [MHGL about](https://images.maritimehistoryofthegreatlakes.ca/about/1); [example item 66350](https://images.maritimehistoryofthegreatlakes.ca/66350/data) (search extracts)

**C. Film**
- **Prelinger.** Films are reusable "according to the Creative Commons licenses, if any, that appear on each film's detail page". — [IA help: Prelinger](https://help.archive.org/help/prelinger-archive/) (search extract)
  - Great Lakes home movies exist, but the items found carry **no licence field**:
    - 098717 (1958 trip to the Sault Ste. Marie locks)
    - 098574 (1950s Michigan and Great Lakes)
    - 010054-001 (1940s Great Lakes)
  - Source: [archive.org metadata 098717](https://archive.org/metadata/098717) (fetched)
  - A search of Prelinger's main collection for Great Lakes ore boats and freighters found no matching film (only 4 loose hits). — [archive.org API](https://archive.org/advancedsearch.php) (fetched)
- **1958 Bradley newsreels:**
  - British Pathé issue 58/95, "Ship Disaster on Lake Michigan" (27 Nov 1958), with helicopter and Gull Island shots. — [Learning on Screen record](https://learningonscreen.ac.uk/newsonscreen/search/index.php/story/108411) (search extract)
  - Chicago Film Archives: "Lake Michigan, Ship Sinking Rescue (USS Bradley) 11-19-58" and "SS Carl D. Bradley Lake Michigan Sea Rescue Survivors 11-19-58", rights not seen. — [CFA 12859](https://collections.chicagofilmarchives.org/Detail/objects/12859); [CFA 12858](https://collections.chicagofilmarchives.org/Detail/objects/12858) (search extracts)
- **A 1995 Fitzgerald documentary** is uploaded to the Internet Archive's opensource_movies collection (shipwreck-edmund-fitzgerald-documentary). It is another production's work. — [archive.org](https://archive.org/details/shipwreck-edmund-fitzgerald-documentary) (fetched search)
- **NARA rules for federal film, Universal Newsreel and March of Time** are in the earlier notes (archives.gov permissions pages, fetched 13 Dec 2026).

### Inferences

| Source | Verdict |
|---|---|
| LOC Detroit Publishing freighters, whalebacks and Soo Locks views | ALLOWED. This is the best free source of real lake-freighter photos from 1895–1920 (period-right for 1905 and 1913). |
| LOC HABS/HAER lighthouses, shipyards and wreck drawings | ALLOWED. |
| NOAA and NARA federal photos and film | ALLOWED (see the earlier notes). |
| BGSU HCGL, Alpena TBRC, MPL, WHS, UW-Superior LSMC, MNHS, DPL | ASK PERMISSION. MNHS usually charges. |
| Michiganology | NOT ALLOWED for a monetized channel without written permission (commercial use prohibited). |
| Maritime History of the Great Lakes | CHECK ITEM. Use only items marked "Public domain" or "Attribution only". |
| Prelinger home movies with no licence | CHECK ITEM (leaning not allowed under the strict rule). Items marked Public Domain Mark or CC0 are allowed. |
| British Pathé 1958 reel | NOT ALLOWED (paid newsreel; channel rule). |
| Chicago Film Archives 1958 Bradley rescue films | NOT ALLOWED unless CFA confirms rights. The titles suggest news footage. |
| 1995 documentary on archive.org | NOT ALLOWED (another production's footage). |

- **Photo ages.** Most real photos for a 1905 or 1913 story will come from LOC Detroit Publishing, Chronicling America newspapers and federal reports. For 1958–1975 stories, regional archives hold the photos, and they all need permission. So a data-and-document-led treatment (weather maps, reports, bathymetry, HAER drawings) is the way to look premium without permission bottlenecks.

### Gaps
- **NOAA and NARA catalogues blocked.** The NOAA Digital Library and the NARA catalog could not be searched here, so no item-level Great Lakes hits are listed (for example USCG photos of the Bradley or Morrell rescues).
- **Prelinger licences unread.** The licence field on Prelinger home-movie pages could not be read in a browser view (the API shows none).
- **Archives not checked:** Detroit Historical Society (Dossin Museum) and Great Lakes Shipwreck Historical Society image terms. Expect permission or paid licensing (inference).

---

## Key Question 5: Ship plans and specifications. HAER drawings, builders' plans and vessel databases: what is the licence status?

### Takeaway
- **Clean sources for ship data and drawings:**
  - HAER drawings (federal).
  - The 1987 NPS Isle Royale study drawings (federal).
  - The annual Merchant Vessels of the United States registers (federal), which give official number, tonnage and dimensions.
- **Not clean:** BGSU's Great Lakes Vessels Online index and HCGL plans need permission. No HAER set of a Great Lakes bulk freighter's own plans was found in this session.

### Cited Findings
- **HAER Isle Royale wreck site plans** (Glenlyon, Chisholm–Cumberland). They carry the federal "no known restrictions" statement. — [LOC mi0296](https://www.loc.gov/pictures/collection/hh/item/mi0296/); [mi0297](https://www.loc.gov/pictures/collection/hh/item/mi0297/) (fetched)
- **No HAER set of a lake freighter's own plans was found.** A LOC HABS/HAER search for "great lakes freighter" returned only the Dry Dock Engine Works and the Au Sable Light Station. A search for "william g. mather" returned no ship record. — [LOC HABS/HAER search](https://www.loc.gov/pictures/search/?q=great+lakes+freighter&co=hh) (fetched)
- **BGSU Great Lakes Vessels Online index.** It is part of HCGL, and its use terms require permission before publishing. — [shipindex.org entry](https://www.shipindex.org/resources/328-historical_collections_of_the_great_lakes-great_lakes_vessels_online_index); [BGSU HCGL use](https://www.bgsu.edu/library/cac/collections/hcgl/use) (search extracts)
- **BGSU navigational chart collection.** — [BGSU finding aid](https://lib-2023.bgsu.edu/findingaids/repositories/4/resources/425/collection_organization) (search extract)
- **Merchant Vessels of the United States (registers).** See Key Question 3, item C. They are federal and on Internet Archive for many years.
- **Commercial 3D ship model of the Carl D. Bradley** (a paid asset, not historical data). — [CGTrader](https://www.cgtrader.com/3d-model/ss-carl-d-bradley) (search extract)

### Inferences
- **Copying facts is fine.** Dimensions, tonnage, builder and year from the federal registers are facts. Our own cairo line drawing of a ship's side profile, drawn from those facts and from period LOC photos, is fully owned by the channel.
- **Builders' plans need a request.** American Ship Building and Great Lakes Engineering Works plans for the specific ships would need a request to BGSU, the Alpena library or the Dossin Museum (ASK PERMISSION). None were confirmed online.
- **Do not use the CGTrader model.** It is a paid commercial asset, and the channel's own Flow images or cairo drawings are safer.

### Gaps
- **Ship plans not found online:** no builders' plans for the Fitzgerald, Bradley, Morrell, Mataafa or the 1913 storm ships. BGSU's site was blocked.
- **HAER coverage of preserved freighters unknown.** Whether HAER documented any preserved lake freighter (for example a museum ship) under a name my search missed is unknown. The LOC JSON search was unreliable this session.
