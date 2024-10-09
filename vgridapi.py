from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from vgrid.vcode.vcode import vcode2geojson, vcode2bbox, latlon2vcode
import vgrid.utils.geocode.olc as olc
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
async def latlon2vcode_api(latlonzoom: str = Query(...)):
    """Convert latitude, longitude, and zoom level to vcode."""
    try:
        lat, lon, zoom = map(float, latlonzoom.split(","))
        zoom = int(zoom)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonzoom=latitude,longitude,zoom")

    try:
        result = latlon2vcode(lat, lon, zoom)
        return {"vcode": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@serve.get("/api/latlon2olc")
async def latlon2olc_api(latlonlen: str = Query(...)):
    """Convert latitude, longitude, and code_len(10-15) to OLC (Plus Code)."""
    try:
        lat, lon, code_len = map(float, latlonlen.split(","))
        code_len = int(code_len)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use: latlonzoom=latitude,longitude,zoom")

    try:
        result = olc.encode(lat, lon, code_len)
        return {"olc": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(serve, host="0.0.0.0", port=5000)