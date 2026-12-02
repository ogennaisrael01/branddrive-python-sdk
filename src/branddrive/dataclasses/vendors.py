from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ._utils import omit_none


@dataclass
class VendorData:
    """Fields used to create a vendor."""

    first_name: str
    last_name: str
    email: str
    phone: str
    branch_id: int
    company_name: Optional[str] = None
    address: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "firstname": self.first_name,
            "lastname": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "branchId": self.branch_id,
            "company": self.company_name,
            "address": self.address,
        })


@dataclass
class UpdateVendorData:
    """Optional fields accepted when updating a vendor."""

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    branch_id: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "firstname": self.first_name,
            "lastname": self.last_name,
            "phone": self.phone,
            "branchId": self.branch_id,
        })
