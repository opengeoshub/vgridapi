from vgrid.geocode import mgrs
from vgrid.geocode.geocode2geojson import *
latitude, longitude = 10.775275567242561, 106.70679737574993

# GEOREF
georef_precision = 5
georef_code = georef.encode(latitude, longitude, georef_precision)
georef_code = 'VGBL42404651'
georef_decode = georef.decode(georef_code, False)
print(f'latitude, longitude = {latitude},{longitude}')

print(f'GEOREF Code at precision = {georef_precision}: {georef_code}')
print(f'Decode {georef_code} to WGS84 = {georef_decode}')

data = georef2geojson('VGBL42404651')
output_file = 'georef.geojson'
with open(output_file, 'w') as f:
    geojson.dump(data, f, indent=2)  # 'indent' makes the JSON output more readable
print(f'GeoJSON written to {output_file}')
