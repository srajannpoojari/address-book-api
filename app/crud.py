"""CRUD helpers using SQLAlchemy ORM and utilities.

This module contains functions for creating, reading, updating and deleting
`Address` records and a helper to find addresses within a given distance.
All operations accept a SQLAlchemy `Session` instance provided via dependency
injection in FastAPI endpoints.
"""
from __future__ import annotations

from typing import List, Optional
import logging
from sqlalchemy.orm import Session

from app import models, schemas, utils

logger = logging.getLogger(__name__)


def create_address(db: Session, addr: schemas.AddressCreate) -> models.Address:
    """Create and persist a new Address record."""
    db_addr = models.Address(**addr.dict())
    db.add(db_addr)
    db.commit()
    db.refresh(db_addr)
    logger.info("Created address id=%s name=%s", db_addr.id, db_addr.name)
    return db_addr


def get_address(db: Session, address_id: int) -> Optional[models.Address]:
    return db.query(models.Address).filter(models.Address.id == address_id).first()


def get_addresses(db: Session, skip: int = 0, limit: int = 100) -> List[models.Address]:
    return db.query(models.Address).offset(skip).limit(limit).all()


def update_address(db: Session, address_id: int, addr_update: schemas.AddressUpdate) -> Optional[models.Address]:
    db_addr = get_address(db, address_id)
    if not db_addr:
        return None
    for field, value in addr_update.dict(exclude_unset=True).items():
        setattr(db_addr, field, value)
    db.add(db_addr)
    db.commit()
    db.refresh(db_addr)
    logger.info("Updated address id=%s", db_addr.id)
    return db_addr


def delete_address(db: Session, address_id: int) -> bool:
    db_addr = get_address(db, address_id)
    if not db_addr:
        return False
    db.delete(db_addr)
    db.commit()
    logger.info("Deleted address id=%s", address_id)
    return True


def get_addresses_within_distance(db: Session, latitude: float, longitude: float, distance_km: float) -> List[dict]:
    """Return addresses within `distance_km` kilometers of given lat/lon.

    Returns a list of dicts containing the `address` and computed `distance_km`.
    We perform distance computation in Python using the Haversine formula.
    This is acceptable for small datasets. For large datasets an indexed spatial
    database should be used instead.
    """
    results: List[dict] = []
    all_addresses = db.query(models.Address).all()
    for addr in all_addresses:
        try:
            d = utils.haversine(latitude, longitude, addr.latitude, addr.longitude)
            if d <= distance_km:
                results.append({"address": addr, "distance_km": d})
        except Exception:
            logger.exception("Failed computing distance for address id=%s", getattr(addr, "id", None))
    # Sort by distance ascending
    results.sort(key=lambda x: x["distance_km"])  # type: ignore
    logger.info("Found %s addresses within %.2f km of (%s,%s)", len(results), distance_km, latitude, longitude)
    return results
