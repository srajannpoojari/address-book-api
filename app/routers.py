"""API routers for address endpoints.

Defines endpoints for CRUD operations and a `/addresses/nearby` route that
returns addresses within a specified distance using the Haversine formula.
"""
from __future__ import annotations

from typing import List
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from starlette.status import HTTP_201_CREATED, HTTP_204_NO_CONTENT

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/addresses", tags=["addresses"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=schemas.AddressOut, status_code=HTTP_201_CREATED)
def create_address(addr: schemas.AddressCreate, db: Session = Depends(get_db)) -> schemas.AddressOut:
    """Create a new address record.

    Returns the created address with HTTP 201.
    """
    try:
        return crud.create_address(db, addr)
    except Exception:
        logger.exception("Failed to create address")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/", response_model=List[schemas.AddressOut])
def list_addresses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)) -> List[schemas.AddressOut]:
    """List all addresses with pagination support."""
    return crud.get_addresses(db, skip, limit)


@router.get("/{address_id}", response_model=schemas.AddressOut)
def read_address(address_id: int, db: Session = Depends(get_db)) -> schemas.AddressOut:
    """Get a single address by ID."""
    addr = crud.get_address(db, address_id)
    if not addr:
        raise HTTPException(status_code=404, detail="Address not found")
    return addr


@router.put("/{address_id}", response_model=schemas.AddressOut)
def update_address(address_id: int, addr_update: schemas.AddressUpdate, db: Session = Depends(get_db)) -> schemas.AddressOut:
    """Update an address by ID."""
    updated = crud.update_address(db, address_id, addr_update)
    if not updated:
        raise HTTPException(status_code=404, detail="Address not found")
    return updated


@router.delete("/{address_id}", status_code=HTTP_204_NO_CONTENT)
def delete_address(address_id: int, db: Session = Depends(get_db)) -> None:
    """Delete an address by ID."""
    ok = crud.delete_address(db, address_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Address not found")
    return None


@router.get("/nearby", response_model=List[schemas.AddressWithDistance])
def nearby(
    latitude: float = Query(..., description="Latitude of center point"),
    longitude: float = Query(..., description="Longitude of center point"),
    distance_in_km: float = Query(..., alias="distance_in_km", description="Distance in kilometers"),
    db: Session = Depends(get_db),
) -> List[schemas.AddressWithDistance]:
    """Return addresses within `distance_in_km` of (latitude, longitude).

    The response includes the computed `distance_km` for each address and is
    sorted by distance ascending. Uses Haversine formula for distance calculation.
    """
    if distance_in_km <= 0:
        raise HTTPException(status_code=400, detail="distance_in_km must be a positive number")
    try:
        results = crud.get_addresses_within_distance(db, latitude, longitude, distance_in_km)
        # Map to AddressWithDistance response models
        response = []
        for r in results:
            addr = r["address"]
            distance_km = r["distance_km"]
            response.append({
                "id": addr.id,
                "name": addr.name,
                "street": addr.street,
                "city": addr.city,
                "state": addr.state,
                "country": addr.country,
                "pincode": addr.pincode,
                "latitude": addr.latitude,
                "longitude": addr.longitude,
                "created_at": addr.created_at.isoformat() if getattr(addr, "created_at", None) else None,
                "distance_km": distance_km,
            })
        return response
    except HTTPException:
        raise
    except Exception:
        logger.exception("Failed during nearby lookup")
        raise HTTPException(status_code=500, detail="Internal server error")
