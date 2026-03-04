import json
import csv
import random
from collections import Counter
from shapely.geometry import shape

INPUT_JSON = "/Users/uva/Documents/json /tl_2025_us_county.json"
INPUT_CSV  = "/Users/uva/Documents/json /counties_centroids.csv"

STATE_FIPS = {
    '01': 'Alabama', '02': 'Alaska', '04': 'Arizona', '05': 'Arkansas',
    '06': 'California', '08': 'Colorado', '09': 'Connecticut', '10': 'Delaware',
    '11': 'District of Columbia', '12': 'Florida', '13': 'Georgia', '15': 'Hawaii',
    '16': 'Idaho', '17': 'Illinois', '18': 'Indiana', '19': 'Iowa',
    '20': 'Kansas', '21': 'Kentucky', '22': 'Louisiana', '23': 'Maine',
    '24': 'Maryland', '25': 'Massachusetts', '26': 'Michigan', '27': 'Minnesota',
    '28': 'Mississippi', '29': 'Missouri', '30': 'Montana', '31': 'Nebraska',
    '32': 'Nevada', '33': 'New Hampshire', '34': 'New Jersey', '35': 'New Mexico',
    '36': 'New York', '37': 'North Carolina', '38': 'North Dakota', '39': 'Ohio',
    '40': 'Oklahoma', '41': 'Oregon', '42': 'Pennsylvania', '44': 'Rhode Island',
    '45': 'South Carolina', '46': 'South Dakota', '47': 'Tennessee', '48': 'Texas',
    '49': 'Utah', '50': 'Vermont', '51': 'Virginia', '53': 'Washington',
    '54': 'West Virginia', '55': 'Wisconsin', '56': 'Wyoming',
    '60': 'American Samoa', '66': 'Guam', '69': 'Commonwealth of the Northern Mariana Islands',
    '72': 'Puerto Rico', '78': 'United States Virgin Islands'
}

# Known real-world reference data for spot-checking
# Format: (GEOID, County Name, State, approx centroid lon, approx centroid lat)
KNOWN_COUNTIES = [
    ('06037', 'Los Angeles', 'California', -118.3, 34.3),
    ('17031', 'Cook', 'Illinois', -87.8, 41.8),
    ('48201', 'Harris', 'Texas', -95.4, 29.8),
    ('04013', 'Maricopa', 'Arizona', -112.5, 33.4),
    ('36061', 'New York', 'New York', -73.97, 40.78),
    ('06073', 'San Diego', 'California', -116.7, 33.0),
    ('12086', 'Miami-Dade', 'Florida', -80.5, 25.6),
    ('53033', 'King', 'Washington', -121.8, 47.5),
    ('19153', 'Polk', 'Iowa', -93.6, 41.7),
    ('20091', 'Johnson', 'Kansas', -94.8, 38.9),
]

errors = []
warnings = []
info = []

# ===================== LOAD JSON =====================
print("=" * 60)
print("LOADING SOURCE JSON...")
print("=" * 60)
with open(INPUT_JSON, 'r') as f:
    geo = json.load(f)

features = geo.get('features', [])
json_count = len(features)
info.append(f"JSON feature count: {json_count}")

# Build a lookup by GEOID from JSON
json_lookup = {}
for feat in features:
    props = feat.get('properties', {})
    geoid = props.get('GEOID', '')
    json_lookup[geoid] = {
        'props': props,
        'geometry': feat.get('geometry')
    }

# ===================== LOAD CSV =====================
print("LOADING OUTPUT CSV...")
with open(INPUT_CSV, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    csv_rows = list(reader)

csv_count = len(csv_rows)
info.append(f"CSV row count: {csv_count}")

# ===================== CHECK 1: ROW COUNT =====================
print("\n" + "=" * 60)
print("CHECK 1: Row count match")
print("=" * 60)
if json_count == csv_count:
    info.append(f"PASS: Row count matches ({json_count} features = {csv_count} CSV rows)")
    print(f"  PASS: {json_count} == {csv_count}")
else:
    errors.append(f"FAIL: JSON has {json_count} features but CSV has {csv_count} rows")
    print(f"  FAIL: {json_count} != {csv_count}")

# ===================== CHECK 2: EVERY JSON GEOID IN CSV =====================
print("\n" + "=" * 60)
print("CHECK 2: Every JSON feature has a matching CSV row (by GEOID)")
print("=" * 60)
csv_geoid_set = {row['GEOID'] for row in csv_rows}
missing_in_csv = []
for geoid in json_lookup:
    if geoid not in csv_geoid_set:
        missing_in_csv.append(geoid)
if missing_in_csv:
    errors.append(f"FAIL: {len(missing_in_csv)} JSON GEOIDs missing from CSV: {missing_in_csv[:10]}")
    print(f"  FAIL: {len(missing_in_csv)} missing")
else:
    info.append("PASS: All JSON GEOIDs present in CSV")
    print("  PASS")

# ===================== CHECK 3: FIELD VALUE MATCH =====================
print("\n" + "=" * 60)
print("CHECK 3: Field values (NAME, STATEFP, COUNTYFP, STATE_NAME) for ALL rows")
print("=" * 60)
field_mismatches = []
state_name_errors_list = []
for row in csv_rows:
    geoid = row['GEOID']
    if geoid not in json_lookup:
        continue
    jp = json_lookup[geoid]['props']
    if row['NAME'] != jp.get('NAME', ''):
        field_mismatches.append(f"GEOID {geoid}: NAME csv='{row['NAME']}' json='{jp.get('NAME')}'")
    if row['STATEFP'] != jp.get('STATEFP', ''):
        field_mismatches.append(f"GEOID {geoid}: STATEFP csv='{row['STATEFP']}' json='{jp.get('STATEFP')}'")
    if row['COUNTYFP'] != jp.get('COUNTYFP', ''):
        field_mismatches.append(f"GEOID {geoid}: COUNTYFP csv='{row['COUNTYFP']}' json='{jp.get('COUNTYFP')}'")
    expected_state = STATE_FIPS.get(row['STATEFP'], 'Unknown')
    if row['STATE_NAME'] != expected_state:
        state_name_errors_list.append(f"GEOID {geoid}: STATE_NAME csv='{row['STATE_NAME']}' expected='{expected_state}'")

if field_mismatches:
    errors.append(f"FAIL: {len(field_mismatches)} field mismatches found")
    for m in field_mismatches[:5]:
        print(f"  {m}")
else:
    info.append(f"PASS: All {csv_count} rows have correct NAME, STATEFP, COUNTYFP vs JSON")
    print("  PASS: All field values match")

if state_name_errors_list:
    errors.append(f"FAIL: {len(state_name_errors_list)} STATE_NAME mapping errors")
    for m in state_name_errors_list[:5]:
        print(f"  {m}")
else:
    info.append(f"PASS: All STATE_NAME values correctly mapped from FIPS codes")
    print("  PASS: STATE_NAME mapping correct")

# ===================== CHECK 4: CENTROID COORDINATES BOUNDS =====================
print("\n" + "=" * 60)
print("CHECK 4: Centroid coordinates within US bounding box")
print("=" * 60)
US_LAT_MIN, US_LAT_MAX = -15.0, 72.0
out_of_bounds = []
for row in csv_rows:
    try:
        lon = float(row['CENTROID_LON'])
        lat = float(row['CENTROID_LAT'])
    except ValueError:
        out_of_bounds.append(f"GEOID {row['GEOID']}: non-numeric centroid")
        continue
    if not (US_LAT_MIN <= lat <= US_LAT_MAX):
        out_of_bounds.append(f"GEOID {row['GEOID']} ({row['NAME']}, {row['STATE_NAME']}): lat={lat}")
if out_of_bounds:
    errors.append(f"FAIL: {len(out_of_bounds)} centroids out of expected US bounds")
    for o in out_of_bounds[:5]:
        print(f"  {o}")
else:
    info.append(f"PASS: All {csv_count} centroids within US coordinate bounds")
    print("  PASS")

# ===================== CHECK 5: CENTROID vs ORIGINAL INTPT =====================
print("\n" + "=" * 60)
print("CHECK 5: Centroid vs Census internal point (tolerance 1.0 deg)")
print("=" * 60)
large_deviations = []
for row in csv_rows:
    try:
        c_lon = float(row['CENTROID_LON'])
        c_lat = float(row['CENTROID_LAT'])
        o_lon = float(row['INTPTLON_ORIG'])
        o_lat = float(row['INTPTLAT_ORIG'])
    except (ValueError, KeyError):
        continue
    d_lon = abs(c_lon - o_lon)
    d_lat = abs(c_lat - o_lat)
    if d_lon > 1.0 or d_lat > 1.0:
        large_deviations.append(
            f"GEOID {row['GEOID']} ({row['NAME']}, {row['STATE_NAME']}): "
            f"centroid=({c_lon:.4f},{c_lat:.4f}) intpt=({o_lon:.4f},{o_lat:.4f}) "
            f"delta=({d_lon:.4f},{d_lat:.4f})"
        )
if large_deviations:
    warnings.append(f"WARNING: {len(large_deviations)} counties have centroid >1 deg from Census internal point (may be valid for irregular shapes)")
    for d in large_deviations:
        print(f"  {d}")
else:
    info.append(f"PASS: All centroids within 1 deg of Census internal points")
    print("  PASS")

# ===================== CHECK 6: CENTROID RECALCULATION SPOT CHECK =====================
print("\n" + "=" * 60)
print("CHECK 6: Recalculate centroids for 20 random counties")
print("=" * 60)
random.seed(42)
sample_geoids = random.sample(list(json_lookup.keys()), min(20, len(json_lookup)))
centroid_recheck_errors = []
for geoid in sample_geoids:
    jdata = json_lookup[geoid]
    geom = jdata['geometry']
    if not geom:
        continue
    s = shape(geom)
    expected_lon = s.centroid.x
    expected_lat = s.centroid.y
    csv_match = [r for r in csv_rows if r['GEOID'] == geoid]
    if not csv_match:
        centroid_recheck_errors.append(f"GEOID {geoid}: not found in CSV")
        continue
    csv_lon = float(csv_match[0]['CENTROID_LON'])
    csv_lat = float(csv_match[0]['CENTROID_LAT'])
    if abs(csv_lon - expected_lon) > 1e-6 or abs(csv_lat - expected_lat) > 1e-6:
        centroid_recheck_errors.append(
            f"GEOID {geoid}: CSV=({csv_lon},{csv_lat}) expected=({expected_lon},{expected_lat})"
        )
if centroid_recheck_errors:
    errors.append(f"FAIL: {len(centroid_recheck_errors)} centroid recalculation mismatches")
    for e in centroid_recheck_errors:
        print(f"  {e}")
else:
    info.append(f"PASS: 20 randomly sampled centroids match recalculation exactly")
    print("  PASS")

# ===================== CHECK 7: KNOWN COUNTY CROSS-REFERENCE =====================
print("\n" + "=" * 60)
print("CHECK 7: Cross-reference against 10 known real-world counties")
print("=" * 60)
for geoid, expected_name, expected_state, approx_lon, approx_lat in KNOWN_COUNTIES:
    csv_match = [r for r in csv_rows if r['GEOID'] == geoid]
    if not csv_match:
        errors.append(f"FAIL: Known county GEOID {geoid} ({expected_name}, {expected_state}) not found in CSV")
        print(f"  FAIL: GEOID {geoid} MISSING")
        continue
    row = csv_match[0]
    ok = True
    details = f"GEOID {geoid}: "
    if row['NAME'] != expected_name:
        errors.append(f"FAIL: GEOID {geoid} NAME='{row['NAME']}' expected='{expected_name}'")
        details += f"NAME MISMATCH(csv='{row['NAME']}' expected='{expected_name}') "
        ok = False
    if row['STATE_NAME'] != expected_state:
        errors.append(f"FAIL: GEOID {geoid} STATE='{row['STATE_NAME']}' expected='{expected_state}'")
        details += f"STATE MISMATCH "
        ok = False
    c_lon = float(row['CENTROID_LON'])
    c_lat = float(row['CENTROID_LAT'])
    if abs(c_lon - approx_lon) > 2.0 or abs(c_lat - approx_lat) > 2.0:
        errors.append(f"FAIL: GEOID {geoid} centroid ({c_lon:.2f},{c_lat:.2f}) far from expected ({approx_lon},{approx_lat})")
        details += f"CENTROID FAR OFF "
        ok = False
    if ok:
        info.append(f"PASS: {expected_name} County, {expected_state} (GEOID {geoid})")
        print(f"  PASS: {expected_name} County, {expected_state} (centroid={c_lon:.4f},{c_lat:.4f})")
    else:
        print(f"  FAIL: {details}")

# ===================== CHECK 8: STATE DISTRIBUTION =====================
print("\n" + "=" * 60)
print("CHECK 8: State distribution sanity check")
print("=" * 60)
state_counts = Counter(row['STATE_NAME'] for row in csv_rows)
EXPECTED_RANGES = {
    'Texas': (250, 260),
    'Georgia': (155, 165),
    'Kentucky': (118, 122),
    'California': (56, 60),
}
for state, (lo, hi) in EXPECTED_RANGES.items():
    actual = state_counts.get(state, 0)
    if lo <= actual <= hi:
        info.append(f"PASS: {state} has {actual} counties (expected {lo}-{hi})")
        print(f"  PASS: {state}: {actual} counties (expected {lo}-{hi})")
    else:
        warnings.append(f"WARNING: {state} has {actual} counties (expected {lo}-{hi})")
        print(f"  WARNING: {state}: {actual} counties (expected {lo}-{hi})")

total_states = len(state_counts)
info.append(f"Total unique states/territories in CSV: {total_states}")
print(f"  Total unique states/territories: {total_states}")

# ===================== FINAL REPORT =====================
print("\n" + "=" * 60)
print("VALIDATION SUMMARY")
print("=" * 60)
print(f"\nTOTAL CHECKS RUN: 8")
print(f"PASS: {len(info)}")
print(f"WARNINGS: {len(warnings)}")
print(f"ERRORS: {len(errors)}")

if warnings:
    print("\n--- WARNINGS ---")
    for w in warnings:
        print(f"  {w}")

if errors:
    print("\n--- ERRORS ---")
    for e in errors:
        print(f"  {e}")
    print("\nVALIDATION FAILED")
else:
    if warnings:
        print("\nVALIDATION PASSED WITH WARNINGS")
    else:
        print("\nVALIDATION PASSED — ALL CHECKS OK")
