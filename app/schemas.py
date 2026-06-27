"""Pydantic schemas for request validation and response models."""
from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class AddressBase(BaseModel):
    name: str = Field(..., example="John Doe")
    street: str = Field(..., example="123 Main St")
    city: str = Field(..., example="Springfield")
    state: Optional[str] = Field(None, example="IL")
    country: str = Field(..., example="USA")
    pincode: Optional[str] = Field(None, example="62704")
    latitude: float = Field(..., example=39.7817)
    longitude: float = Field(..., example=-89.6501)


class AddressCreate(AddressBase):
    """Schema for creating addresses."""


class AddressUpdate(BaseModel):
    """Schema for updating addresses (all fields optional)."""

    name: Optional[str] = None
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class AddressOut(AddressBase):
    id: int
    created_at: Optional[str]

    class Config:
        from_attributes = True


class AddressWithDistance(AddressOut):
    """Response model that includes computed distance in kilometers."""

    distance_km: float

    class Config:
        from_attributes = True
