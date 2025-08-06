from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from vgrid.conversion.dggs2geo.h32geo  import h32geojson
from vgrid.conversion.dggs2geo.s22geo import s22geojson
from vgrid.conversion.dggs2geo.a52geo import a52geojson
from vgrid.conversion.dggs2geo.rhealpix2geo import rhealpix2geojson
from vgrid.conversion.dggs2geo.isea4t2geo import isea4t2geojson
from vgrid.conversion.dggs2geo.isea3h2geo import isea3h2geojson
from vgrid.conversion.dggs2geo.ease2geo import ease2geojson
from vgrid.conversion.dggs2geo.qtm2geo import qtm2geojson
from vgrid.conversion.dggs2geo.olc2geo import olc2geojson
from vgrid.conversion.dggs2geo.geohash2geo import geohash2geojson
from vgrid.conversion.dggs2geo.georef2geo import georef2geojson
from vgrid.conversion.dggs2geo.mgrs2geo import mgrs2geojson
from vgrid.conversion.dggs2geo.tilecode2geo import tilecode2geojson
from vgrid.conversion.dggs2geo.quadkey2geo import quadkey2geojson
from vgrid.conversion.dggs2geo.maidenhead2geo import maidenhead2geojson
from vgrid.conversion.dggs2geo.gars2geo import gars2geojson
from vgrid.conversion.latlon2dggs import *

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
################
# H3
################
@serve.get("/api/latlon2h3")
async def latlon2h3_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..15] to H3 ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        # Validate resolution range (0-15)
        if res < 0 or res > 15:
            raise HTTPException(status_code=400, detail="H3 resolution must be in [0..15")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        h3_id = latlon2h3(lat, lon, res)
        return {"h3": h3_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/h32geojson")
async def h32geojson_api(h3: str):
    """Convert H3 ID to GeoJSON."""
    if not h3:
        raise HTTPException(status_code=400, detail="H3 ID is required")
    try:
        h3_geojson = h32geojson(h3)
        return h3_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# S2
################        
@serve.get("/api/latlon2s2")
async def latlon2s2_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..30] to S2 Token."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range (0-30)
        if res < 0 or res > 30:
            raise HTTPException(status_code=400, detail="S2 resolution must be in [0..30]")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        s2_token = latlon2s2(lat, lon, res)
        return {"s2": s2_token}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/s22geojson")
async def s22geojson_api(s2: str):
    """Convert S2 Token to GeoJSON."""
    if not s2:
        raise HTTPException(status_code=400, detail="S2 Token is required")

    try:
        s2_geojson = s22geojson(s2)
        return s2_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# A5
################
@serve.get("/api/latlon2a5")
async def latlon2a5_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..29] to A5 Hex."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range (0-29)
        if res < 0 or res > 29:
            raise HTTPException(status_code=400, detail="A5 resolution must be in [0..29]")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        a5_hex = latlon2a5(lat, lon, res)
        return {"a5": a5_hex}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/a52geojson")
async def a52geojson_api(a5: str):
    """Convert A5 Hex to GeoJSON."""
    if not a5:
        raise HTTPException(status_code=400, detail="A5 Hex is required")

    try:
        a5_geojson = a52geojson(a5)
        return a5_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# rHEALPIx
################
@serve.get("/api/latlon2rhealpix")
async def latlon2rhealpix_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..15] to rHEALPix ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range [0-15]
        if res < 0 or res > 15:
            raise HTTPException(status_code=400, detail="rHEALPix resolution must be in [0..15]")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        realpix_id = latlon2rhealpix(lat, lon, res)
        return {"rhealpix": realpix_id}
    except Exception as e:
        logging.error(f"Error in latlon2rhealpix: {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2rhealpix")

@serve.get("/api/rhealpix2geojson")
async def rhealpix2geojson_api(rhealpix: str):
    """Convert Rhealpix code to GeoJSON."""
    if not rhealpix:
        raise HTTPException(status_code=400, detail="rHEALPix ID is required")

    try:
        rhealpix_geojson = rhealpix2geojson(rhealpix)
        return rhealpix_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in rhealpix2geojson")

################
# ISEA4T
################
@serve.get("/api/latlon2isea4t")
async def latlon2isea4t_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..39] to OpenEAGGR ISEA4T ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range [0-39]
        if res < 0 or res > 39:
            raise HTTPException(status_code=400, detail="OpenEAGGR ISEA4T resolution must be in [0..39]")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        ieas4t_id = latlon2isea4t(lat, lon, res)
        return {"isea4t":ieas4t_id}
    
    except Exception as e:
        # logging.error(f"Error in latlon2isea4t: {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2isea4t")

@serve.get("/api/isea4t2geojson")
async def isea4t2geojson_api(isea4t: str):
    """Convert OpenEAGGR ISEA4T ID to GeoJSON."""
    if not isea4t:
        raise HTTPException(status_code=400, detail="OpenEAGGR ISEA4T ID is required")

    try:
        isea4t_geojson = isea4t2geojson(isea4t)
        return isea4t_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in isea4t2geojson")

################
# ISEA3H
################
@serve.get("/api/latlon2isea3h")
async def latlon2isea3h_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..40] to OpenEAGGR ISEA3H ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range [0-40]
        if res < 0 or res > 40:
            raise HTTPException(status_code=400, detail="OpenEAGGR ISEA3H resolution must be in [0..40]")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        isea3h = latlon2isea3h(lat, lon, res)
        return {"isea3h":isea3h}
    
    except Exception as e:
        # logging.error(f"Error in latlon2isea4t: {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2isea3h")

@serve.get("/api/isea3h2geojson")
async def isea3h2geojson_api(isea3h: str):
    """Convert OpenEAGGR ISEA3H ID to GeoJSON."""
    if not isea3h:
        raise HTTPException(status_code=400, detail="OpenEAGGR ISEA3H ID is required")

    try:
        isea3h_geojson = isea3h2geojson(isea3h)
        return isea3h_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in isea3h2geojson")

################
# EASE-DGGS
################
@serve.get("/api/latlon2ease")
async def latlon2ease_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..6] to EASE-DGGS ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range [0-6]
        if res < 0 or res > 6:
            raise HTTPException(status_code=400, detail="EASE-DGGS resolution must be in [0..6]")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        ease_id = latlon2ease(lat, lon, res)
        return {"ease":ease_id}
    
    except Exception as e:
        # logging.error(f"Error in latlon2isea4t: {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2ease")


@serve.get("/api/ease2geojson")
async def ease2geojson_api(ease: str):
    """Convert OpenEAGGR ISEA3H ID to GeoJSON."""
    if not ease:
        raise HTTPException(status_code=400, detail="EASE-DGGS ID is required")

    try:
        ease_geojson = ease2geojson(ease)
        return ease_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in ease2geojson")

################
# QTM
################
@serve.get("/api/latlon2qtm")
async def latlon2qtm_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [1..24] to QTM ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < 1 or res > 24:
            raise HTTPException(status_code=400, detail="QTM resolution must be in [1..24]")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        qtm_id = latlon2qtm(lat, lon, res)
        return {"qtm":qtm_id}
    
    except Exception as e:
        # logging.error(f"Error in latlon2isea4t: {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2qtm")

@serve.get("/api/qtm2geojson")
async def qtm2geojson_api(qtm: str):
    """Convert OpenEAGGR ISEA3H ID to GeoJSON."""
    if not qtm:
        raise HTTPException(status_code=400, detail="QTM ID is required")

    try:
        qtm_geojson = qtm2geojson(qtm)
        return qtm_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in qtm2geojson")

################
# OLC
################
@serve.get("/api/latlon2olc")
async def latlon2olc_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution in [2,4,6,8,10,11,12,13,14,15] to OLC (Plus Code)."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
         # Validate resolution in [2,4,6,8,10,11,12,13,14,15]
        if res not in [2,4,6,8,10,11,12,13,14,15]:
            raise HTTPException(status_code=400, detail="OLC resolution/ code length must be in [2,4,6,8,10,11,12,13,14,15].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        olc_id = latlon2olc(lat, lon, res)
        return {"olc": olc_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/olc2geojson")
async def olc2geojson_api(olc: str):
    """Convert OLC/ Google Plus Codes to GeoJSON."""
    if not olc:
        raise HTTPException(status_code=400, detail="OLC ID is required")
    try:
        olc_geojson = olc2geojson(olc)
        return olc_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# Geohash
################
@serve.get("/api/latlon2geohash")
async def latlon2geohash_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [1..30] to Geohash ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        if res < 1 or res > 30:
            raise HTTPException(status_code=400, detail="Geohash resolution must be in [1..30].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        geohash_id = latlon2geohash(lat, lon, res)
        return {"geohash": geohash_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/geohash2geojson")
async def geohash2geojson_api(geohash: str):
    """Convert Geohash ID to GeoJSON."""
    if not geohash:
        raise HTTPException(status_code=400, detail="Geohash ID is required")

    try:
        geohash_geojson = geohash2geojson(geohash)
        # return jsonify({'geohash2geojson': result}) 
        return geohash_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
@serve.get("/api/latlon2georef")
async def latlon2georef_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..10] to GEOREF ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        if res < 0 or res > 10:
            raise HTTPException(status_code=400, detail="GEOREF resolution must be in [0..10].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        georef_id = latlon2georef(lat, lon, res)
        return {"georef": georef_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/georef2geojson")
async def georef2geojson_api(georef: str):
    """Convert GEOREF ID to GeoJSON."""
    if not georef:
        raise HTTPException(status_code=400, detail="GEOREF ID is required")

    try:
        georef_geojson = georef2geojson(georef)
        # return jsonify({'georef2geojson': result}) 
        return georef_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# MGRS
################
@serve.get("/api/latlon2mgrs")
async def latlon2mgrs_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [0..5] to MGRS ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range (0-5)
        if res < 0 or res > 5:
            raise HTTPException(status_code=400, detail="MGRS resolution must be in [0..5].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        mgrs_id = latlon2mgrs(lat, lon, res)
        return {"mgrs": mgrs_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/mgrs2geojson")
async def mgrs2geojson_api(mgrs: str):
    """Convert MGRS ID to GeoJSON."""
    if not mgrs:
        raise HTTPException(status_code=400, detail="MGRS ID is required")

    try:
        mgrs_geojson = mgrs2geojson(mgrs)
        # return jsonify({'mgrs2geojson': result}) 
        return mgrs_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# Tilecode
################
@serve.get("/api/latlon2tilecode")
async def latlon2tilecode_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution/ zoom_level [0..25] to Tilecode."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < 0 or res > 25:
            raise HTTPException(status_code=400, detail="Tilecode resolution/ zoom level must be in [0..25].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")
    try:
        tilecode_id = latlon2tilecode(lat, lon, res)
        return {"tilecode": tilecode_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/tilecode2geojson")
async def tilecode2geojson_api(tilecode: str):
    """Convert a Tilecode ID to GeoJSON."""
    if not tilecode:
        raise HTTPException(status_code=400, detail="Tilecode ID is required")

    try:
        tilecode_geojson = tilecode2geojson(tilecode)
        # return jsonify({'tilecode2geojson': result}) 
        return tilecode_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# Quadkey
################
@serve.get("/api/latlon2quadkey")
async def latlon2quadkey_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution/ zoom_level [0..25] to quadkey."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < 0 or res > 25:
            raise HTTPException(status_code=400, detail="Quadkey resolution/ zoom level must be in [0..25].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")
    try:
        quadkey_id = latlon2quadkey(lat, lon, res)
        return {"quadkey": quadkey_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/quadkey2geojson")
async def quadkey2geojson_api(quadkey: str):
    """Convert a Quadkey ID to GeoJSON."""
    if not quadkey:
        raise HTTPException(status_code=400, detail="Quadkey ID is required")

    try:
        quadkey_geojson = quadkey2geojson(quadkey)
        # return jsonify({'quadkey2geojson': result}) 
        return quadkey_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# Maidenhead
################
@serve.get("/api/latlon2maidenhead")
async def latlon2maidenhead_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution [1..4] to Maidenhead ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        # Validate resolution range (1-4)
        if res < 1 or res > 4:
            raise HTTPException(status_code=400, detail="Maidenhead resolution must be in [1..4].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        maidenhead_id = latlon2maidenhead(lat, lon, res)
        return {"maidenhead": maidenhead_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/maidenhead2geojson")
async def maidenhead2geojson_api(maidenhead: str):
    """Convert Maidenhead ID to GeoJSON."""
    if not maidenhead:
        raise HTTPException(status_code=400, detail="Maidenhead ID is required")

    try:
        maidenhead_geojson = maidenhead2geojson(maidenhead)
        # return jsonify({'maidenhead2geojson': result}) 
        return maidenhead_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# GARS
################
@serve.get("/api/latlon2gars")
async def latlon2gars_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution ([1..4] (30, 15, 5, 1 minutes) to GARS ID."""
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        # Validate resolution range [1..4]
        if res < 1 or res > 4:
            raise HTTPException(status_code=400, detail="GARS resolution must be in [1..4] (30, 15, 5, 1 minutes).")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        gars_id = latlon2gars(lat, lon, res)
        return {"gars": gars_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/gars2geojson")
async def gars2geojson_api(gars: str):
    """Convert GARS ID to GeoJSON."""
    if not gars:
        raise HTTPException(status_code=400, detail="GARS ID is required")

    try:
        gars_geojson = gars2geojson(gars)
        # return jsonify({'georef2geojson': result}) 
        return gars_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(serve, host="0.0.0.0", port=5000)