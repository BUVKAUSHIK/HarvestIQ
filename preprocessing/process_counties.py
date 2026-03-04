import json
import csv
from shapely.geometry import shape

# Dictionary of US State FIPS codes to State Names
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

input_geo = "/Users/uva/Documents/json /tl_2025_us_county.json"
output_csv = "/Users/uva/Documents/json /counties_centroids.csv"

print(f"Loading {input_geo}...")
with open(input_geo, 'r') as f:
    data = json.load(f)

print(f"Processing {len(data.get('features', []))} features...")

with open(output_csv, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    # Header
    writer.writerow([
        'STATEFP', 'STATE_NAME', 'COUNTYFP', 'GEOID', 'NAME', 'NAMELSAD', 
        'CENTROID_LON', 'CENTROID_LAT', 
        'INTPTLON_ORIG', 'INTPTLAT_ORIG', 'ALAND', 'AWATER'
    ])
    
    for count, feature in enumerate(data.get('features', [])):
        props = feature.get('properties', {})
        geom = feature.get('geometry')
        
        centroid_lon = ''
        centroid_lat = ''
        
        if geom:
            try:
                s = shape(geom)
                centroid = s.centroid
                centroid_lon = centroid.x
                centroid_lat = centroid.y
            except Exception as e:
                print(f"Error calculating centroid for GEOID {props.get('GEOID')}: {e}")
        
        state_fips = props.get('STATEFP', '')
        state_name = STATE_FIPS.get(state_fips, 'Unknown')
        
        writer.writerow([
            state_fips,
            state_name,
            props.get('COUNTYFP', ''),
            props.get('GEOID', ''),
            props.get('NAME', ''),
            props.get('NAMELSAD', ''),
            centroid_lon,
            centroid_lat,
            props.get('INTPTLON', ''),
            props.get('INTPTLAT', ''),
            props.get('ALAND', ''),
            props.get('AWATER', '')
        ])
        
        if (count + 1) % 500 == 0:
            print(f"Processed {count + 1} features...")

print(f"Finished. Saved to {output_csv}")
