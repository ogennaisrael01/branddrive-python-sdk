from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Literal, Optional

from ._utils import omit_none

PurchaseOrderPaymentMethod = Literal[
    "BANK TRANSFER",
    "CARD PAYMENT",
    "CHEQUE",
    "USSD",
    "CASH PAYMENT",
]


def _iso_date(value: Optional[date]) -> Optional[str]:
    if isinstance(value, datetime):
        raise TypeError("date fields must use datetime.date, not datetime.datetime")
    if value is not None and not isinstance(value, date):
        raise TypeError("date fields must be datetime.date instances")
    return value.isoformat() if value is not None else None


@dataclass
class PurchaseOrderProduct:
    """A product procurement included when creating a purchase order."""

    product_id: int
    add_stock: int
    price: int | float

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "productId": self.product_id,
            "addStock": self.add_stock,
            "price": self.price,
        })


@dataclass
class PurchaseOrderCreate:
    """Fields used to create a purchase order."""

    branch_id: int
    vendor_id: int
    payment_methods: PurchaseOrderPaymentMethod
    procurements: list[PurchaseOrderProduct]
    title: str
    note: str
    description: str
    po_number: int
    discount: int
    due_date: date
    purchase_date: date

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "branchId": self.branch_id,
            "vendorId": self.vendor_id,
            "paymentMethods": self.payment_methods,
            "procurements": [
                procurement.to_dict() for procurement in self.procurements
            ],
            "title": self.title,
            "note": self.note,
            "description": self.description,
            "PONumber": self.po_number,
            "discount": self.discount,
            "dueDate": _iso_date(self.due_date),
            "purchaseDate": _iso_date(self.purchase_date),
        })


@dataclass
class PurchaseOrderUpdate:
    """Optional fields accepted when updating a purchase order."""

    branch_id: Optional[int] = None
    vendor_id: Optional[int] = None
    payment_methods: Optional[PurchaseOrderPaymentMethod] = None
    title: Optional[str] = None
    note: Optional[str] = None
    description: Optional[str] = None
    po_number: Optional[int] = None
    discount: Optional[int] = None
    due_date: Optional[date] = None
    purchase_date: Optional[date] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "branchId": self.branch_id,
            "vendorId": self.vendor_id,
            "paymentMethods": self.payment_methods,
            "title": self.title,
            "note": self.note,
            "description": self.description,
            "PONumber": self.po_number,
            "discount": self.discount,
            "dueDate": _iso_date(self.due_date),
            "purchaseDate": _iso_date(self.purchase_date),
        })


@dataclass
class PurchaseOrderProcurementCreate:
    """A product procurement added to an existing purchase order."""

    product_id: int
    product_name: str
    product_cost: int | float
    quantity: int

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "productId": self.product_id,
            "productName": self.product_name,
            "productCost": self.product_cost,
            "quantity": self.quantity,
        })


@dataclass
class PurchaseOrderPaymentCreate:
    """A payment recorded against a purchase order."""

    payment_date: date
    amount: int | float
    payment_method: PurchaseOrderPaymentMethod
    paid_from: Optional[str] = None
    note: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "paymentDate": _iso_date(self.payment_date),
            "amount": self.amount,
            "paymentMethod": self.payment_method,
            "paidFrom": self.paid_from,
            "note": self.note,
        })
