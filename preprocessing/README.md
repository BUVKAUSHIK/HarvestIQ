# Preprocessing Scripts

These scripts run **locally** (not on Databricks) to convert the raw US Census TIGER/Line county shapefile into a centroids CSV that gets uploaded to Databricks.

---

## Scripts

### `process_counties.py`
Reads the Census shapefile (`tl_2025_us_county.shp`) and computes the centroid latitude/longitude for each of the 3,000+ US counties. Outputs `counties_centroids.csv`.

### `validate_counties.py`
Runs an 8-check validation suite against the generated CSV to verify:
1. No missing FIPS codes
2. No duplicate counties
3. Latitude in valid US range (24°N – 50°N)
4. Longitude in valid US range (-125°W – -66°W)
5. All 50 states + DC represented
6. Expected county count (~3,200+)
7. No null centroids
8. FIPS codes are 5-digit strings

---

## How to Run

```bash
pip install shapely pandas geopandas
python preprocessing/process_counties.py
python preprocessing/validate_counties.py
```

**Output:** `data/counties_centroids.csv`

Upload this file to Databricks as:
```
workspace.default.us_county_geometry
```

---

## Input Data

Download the shapefile from the US Census Bureau:
- **URL:** https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html
- **File:** `tl_2025_us_county.zip`
- Extract and place `tl_2025_us_county.*` files in the `data/` directory.
