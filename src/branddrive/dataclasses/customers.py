from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ._utils import omit_none


@dataclass
class CustomerData:
    """Fields used to create a customer."""

    first_name: str
    branch_id: int
    birth_day: int
    birth_month: int
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    country_code: Optional[str] = None
    state_code: Optional[str] = None
    city_id: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "firstname": self.first_name,
            "lastname": self.last_name,
            "company": self.company_name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "countryCode": self.country_code,
            "stateCode": self.state_code,
            "cityId": self.city_id,
            "branchId": self.branch_id,
            "birthDay": self.birth_day,
            "birthMonth": self.birth_month,
        })


@dataclass
class UpdateCustomerData:
    """Fields used to update a customer's record."""

    firstname: Optional[str] = None
    lastname: Optional[str] = None
    birth_day: Optional[int] = None
    birth_month: Optional[int] = None
    company_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "firstname": self.firstname,
            "lastname": self.lastname,
            "birthDay": self.birth_day,
            "birthMonth": self.birth_month,
            "email": self.email,
            "company": self.company_name,
            "phoneNumber": self.phone,
            "address": self.address,
        })
