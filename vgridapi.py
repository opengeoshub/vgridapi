from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from vgrid.geocode import  geohash, georef, maidenhead, mgrs, olc
from vgrid.geocode.gars import GARSGrid
from vgrid.geocode.s2 import LatLng, CellId
from vgrid.geocode.geocode2geojson import *
from vgrid.geocode.vcode import *
import h3


serve = FastAPI()

# Enable CORS for all routes
serve.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this to restrict allowed origins as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@serve.get("/api/vcode2geojson")
async def vcode2geojson_api(vcode: str):
    """Convert a vcode to GeoJSON."""
    if not vcode:
        raise HTTPException(status_code=400, detail="vcode parameter is required")

    try:
        result = vcode2geojson(vcode)
        # return jsonify({'vcode2geojson': result}) 
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/vcode2bbox")
async def vcode2bbox_api(vcode: str):
    """Convert a vcode to its bounding box."""
    if not vcode:
        raise HTTPException(status_code=400, detail="vcode parameter is required")

    try:
        result = vcode2bbox(vcode)
        # return jsonify({'vcode2geojson': result})  
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2vcode")
async def latlon2vcode_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision/ zoom_level (0-25) to vcode."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)
        # Validate precision range (0-25)
        if prec < 0 or prec > 25:
            raise HTTPException(status_code=400, detail="Vcode precision/ zoom level must be between 0 and 25.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")
    try:
        result = latlon2vcode(lat, lon, prec)
        return {"vcode": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2olc")
async def latlon2olc_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision/ code_len(10-15) to OLC (Plus Code)."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)
         # Validate precision range (10-15)
        if prec < 10 or prec > 15:
            raise HTTPException(status_code=400, detail="OLC precision/ code length must be between 10 and 15.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        result = olc.encode(lat, lon, prec)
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


@serve.get("/api/latlon2mgrs")
async def latlon2mgrs_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision(0-5) to MGRS code."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)
        # Validate precision range (0-5)
        if prec < 0 or prec > 5:
            raise HTTPException(status_code=400, detail="MGRS precision must be between 0 and 5.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        result = mgrs.toMgrs(lat, lon, prec)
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

@serve.get("/api/latlon2maidenhead")
async def latlon2maidenhead_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision (1-4) to Maidenhead code."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)

        # Validate precision range (1-4)
        if prec < 1 or prec > 4:
            raise HTTPException(status_code=400, detail="Maidenhead precision must be between 1 and 4.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        result = maidenhead.toMaiden(lat, lon, prec)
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

@serve.get("/api/latlon2geohash")
async def latlon2geohash_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision (1-30) to Geohash code."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)

        # Validate precision range (1-30)
        if prec < 1 or prec > 30:
            raise HTTPException(status_code=400, detail="Geohash precision must be between 1 and 30.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        result = geohash.encode(lat, lon, prec)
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
async def latlon2georef_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision (0-10) to GEOREF code."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)

        # Validate precision range (0-10)
        if prec < 0 or prec > 10:
            raise HTTPException(status_code=400, detail="GEOREF precision must be between 0 and 10.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        result = georef.encode(lat, lon, prec)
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


@serve.get("/api/latlon2gars")
async def latlon2gars_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision ([1, 5, 15, 30] minutes) to GARS code."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)
        # Validate precision range in [1,5,15,30] minutes
        if prec not in [1,5,15,30]:
            raise HTTPException(status_code=400, detail="GARS precision must be in [1, 5, 15, 30] minutes.")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        gars_grid = GARSGrid.from_latlon(lat, lon, prec)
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


@serve.get("/api/latlon2h3")
async def latlon2gars_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision (0-15) to H3 code."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)

        # Validate precision range (0-15)
        if prec < 0 or prec > 15:
            raise HTTPException(status_code=400, detail="H3 precision must be between 0 and 15")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        result = h3.latlng_to_cell(lat, lon, prec)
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
async def latlon2s2_api(latlonprec: str = Query(...)):
    """Convert latitude, longitude, precision (0-30) to S2 code."""
    try:
        lat, lon, prec = map(float, latlonprec.split(","))
        prec = int(prec)

        # Validate precision range (0-30)
        if prec < 0 or prec > 30:
            raise HTTPException(status_code=400, detail="S2 precision must be between 0 and 30")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonprec=latitude,longitude,precision")

    try:
        lat_lng = LatLng.from_degrees(lat, lon)
        cell_id = CellId.from_lat_lng(lat_lng)
        cell_id = cell_id.parent(prec)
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(serve, host="0.0.0.0", port=5000)