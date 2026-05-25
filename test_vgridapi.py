"""
Pytest tests for vgridapi.

For each DGGS / DGGAL / DGGRID type defined in vgrid.utils.constants this test:
  1. Calls /api/latlon2<type> (or /api/latlon2dggal | /api/latlon2dggrid) using
     the type's ``default_res``.
  2. Takes the returned cell ID and calls /api/<type>2geojson
     (or /api/dggal2geojson | /api/dggrid2geojson) to verify a round-trip.

Run with:
    pytest -v test_vgridapi.py
"""

import pytest
from fastapi.testclient import TestClient

from vgridapi import serve
from vgrid.utils.constants import DGGS_TYPES, DGGAL_TYPES, DGGRID_TYPES

client = TestClient(serve)

# Default test point: Ho Chi Minh City (matches example in vgrid CLIs)
TEST_LAT = 10.775275567242561
TEST_LON = 106.70679737574993

# DIGIPIN only covers India (lat: 2.5-38.5, lon: 63.5-99.5) so it needs its
# own test point. New Delhi matches the example in latlon2digipin's docstring.
DIGIPIN_TEST_LAT = 28.6139
DIGIPIN_TEST_LON = 77.2090

# Per-type test coordinates: most types use the default HCMC point, but
# DIGIPIN must use coordinates inside India.
DGGS_TEST_COORDS = {
    "digipin": (DIGIPIN_TEST_LAT, DIGIPIN_TEST_LON),
}

EXPOSED_DGGS_TYPES = dict(DGGS_TYPES)


# ---------------------------------------------------------------------------
# Metadata endpoints
# ---------------------------------------------------------------------------

def test_dggal_types_endpoint():
    response = client.get("/api/dggal_types")
    assert response.status_code == 200
    assert set(response.json().keys()) == set(DGGAL_TYPES.keys())


def test_dggrid_types_endpoint():
    response = client.get("/api/dggrid_types")
    assert response.status_code == 200
    assert set(response.json().keys()) == set(DGGRID_TYPES.keys())


# ---------------------------------------------------------------------------
# DGGS_TYPES: per-type endpoints
# (h3, s2, a5, rhealpix, isea4t, isea3h, ease, qtm, olc, geohash, georef,
#  mgrs, tilecode, quadkey, maidenhead, gars)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("dggs_type", sorted(EXPOSED_DGGS_TYPES.keys()))
def test_dggs_roundtrip(dggs_type):
    res = EXPOSED_DGGS_TYPES[dggs_type]["default_res"]
    lat, lon = DGGS_TEST_COORDS.get(dggs_type, (TEST_LAT, TEST_LON))

    # 1. lat/lon -> cell ID
    r1 = client.get(
        f"/api/latlon2{dggs_type}",
        params={"latlonres": f"{lat},{lon},{res}"},
    )
    assert r1.status_code == 200, f"latlon2{dggs_type} failed: {r1.text}"
    data = r1.json()
    assert dggs_type in data, f"Response missing '{dggs_type}' key: {data}"
    dggs_id = data[dggs_type]
    assert dggs_id, f"Empty {dggs_type} id returned"

    # 2. cell ID -> GeoJSON
    r2 = client.get(
        f"/api/{dggs_type}2geojson",
        params={dggs_type: str(dggs_id)},
    )
    assert r2.status_code == 200, f"{dggs_type}2geojson failed: {r2.text}"
    geojson = r2.json()
    assert isinstance(geojson, dict)
    assert "type" in geojson, f"Response is not GeoJSON-like: {geojson}"


# ---------------------------------------------------------------------------
# DGGAL_TYPES: shared endpoints, parameterized by dggs_type
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("dggs_type", sorted(DGGAL_TYPES.keys()))
def test_dggal_roundtrip(dggs_type):
    res = DGGAL_TYPES[dggs_type]["default_res"]

    r1 = client.get(
        "/api/latlon2dggal",
        params={
            "dggs_type": dggs_type,
            "latlonres": f"{TEST_LAT},{TEST_LON},{res}",
        },
    )
    assert r1.status_code == 200, f"latlon2dggal[{dggs_type}] failed: {r1.text}"
    data = r1.json()
    assert "dggal" in data, f"Response missing 'dggal' key: {data}"
    zone_id = data["dggal"]
    assert zone_id, f"Empty zone id for {dggs_type}"

    r2 = client.get(
        "/api/dggal2geojson",
        params={"dggs_type": dggs_type, "dggal": zone_id},
    )
    assert r2.status_code == 200, f"dggal2geojson[{dggs_type}] failed: {r2.text}"
    geojson = r2.json()
    assert geojson.get("type") == "FeatureCollection", f"Bad GeoJSON: {geojson}"


@pytest.mark.parametrize("dggs_type", sorted(DGGAL_TYPES.keys()))
def test_dggal_typed_roundtrip(dggs_type):
    """Per-type DGGAL endpoints: /api/latlon2dggal_<type> + /api/dggal_<type>2geojson."""
    res = DGGAL_TYPES[dggs_type]["default_res"]
    result_key = f"dggal_{dggs_type}"

    r1 = client.get(
        f"/api/latlon2dggal_{dggs_type}",
        params={"latlonres": f"{TEST_LAT},{TEST_LON},{res}"},
    )
    assert r1.status_code == 200, f"latlon2dggal_{dggs_type} failed: {r1.text}"
    data = r1.json()
    assert result_key in data, f"Response missing '{result_key}' key: {data}"
    zone_id = data[result_key]
    assert zone_id, f"Empty zone id for {dggs_type}"

    r2 = client.get(
        f"/api/dggal_{dggs_type}2geojson",
        params={"dggal": zone_id},
    )
    assert r2.status_code == 200, f"dggal_{dggs_type}2geojson failed: {r2.text}"
    geojson = r2.json()
    assert geojson.get("type") == "FeatureCollection", f"Bad GeoJSON: {geojson}"


# ---------------------------------------------------------------------------
# DGGRID_TYPES: shared endpoints, parameterized by dggs_type
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("dggs_type", sorted(DGGRID_TYPES.keys()))
def test_dggrid_roundtrip(dggs_type):
    res = DGGRID_TYPES[dggs_type]["default_res"]

    r1 = client.get(
        "/api/latlon2dggrid",
        params={
            "dggs_type": dggs_type,
            "latlonres": f"{TEST_LAT},{TEST_LON},{res}",
        },
    )
    assert r1.status_code == 200, f"latlon2dggrid[{dggs_type}] failed: {r1.text}"
    data = r1.json()
    assert "dggrid" in data, f"Response missing 'dggrid' key: {data}"
    cell_id = data["dggrid"]
    assert cell_id, f"Empty cell id for {dggs_type}"

    r2 = client.get(
        "/api/dggrid2geojson",
        params={
            "dggs_type": dggs_type,
            "dggrid": cell_id,
            "res": res,
        },
    )
    assert r2.status_code == 200, f"dggrid2geojson[{dggs_type}] failed: {r2.text}"
    geojson = r2.json()
    assert geojson.get("type") == "FeatureCollection", f"Bad GeoJSON: {geojson}"


@pytest.mark.parametrize("dggs_type", sorted(DGGRID_TYPES.keys()))
def test_dggrid_typed_roundtrip(dggs_type):
    """Per-type DGGRID endpoints: /api/latlon2dggrid_<type> + /api/dggrid_<type>2geojson."""
    res = DGGRID_TYPES[dggs_type]["default_res"]
    dggs_type_lower = dggs_type.lower()
    result_key = f"dggrid_{dggs_type_lower}"

    r1 = client.get(
        f"/api/latlon2dggrid_{dggs_type_lower}",
        params={"latlonres": f"{TEST_LAT},{TEST_LON},{res}"},
    )
    assert r1.status_code == 200, f"latlon2dggrid_{dggs_type_lower} failed: {r1.text}"
    data = r1.json()
    assert result_key in data, f"Response missing '{result_key}' key: {data}"
    cell_id = data[result_key]
    assert cell_id, f"Empty cell id for {dggs_type}"

    r2 = client.get(
        f"/api/dggrid_{dggs_type_lower}2geojson",
        params={"dggrid": cell_id, "res": res},
    )
    assert r2.status_code == 200, f"dggrid_{dggs_type_lower}2geojson failed: {r2.text}"
    geojson = r2.json()
    assert geojson.get("type") == "FeatureCollection", f"Bad GeoJSON: {geojson}"
