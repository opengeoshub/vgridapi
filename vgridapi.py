from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from vgrid.geocode import  geohash, georef, maidenhead, mgrs, olc
from vgrid.utils.gars.garsgrid import GARSGrid
from vgrid.geocode.s2 import LatLng, CellId
from vgrid.geocode.geocode2geojson import *
from vgrid.geocode.geocode2geojson import eaggrisea4t2geojson
from vgrid.geocode.tilecode import *
import h3
from rhealpixdggs.dggs import RHEALPixDGGS
from rhealpixdggs.ellipsoids import WGS84_ELLIPSOID

from vgrid.utils.eaggr.eaggr import Eaggr
from vgrid.utils.eaggr.enums.model import Model
from vgrid.utils.eaggr.enums.shape_string_format import ShapeStringFormat
from vgrid.utils.eaggr.shapes.lat_long_point import LatLongPoint
from vgrid.utils.eaggr.shapes.dggs_cell import DggsCell


import logging


serve = FastAPI()

# Enable CORS for all routes
serve.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this to restrict allowed origins as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@serve.get("/api/latlon2h3")
async def latlon2h3_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution (0-15) to H3 code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        # Validate resolution range (0-15)
        if res < 0 or res > 15:
            raise HTTPException(status_code=400, detail="H3 resolution must be between 0 and 15")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        result = h3.latlng_to_cell(lat, lon, res)
        return {"h3": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/h32geojson")
async def h32geojson_api(h3: str):
    """Convert H3 code to GeoJSON."""
    if not h3:
        raise HTTPException(status_code=400, detail="H3 code is required")
    try:
        result = h32geojson(h3)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2s2")
async def latlon2s2_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution (0-30) to S2 code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        # Validate resolution range (0-30)
        if res < 0 or res > 30:
            raise HTTPException(status_code=400, detail="S2 resolution must be between 0 and 30")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        lat_lng = LatLng.from_degrees(lat, lon)
        cell_id = CellId.from_lat_lng(lat_lng)
        cell_id = cell_id.parent(res)
        result= CellId.to_token(cell_id)
        return {"s2": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/s22geojson")
async def s22geojson_api(s2: str):
    """Convert S2 code to GeoJSON."""
    if not s2:
        raise HTTPException(status_code=400, detail="H3 code is required")

    try:
        result = s22geojson(s2)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2rhealpix")
async def latlon2rhealpix_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0-15] to rhealpix code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range [0-15]
        if res < 0 or res > 15:
            raise HTTPException(status_code=400, detail="Rhealpix resolution must be between 0 and 15")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        E = WGS84_ELLIPSOID
        rdggs = RHEALPixDGGS(ellipsoid=E, north_square=1, south_square=3, N_side=3)
        point = (lon, lat)
        rhealpix_cell = rdggs.cell_from_point(res, point, plane=False)
        return {"rhealpix":str(rhealpix_cell)}
    except Exception as e:
        logging.error(f"Error in latlon2rhealpix: {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2rhealpix")

@serve.get("/api/rhealpix2geojson")
async def rhealpix2geojson_api(rhealpix: str):
    """Convert Rhealpix code to GeoJSON."""
    if not rhealpix:
        raise HTTPException(status_code=400, detail="Rhealpix code is required")

    try:
        result = rhealpix2geojson(rhealpix)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in rhealpix2geojson")


@serve.get("/api/latlon2eaggrisea4t")
async def latlon2eaggrisea4t_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0-38] to EaggrISEA4T code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range [0-38]
        if res < 0 or res > 38:
            raise HTTPException(status_code=400, detail="EaggrISEA4T resolution must be between 0 and 38")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        eaggr_dggs = Eaggr(Model.ISEA4T)
        max_accuracy = 10**(-10) # maximum cell_id length with 40 characters
        lat_long_point = LatLongPoint(lat, lon, max_accuracy)
        eaggr_cell_max_accuracy = eaggr_dggs.convert_point_to_dggs_cell(lat_long_point)
        cell_id_len = res+2
        eaggr_cell = DggsCell(eaggr_cell_max_accuracy._cell_id[:cell_id_len])
        return {"eaggrisea4t":eaggr_cell._cell_id}
    
    except Exception as e:
        # logging.error(f"Error in latlon2eaggrisea4t: {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2eaggrisea4t")

@serve.get("/api/eaggrisea4t2geojson")
async def eaggrisea4t2geojson_api(eaggrisea4t: str):
    """Convert Rhealpix code to GeoJSON."""
    if not eaggrisea4t:
        raise HTTPException(status_code=400, detail="EaggrISEA4T code is required")

    try:
        result = eaggrisea4t2geojson(eaggrisea4t)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in eaggrisea4t2geojson")


@serve.get("/api/latlon2olc")
async def latlon2olc_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution/ code_len(10-15) to OLC (Plus Code)."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
         # Validate resolution range (10-15)
        if res < 10 or res > 15:
            raise HTTPException(status_code=400, detail="OLC resolution/ code length must be between 10 and 15.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        result = olc.encode(lat, lon, res)
        return {"olc": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/olc2geojson")
async def olc2geojson_api(olc: str):
    """Convert OLC/ Google Plus Codes to GeoJSON."""
    if not olc:
        raise HTTPException(status_code=400, detail="olc_code parameter is required")
    try:
        result = olc2geojson(olc)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2geohash")
async def latlon2geohash_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution (1-30) to Geohash code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        # Validate resolution range (1-30)
        if res < 1 or res > 30:
            raise HTTPException(status_code=400, detail="Geohash resolution must be between 1 and 30.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        result = geohash.encode(lat, lon, res)
        return {"geohash": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/geohash2geojson")
async def geohash2geojson_api(geohash: str):
    """Convert Geohash code to GeoJSON."""
    if not geohash:
        raise HTTPException(status_code=400, detail="geohash code is required")

    try:
        result = geohash2geojson(geohash)
        # return jsonify({'geohash2geojson': result}) 
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/latlon2georef")
async def latlon2georef_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution (0-10) to GEOREF code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        # Validate resolution range (0-10)
        if res < 0 or res > 10:
            raise HTTPException(status_code=400, detail="GEOREF resolution must be between 0 and 10.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        result = georef.encode(lat, lon, res)
        return {"georef": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/georef2geojson")
async def georef2geojson_api(georef: str):
    """Convert GEOREF code to GeoJSON."""
    if not georef:
        raise HTTPException(status_code=400, detail="georef code is required")

    try:
        result = georef2geojson(georef)
        # return jsonify({'georef2geojson': result}) 
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/tilecode2geojson")
async def tilecode2geojson_api(tilecode: str):
    """Convert a Tilecode to GeoJSON."""
    if not tilecode:
        raise HTTPException(status_code=400, detail="Tilecode parameter is required")

    try:
        result = tilecode2geojson(tilecode)
        # return jsonify({'vcode2geojson': result}) 
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/latlon2mgrs")
async def latlon2mgrs_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution(0-5) to MGRS code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range (0-5)
        if res < 0 or res > 5:
            raise HTTPException(status_code=400, detail="MGRS resolution must be between 0 and 5.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        result = mgrs.toMgrs(lat, lon, res)
        return {"mgrs": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/mgrs2geojson")
async def mgrs2geojson_api(mgrs: str):
    """Convert MGRS code to GeoJSON."""
    if not mgrs:
        raise HTTPException(status_code=400, detail="MGRS code is required")

    try:
        result = mgrs2geojson(mgrs)
        # return jsonify({'mgrs2geojson': result}) 
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2tilecode")
async def latlon2tilecode_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution/ zoom_level (0-25) to Tilecode."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range (0-25)
        if res < 0 or res > 25:
            raise HTTPException(status_code=400, detail="Tilecode resolution/ zoom level must be between 0 and 25.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")
    try:
        result = latlon2tilecode(lat, lon, res)
        return {"tilecode": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/latlon2maidenhead")
async def latlon2maidenhead_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution (1-4) to Maidenhead code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        # Validate resolution range (1-4)
        if res < 1 or res > 4:
            raise HTTPException(status_code=400, detail="Maidenhead resolution must be between 1 and 4.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        result = maidenhead.toMaiden(lat, lon, res)
        return {"maidenhead": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/maidenhead2geojson")
async def maidenhead2geojson_api(maidenhead: str):
    """Convert Maidenhead code to GeoJSON."""
    if not maidenhead:
        raise HTTPException(status_code=400, detail="Maidenhead code is required")

    try:
        result = maidenhead2geojson(maidenhead)
        # return jsonify({'maidenhead2geojson': result}) 
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2gars")
async def latlon2gars_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution ([1, 5, 15, 30] minutes) to GARS code."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range in [1,5,15,30] minutes
        if res not in [1,5,15,30]:
            raise HTTPException(status_code=400, detail="GARS resolution must be in [1, 5, 15, 30] minutes.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        gars_grid = GARSGrid.from_latlon(lat, lon, res)
        result = gars_grid.gars_id
        return {"gars": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/gars2geojson")
async def gars2geojson_api(gars: str):
    """Convert GARS code to GeoJSON."""
    if not gars:
        raise HTTPException(status_code=400, detail="GARS code is required")

    try:
        result = gars2geojson(gars)
        # return jsonify({'georef2geojson': result}) 
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(serve, host="0.0.0.0", port=5000)