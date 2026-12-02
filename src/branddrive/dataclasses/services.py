from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ._utils import omit_none


@dataclass
class ServiceCategoryCreate:
    """Fields used to create a service category."""

    name: str
    description: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "name": self.name,
            "description": self.description,
        })


@dataclass
class ServiceCategoryUpdate:
    """Optional fields used to update a service category."""

    name: Optional[str] = None
    description: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "name": self.name,
            "description": self.description,
        })


@dataclass
class ServiceCreate:
    """Fields used to create a service."""

    category_id: Optional[int] = None
    name: Optional[str] = None
    cost: Optional[int | float | str] = None
    description: Optional[str] = None
    service_image: Optional[str] = None
    currency: Optional[float] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "categoryId": self.category_id,
            "name": self.name,
            "cost": self.cost,
            "description": self.description,
            "serviceImage": self.service_image,
            "currency": self.currency,
        })


@dataclass
class UpdateServiceData:
    """Optional fields used to update a service."""

    name: Optional[str] = None
    service_image: Optional[str] = None
    cost: Optional[int | float | str] = None
    description: Optional[str] = None
    currency: Optional[float] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "name": self.name,
            "serviceImage": self.service_image,
            "cost": self.cost,
            "description": self.description,
            "currency": self.currency,
        })
