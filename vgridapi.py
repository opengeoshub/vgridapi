from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from vgrid.conversion.dggs2geo.h32geo  import h32geojson
from vgrid.conversion.dggs2geo.s22geo import s22geojson
from vgrid.conversion.dggs2geo.a52geo import a52geojson
from vgrid.conversion.dggs2geo.rhealpix2geo import rhealpix2geojson
from vgrid.conversion.dggs2geo.dggal2geo import dggal2geojson
from vgrid.conversion.dggs2geo.dggrid2geo import dggrid2geojson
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
from vgrid.conversion.dggs2geo.digipin2geo import digipin2geojson
from vgrid.conversion.latlon2dggs import *
from vgrid.utils.constants import DGGS_TYPES, DGGAL_TYPES, DGGRID_TYPES
from vgrid.utils.io import create_dggrid_instance

import logging
import os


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
    """Convert latitude, longitude, resolution to H3 ID."""
    min_res, max_res = DGGS_TYPES["h3"]["min_res"], DGGS_TYPES["h3"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)

        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"H3 resolution must be in [{min_res}..{max_res}]")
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
        h3_geojson = h32geojson(h3, fix_antimeridian="shift")
        return h3_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# S2
################        
@serve.get("/api/latlon2s2")
async def latlon2s2_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution to S2 Token."""
    min_res, max_res = DGGS_TYPES["s2"]["min_res"], DGGS_TYPES["s2"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"S2 resolution must be in [{min_res}..{max_res}]")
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
        s2_geojson = s22geojson(s2, fix_antimeridian="shift")
        return s2_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

################
# A5
################
@serve.get("/api/latlon2a5")
async def latlon2a5_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution to A5 Hex."""
    min_res, max_res = DGGS_TYPES["a5"]["min_res"], DGGS_TYPES["a5"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"A5 resolution must be in [{min_res}..{max_res}]")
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
    """Convert latitude, longitude, resolution to rHEALPix ID."""
    min_res, max_res = DGGS_TYPES["rhealpix"]["min_res"], DGGS_TYPES["rhealpix"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"rHEALPix resolution must be in [{min_res}..{max_res}]")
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
# DGGAL
################
@serve.get("/api/dggal_types")
async def dggal_types_api():
    """List supported DGGAL DGGS types and their resolution ranges."""
    return DGGAL_TYPES


@serve.get("/api/latlon2dggal")
async def latlon2dggal_api(
    dggs_type: str = Query(..., description="DGGAL DGGS type (e.g., gnosis, isea3h, isea4r, isea9r, isea7h, ivea3h, rtea3h, healpix, rhealpix, etc.)"),
    latlonres: str = Query(..., description="latitude,longitude,resolution"),
):
    """Convert latitude, longitude, resolution to DGGAL ZoneID for a given DGGAL type."""
    dggs_type = dggs_type.lower()
    if dggs_type not in DGGAL_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid DGGAL type '{dggs_type}'. Must be one of: {list(DGGAL_TYPES.keys())}",
        )

    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        min_res = DGGAL_TYPES[dggs_type]["min_res"]
        max_res = DGGAL_TYPES[dggs_type]["max_res"]
        if res < min_res or res > max_res:
            raise HTTPException(
                status_code=400,
                detail=f"DGGAL {dggs_type} resolution must be in [{min_res}..{max_res}]",
            )
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid format. Use: latlonres=latitude,longitude,resolution",
        )

    try:
        dggal_id = latlon2dggal(dggs_type, lat, lon, res)
        return {"dggs_type": dggs_type, "dggal": dggal_id}
    except Exception as e:
        logging.error(f"Error in latlon2dggal ({dggs_type}): {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2dggal")


@serve.get("/api/dggal2geojson")
async def dggal2geojson_api(
    dggs_type: str = Query(..., description="DGGAL DGGS type (e.g., gnosis, isea3h, isea4r, isea9r, isea7h, ivea3h, rtea3h, healpix, rhealpix, etc.)"),
    dggal: str = Query(..., description="DGGAL ZoneID, e.g., A4-0-A"),
):
    """Convert DGGAL ZoneID to GeoJSON for a given DGGAL type."""
    dggs_type = dggs_type.lower()
    if dggs_type not in DGGAL_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid DGGAL type '{dggs_type}'. Must be one of: {list(DGGAL_TYPES.keys())}",
        )
    if not dggal:
        raise HTTPException(status_code=400, detail="DGGAL ZoneID is required")

    try:
        dggal_geojson = dggal2geojson(dggs_type, dggal)
        return dggal_geojson
    except Exception as e:
        logging.error(f"Error in dggal2geojson ({dggs_type}): {str(e)}")
        raise HTTPException(status_code=500, detail="Error in dggal2geojson")


# ---- Per-DGGAL-type endpoints --------------------------------------------------
# For each entry in DGGAL_TYPES, dynamically register:
#   GET /api/latlon2dggal_<dggs_type>?latlonres=lat,lon,res
#   GET /api/dggal_<dggs_type>2geojson?dggal=<ZoneID>
def _register_dggal_endpoints(dggs_type: str) -> None:
    cfg = DGGAL_TYPES[dggs_type]
    min_res = cfg["min_res"]
    max_res = cfg["max_res"]
    result_key = f"dggal_{dggs_type}"

    @serve.get(f"/api/latlon2dggal_{dggs_type}")
    async def latlon2dggal_typed_api(latlonres: str = Query(...)):
        """Convert latitude, longitude, resolution to DGGAL ZoneID."""
        try:
            lat, lon, res = map(float, latlonres.split(","))
            res = int(res)
            if res < min_res or res > max_res:
                raise HTTPException(
                    status_code=400,
                    detail=f"DGGAL {dggs_type} resolution must be in [{min_res}..{max_res}]",
                )
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid format. Use: latlonres=latitude,longitude,resolution",
            )

        try:
            dggal_id = latlon2dggal(dggs_type, lat, lon, res)
            return {result_key: dggal_id}
        except Exception as e:
            logging.error(f"Error in latlon2dggal_{dggs_type}: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error in latlon2dggal_{dggs_type}"
            )

    latlon2dggal_typed_api.__name__ = f"latlon2dggal_{dggs_type}_api"

    @serve.get(f"/api/dggal_{dggs_type}2geojson")
    async def dggal_typed_to_geojson_api(dggal: str = Query(..., description="DGGAL ZoneID")):
        """Convert DGGAL ZoneID to GeoJSON."""
        if not dggal:
            raise HTTPException(status_code=400, detail="DGGAL ZoneID is required")
        try:
            return dggal2geojson(dggs_type, dggal)
        except Exception as e:
            logging.error(f"Error in dggal_{dggs_type}2geojson: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error in dggal_{dggs_type}2geojson"
            )

    dggal_typed_to_geojson_api.__name__ = f"dggal_{dggs_type}2geojson_api"


for _dggal_type in DGGAL_TYPES:
    _register_dggal_endpoints(_dggal_type)


################
# DGGRID
################
_dggrid_instance = None


def _get_dggrid_instance():
    """Lazily create and cache a single DGGRID instance for the API process."""
    global _dggrid_instance
    if _dggrid_instance is None:
        _dggrid_instance = create_dggrid_instance()
    return _dggrid_instance


_DGGRID_CACHE_EXCLUDE = {"requirements.txt", "requirements-test.txt"}


def _is_dggrid_cache_artifact(name: str) -> bool:
    """True for DGGRID run leftovers (not the portable executable or project files)."""
    low = name.lower()
    if low in _DGGRID_CACHE_EXCLUDE:
        return False
    return low.endswith(".txt") or low.startswith("meta") or low.startswith("temp")


def _clear_dggrid_temp_files() -> None:
    """Delete DGGRID metafile/temp/log leftovers from the instance's working directory."""
    try:
        instance = _dggrid_instance
        folder = getattr(instance, "working_dir", ".") if instance is not None else "."
        folder = os.path.abspath(folder)
    except Exception:
        return

    if not os.path.isdir(folder):
        return

    try:
        names = os.listdir(folder)
    except OSError:
        return

    for name in names:
        if not _is_dggrid_cache_artifact(name):
            continue
        path = os.path.join(folder, name)
        try:
            if os.path.isfile(path) or os.path.islink(path):
                os.remove(path)
        except OSError:
            continue


@serve.get("/api/dggrid_types")
async def dggrid_types_api():
    """List supported DGGRID DGGS types and their resolution ranges."""
    return DGGRID_TYPES


@serve.get("/api/latlon2dggrid")
async def latlon2dggrid_api(
    dggs_type: str = Query(..., description="DGGRID DGGS type (e.g., ISEA7H, ISEA4T, ISEA3H, IGEO7, PLANETRISK, etc.)"),
    latlonres: str = Query(..., description="latitude,longitude,resolution"),
    output_address_type: str = Query("SEQNUM", description="Output address type (SEQNUM, Q2DI, Q2DD, PROJTRI, PLANE, VERTEX2DD, GEO, HIERNDX)"),
):
    """Convert latitude, longitude, resolution to a DGGRID cell ID for a given DGGRID type."""
    dggs_type_upper = dggs_type.upper()
    if dggs_type_upper not in DGGRID_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid DGGRID type '{dggs_type}'. Must be one of: {list(DGGRID_TYPES.keys())}",
        )

    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        min_res = DGGRID_TYPES[dggs_type_upper]["min_res"]
        max_res = DGGRID_TYPES[dggs_type_upper]["max_res"]
        if res < min_res or res > max_res:
            raise HTTPException(
                status_code=400,
                detail=f"DGGRID {dggs_type_upper} resolution must be in [{min_res}..{max_res}]",
            )
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid format. Use: latlonres=latitude,longitude,resolution",
        )

    try:
        dggrid_instance = _get_dggrid_instance()
        dggrid_id = latlon2dggrid(
            dggrid_instance, dggs_type_upper, lat, lon, res, output_address_type
        )
        return {
            "dggs_type": dggs_type_upper,
            "dggrid": str(dggrid_id),
        }
    except Exception as e:
        logging.error(f"Error in latlon2dggrid ({dggs_type_upper}): {str(e)}")
        raise HTTPException(status_code=500, detail="Error in latlon2dggrid")
    # finally:
    #     _clear_dggrid_temp_files()


@serve.get("/api/dggrid2geojson")
async def dggrid2geojson_api(
    dggs_type: str = Query(..., description="DGGRID DGGS type (e.g., ISEA7H, ISEA4T, ISEA3H, IGEO7, PLANETRISK, etc.)"),
    dggrid: str = Query(..., description="DGGRID cell ID, e.g., 783229476878"),
    res: int = Query(..., description="Resolution of the DGGRID cell ID"),
    input_address_type: str = Query("SEQNUM", description="Input address type (SEQNUM, Q2DI, Q2DD, PROJTRI, PLANE, VERTEX2DD, GEO, HIERNDX)"),
):
    """Convert a DGGRID cell ID to GeoJSON for a given DGGRID type and resolution."""
    dggs_type_upper = dggs_type.upper()
    if dggs_type_upper not in DGGRID_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid DGGRID type '{dggs_type}'. Must be one of: {list(DGGRID_TYPES.keys())}",
        )
    if not dggrid:
        raise HTTPException(status_code=400, detail="DGGRID cell ID is required")

    min_res = DGGRID_TYPES[dggs_type_upper]["min_res"]
    max_res = DGGRID_TYPES[dggs_type_upper]["max_res"]
    if res < min_res or res > max_res:
        raise HTTPException(
            status_code=400,
            detail=f"DGGRID {dggs_type_upper} resolution must be in [{min_res}..{max_res}]",
        )

    try:
        dggrid_instance = _get_dggrid_instance()
        dggrid_geojson = dggrid2geojson(
            dggrid_instance,
            dggs_type_upper,
            dggrid,
            res,
            input_address_type=input_address_type,
        )
        return dggrid_geojson
    except Exception as e:
        logging.error(f"Error in dggrid2geojson ({dggs_type_upper}): {str(e)}")
        raise HTTPException(status_code=500, detail="Error in dggrid2geojson")
    # finally:
    #     _clear_dggrid_temp_files()


# ---- Per-DGGRID-type endpoints -------------------------------------------------
# For each entry in DGGRID_TYPES, dynamically register:
#   GET /api/latlon2dggrid_<dggs_type>?latlonres=lat,lon,res[&output_address_type=SEQNUM]
#   GET /api/dggrid_<dggs_type>2geojson?dggrid=<cellId>&res=<resolution>[&input_address_type=SEQNUM]
# The <dggs_type> in the URL is lowercase; DGGRID type keys themselves are upper.
def _register_dggrid_endpoints(dggs_type: str) -> None:
    cfg = DGGRID_TYPES[dggs_type]
    min_res = cfg["min_res"]
    max_res = cfg["max_res"]
    dggs_type_lower = dggs_type.lower()
    result_key = f"dggrid_{dggs_type_lower}"

    @serve.get(f"/api/latlon2dggrid_{dggs_type_lower}")
    async def latlon2dggrid_typed_api(
        latlonres: str = Query(...),
        output_address_type: str = Query("SEQNUM", description="Output address type (SEQNUM, Q2DI, Q2DD, PROJTRI, PLANE, VERTEX2DD, GEO, HIERNDX)"),
    ):
        """Convert latitude, longitude, resolution to DGGRID cell ID."""
        try:
            lat, lon, res = map(float, latlonres.split(","))
            res = int(res)
            if res < min_res or res > max_res:
                raise HTTPException(
                    status_code=400,
                    detail=f"DGGRID {dggs_type} resolution must be in [{min_res}..{max_res}]",
                )
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid format. Use: latlonres=latitude,longitude,resolution",
            )

        try:
            dggrid_instance = _get_dggrid_instance()
            dggrid_id = latlon2dggrid(
                dggrid_instance, dggs_type, lat, lon, res, output_address_type
            )
            return {result_key: str(dggrid_id)}
        except Exception as e:
            logging.error(f"Error in latlon2dggrid_{dggs_type_lower}: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error in latlon2dggrid_{dggs_type_lower}"
            )
        finally:
            _clear_dggrid_temp_files()

    latlon2dggrid_typed_api.__name__ = f"latlon2dggrid_{dggs_type_lower}_api"

    @serve.get(f"/api/dggrid_{dggs_type_lower}2geojson")
    async def dggrid_typed_to_geojson_api(
        dggrid: str = Query(..., description="DGGRID cell ID"),
        res: int = Query(..., description="Resolution of the DGGRID cell ID"),
        input_address_type: str = Query("SEQNUM", description="Input address type (SEQNUM, Q2DI, Q2DD, PROJTRI, PLANE, VERTEX2DD, GEO, HIERNDX)"),
    ):
        """Convert DGGRID cell ID to GeoJSON."""
        if not dggrid:
            raise HTTPException(status_code=400, detail="DGGRID cell ID is required")
        if res < min_res or res > max_res:
            raise HTTPException(
                status_code=400,
                detail=f"DGGRID {dggs_type} resolution must be in [{min_res}..{max_res}]",
            )

        try:
            dggrid_instance = _get_dggrid_instance()
            return dggrid2geojson(
                dggrid_instance,
                dggs_type,
                dggrid,
                res,
                input_address_type=input_address_type,
            )
        except Exception as e:
            logging.error(f"Error in dggrid_{dggs_type_lower}2geojson: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error in dggrid_{dggs_type_lower}2geojson"
            )
        finally:
            _clear_dggrid_temp_files()

    dggrid_typed_to_geojson_api.__name__ = f"dggrid_{dggs_type_lower}2geojson_api"


for _dggrid_type in DGGRID_TYPES:
    _register_dggrid_endpoints(_dggrid_type)


################
# ISEA4T
################
@serve.get("/api/latlon2isea4t")
async def latlon2isea4t_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution to OpenEAGGR ISEA4T ID."""
    min_res, max_res = DGGS_TYPES["isea4t"]["min_res"], DGGS_TYPES["isea4t"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"OpenEAGGR ISEA4T resolution must be in [{min_res}..{max_res}]")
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
        isea4t_geojson = isea4t2geojson(isea4t, fix_antimeridian="shift")
        return isea4t_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in isea4t2geojson")

################
# ISEA3H
################
@serve.get("/api/latlon2isea3h")
async def latlon2isea3h_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution to OpenEAGGR ISEA3H ID."""
    min_res, max_res = DGGS_TYPES["isea3h"]["min_res"], DGGS_TYPES["isea3h"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"OpenEAGGR ISEA3H resolution must be in [{min_res}..{max_res}]")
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
        isea3h_geojson = isea3h2geojson(isea3h, fix_antimeridian="shift")
        return isea3h_geojson
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error in isea3h2geojson")

################
# EASE-DGGS
################
@serve.get("/api/latlon2ease")
async def latlon2ease_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution to EASE-DGGS ID."""
    min_res, max_res = DGGS_TYPES["ease"]["min_res"], DGGS_TYPES["ease"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"EASE-DGGS resolution must be in [{min_res}..{max_res}]")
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
    """Convert latitude, longitude, resolution to QTM ID."""
    min_res, max_res = DGGS_TYPES["qtm"]["min_res"], DGGS_TYPES["qtm"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"QTM resolution must be in [{min_res}..{max_res}]")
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
    """Convert latitude, longitude, resolution to OLC (Plus Code)."""
    olc_valid_res = [2, 4, 6, 8, 10, 11, 12, 13, 14, 15]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res not in olc_valid_res:
            raise HTTPException(status_code=400, detail=f"OLC resolution/code length must be in {olc_valid_res}.")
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
    """Convert latitude, longitude, resolution to Geohash ID."""
    min_res, max_res = DGGS_TYPES["geohash"]["min_res"], DGGS_TYPES["geohash"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"Geohash resolution must be in [{min_res}..{max_res}].")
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
    """Convert latitude, longitude, resolution to GEOREF ID."""
    min_res, max_res = DGGS_TYPES["georef"]["min_res"], DGGS_TYPES["georef"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"GEOREF resolution must be in [{min_res}..{max_res}].")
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
    """Convert latitude, longitude, resolution to MGRS ID."""
    min_res, max_res = DGGS_TYPES["mgrs"]["min_res"], DGGS_TYPES["mgrs"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"MGRS resolution must be in [{min_res}..{max_res}].")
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
    """Convert latitude, longitude, resolution/zoom_level to Tilecode."""
    min_res, max_res = DGGS_TYPES["tilecode"]["min_res"], DGGS_TYPES["tilecode"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"Tilecode resolution/zoom level must be in [{min_res}..{max_res}].")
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
    """Convert latitude, longitude, resolution/zoom_level to Quadkey."""
    min_res, max_res = DGGS_TYPES["quadkey"]["min_res"], DGGS_TYPES["quadkey"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"Quadkey resolution/zoom level must be in [{min_res}..{max_res}].")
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
    """Convert latitude, longitude, resolution to Maidenhead ID."""
    min_res, max_res = DGGS_TYPES["maidenhead"]["min_res"], DGGS_TYPES["maidenhead"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"Maidenhead resolution must be in [{min_res}..{max_res}].")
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
    """Convert latitude, longitude, resolution (30, 15, 5, 1 minutes) to GARS ID."""
    min_res, max_res = DGGS_TYPES["gars"]["min_res"], DGGS_TYPES["gars"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"GARS resolution must be in [{min_res}..{max_res}] (30, 15, 5, 1 minutes).")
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


################
# DIGIPIN (India only: lat in [2.5, 38.5], lon in [63.5, 99.5])
################
@serve.get("/api/latlon2digipin")
async def latlon2digipin_api(latlonres: str = Query(...)):
    """Convert latitude, longitude, resolution to DIGIPIN code (India only)."""
    min_res, max_res = DGGS_TYPES["digipin"]["min_res"], DGGS_TYPES["digipin"]["max_res"]
    try:
        lat, lon, res = map(float, latlonres.split(","))
        res = int(res)
        if res < min_res or res > max_res:
            raise HTTPException(status_code=400, detail=f"DIGIPIN resolution must be in [{min_res}..{max_res}].")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonres=latitude,longitude,resolution")

    try:
        digipin_id = latlon2digipin(lat, lon, res)
        # latlon_to_digipin returns the string 'Out of Bound' for coords
        # outside the India bounds rather than raising.
        if isinstance(digipin_id, str) and digipin_id.lower().startswith("out of bound"):
            raise HTTPException(
                status_code=400,
                detail="Coordinates out of DIGIPIN bounds (lat: 2.5-38.5, lon: 63.5-99.5).",
            )
        return {"digipin": digipin_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@serve.get("/api/digipin2geojson")
async def digipin2geojson_api(digipin: str):
    """Convert DIGIPIN code to GeoJSON."""
    if not digipin:
        raise HTTPException(status_code=400, detail="DIGIPIN code is required")
    try:
        return digipin2geojson(digipin)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(serve, host="0.0.0.0", port=5000)