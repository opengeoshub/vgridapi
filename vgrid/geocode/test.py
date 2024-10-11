import mgrs, maidenhead, geohash, georef, olc, vcode
from geocode2geojson import *
# # print(f'latitude, longitude: ({latitude}, {longitude})')
import json
# ############### added by thangqd
latitude, longitude = 10.775275567242561, 106.70679737574993

# OLC
# print('\nOpen Location Code (OLC):')
olc_precision = 11
olc_code = olc.encode(latitude, longitude, olc_precision)
# # # olc_decode = olc.decode(olc_code)
# # # print(f'OLC at precision = {olc_precision}: {olc_code}')
# # # print(f'Decode {olc_code} to center and cell in WGS84 = {olc_decode}')
# # # msg = "Center is {lat}, {lon}".format(lat=olc_decode.latitudeCenter, lon=olc_decode.longitudeCenter)
# # # print (msg)
data = olc2geojson(olc_code)
output_file = 'olc.geojson'
# json_string = geojson.dumps(a)
# print(a)
with open(output_file, 'w') as f:
    geojson.dump(data, f, indent=2)  # 'indent' makes the JSON output more readable

# json_string = geojson.dumps(a)
# print(json_string)

# Vcode
# print('\nVcode:')
vcode_zoom = 23
vcode_code = vcode.latlon2vcode(latitude, longitude, vcode_zoom)
vcode_encode = vcode.vcode2latlon(vcode_code)
# print(f'Vcode at zoom level = {vcode_zoom}: {vcode_code}')
# print(f'Convert {vcode_code} to WGS84 = {vcode_encode}')
data = vcode.vcode2geojson(vcode_code)
output_file = 'vcode.geojson'
# json_string = geojson.dumps(a)
# print(a)
with open(output_file, 'w') as f:
    geojson.dump(data, f, indent=2)  # 'indent' makes the JSON output more readable
# a = geojson.dumps(data,indent=2)
# print (a) # 'indent' makes the JSON output more readable

# # # MGRS
# # print('\nMGRS:')
# # mgrs_precision = 5
# # mgrs_code = mgrs.toMgrs(latitude, longitude, mgrs_precision)
# # mgrs_code_to_wgs = mgrs.toWgs(mgrs_code)
# # print(f'MGRS Code at precision = {mgrs_precision}: {mgrs_code}')
# # print(f'Convert {mgrs_code} to WGS84 = {mgrs_code_to_wgs}')

# # Maidenhead
# # print('\nMaidenhead:')
# # maidenhead_precision = 4
# # maidenhead_code = maidenhead.toMaiden(latitude, longitude, maidenhead_precision)
# # maidenGrid = maidenhead.maidenGrid(maidenhead_code)
# # print(f'Maidenhead Code at precision = {maidenhead_precision}: {maidenhead_code}')
# # print(f'Convert {maidenhead_code} to center and cell in WGS84 = {maidenGrid}')
# # a = maidenhead2geojson(maidenhead_code)
# # json_string = json.dumps(a)

# # print(json_string)

# Geohash
# print('\nGeohash:')
geohash_precision = 9
geohash_code = geohash.encode(latitude, longitude, geohash_precision)
geohash_decode = geohash.decode(geohash_code, True)
# print(f'Geohash Code at precision = {geohash_precision}: {geohash_code}')
# print(f'Decode {geohash_code} to WGS84 = {geohash_decode}')
bbox = geohash.bbox(geohash_code) 
# print(bbox)
data = geohash2geojson(geohash_code)
json_string = json.dumps(data)
# print(json_string)
output_file = 'geohash.geojson'
# json_string = geojson.dumps(a)
# print(a)
with open(output_file, 'w') as f:
    geojson.dump(data, f, indent=2)  # 'indent' makes the JSON output more readable

# # # GEOREF
# # print('\nGEOREF:')
# # georef_precision = 10
# # georef_code = georef.encode(latitude, longitude, georef_precision)
# # georef_decode = georef.decode(georef_code, False)
# # print(f'GEOREF Code at precision = {georef_precision}: {georef_code}')
# # print(f'Decode {georef_code} to WGS84 = {georef_decode}')