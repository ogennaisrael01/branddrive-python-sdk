from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Optional

from ._utils import omit_none

PaymentLinkSubscriptionDuration = Literal[
    "MONTHLY",
    "YEARLY",
    "HOURLY",
    "DAILY",
]


@dataclass
class PaymentLinkCategoryCreate:
    """Fields used to add a category to a payment link."""

    amount: int | float
    title: str
    description: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "amount": self.amount,
            "title": self.title,
            "description": self.description,
        })


@dataclass
class PaymentLinkCategoryData:
    """Category fields accepted in a payment link update."""

    amount: Optional[int | float] = None
    title: Optional[str] = None
    description: Optional[str] = None
    id: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "amount": self.amount,
            "title": self.title,
            "description": self.description,
            "id": self.id,
        })


@dataclass
class PaymentLinkCreate:
    """Fields used to create a payment link."""

    is_amount_fixed: bool
    description: str
    title: str
    payment_link_path: str
    categories: str
    redirect_url: Optional[str] = None
    bg_image: Optional[str] = None
    is_sub: Optional[bool] = None
    sub_duration: Optional[PaymentLinkSubscriptionDuration] = None
    sub_interval: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "isAmountFixed": self.is_amount_fixed,
            "description": self.description,
            "title": self.title,
            "paymentLinkPath": self.payment_link_path,
            "categories": self.categories,
            "redirectUrl": self.redirect_url,
            "bgImage": self.bg_image,
            "isSub": self.is_sub,
            "subDuration": self.sub_duration,
            "subInterval": self.sub_interval,
        })


@dataclass
class PaymentLinkUpdate:
    """Optional fields accepted when updating a payment link."""

    is_amount_fixed: Optional[bool] = None
    description: Optional[str] = None
    title: Optional[str] = None
    payment_link_path: Optional[str] = None
    redirect_url: Optional[str] = None
    bg_image: Optional[str] = None
    is_sub: Optional[bool] = None
    sub_duration: Optional[PaymentLinkSubscriptionDuration] = None
    sub_interval: Optional[int] = None
    categories: Optional[list[PaymentLinkCategoryData]] = None

    def to_dict(self) -> dict[str, Any]:
        categories = (
            [category.to_dict() for category in self.categories]
            if self.categories is not None
            else None
        )
        return omit_none({
            "isAmountFixed": self.is_amount_fixed,
            "description": self.description,
            "title": self.title,
            "paymentLinkPath": self.payment_link_path,
            "redirectUrl": self.redirect_url,
            "bgImage": self.bg_image,
            "isSub": self.is_sub,
            "subDuration": self.sub_duration,
            "subInterval": self.sub_interval,
            "categories": categories,
        })


@dataclass
class PaymentLinkPayData:
    """Customer and amount data for paying through a payment link."""

    payment_link_code: str
    amount: int | float
    customer_email: str
    first_name: str
    last_name: str
    phone_number: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "paymentLinkCode": self.payment_link_code,
            "amount": self.amount,
            "customerEmail": self.customer_email,
            "firstName": self.first_name,
            "lastName": self.last_name,
            "phoneNumber": self.phone_number,
        }
