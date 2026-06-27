"""SQLAlchemy models for the Address Book application.

The `Address` model stores basic address fields and coordinates.
"""
from __future__ import annotations

from sqlalchemy import Column, Integer, String, Float, DateTime, func
from app.database import Base


class Address(Base):
    """Represents a postal address record with latitude/longitude."""

    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False)
    street = Column(String(256), nullable=False)
    city = Column(String(128), nullable=False)
    state = Column(String(128), nullable=True)
    country = Column(String(128), nullable=False)
    pincode = Column(String(32), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:  # pragma: no cover - simple repr
        return f"<Address id={self.id} name={self.name} city={self.city}>"
