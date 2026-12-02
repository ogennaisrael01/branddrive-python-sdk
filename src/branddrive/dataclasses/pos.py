from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any, Iterable

from ._utils import omit_none


def _serialize_procurements(procurements: Optional[Iterable[Any]]) -> Optional[list[dict[str, Any]]]:
    if procurements is None:
        return None
    return [procurement.to_dict() for procurement in procurements]

@dataclass
class POSProcurement:
    id: int
    title: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[str] = None

    def to_dict(self) -> dict[str, str | int | None]:
        return omit_none({
            "id": self.id,
            "amount": self.amount,
            "title": self.title,
            "description": self.description,
        })
    
@dataclass
class POSPaymentProcurement:
    amount: Optional[int] = None
    category_id: Optional[int] = None
    description: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "amount": self.amount,
            "categoryId": self.category_id,
            "description": self.description,
        })
    
@dataclass
class POSCreate:
    customer_id: int
    mode_of_payment: str
    discount: int
    tax: float
    branch_id: int
    table_id: Optional[int] = None
    procurements: Optional[list[POSProcurement]] = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "customerId": self.customer_id,
            "modeOfPayment": self.mode_of_payment,
            "discount": self.discount,
            "tax": self.tax,
            "branchId": self.branch_id,
            "tableId": self.table_id,
            "procurements": _serialize_procurements(self.procurements),
        }
        return omit_none(payload)


@dataclass
class PosUpdate:
    customer_id: Optional[int] = None
    mode_of_payment: Optional[str] = None
    discount: Optional[int] = None
    tax: Optional[float] = None
    branch_id: Optional[int] = None
    table_id: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "customerId": self.customer_id,
            "modeOfPayment": self.mode_of_payment,
            "discount": self.discount,
            "tax": self.tax,
            "branchId": self.branch_id,
            "tableId": self.table_id,
        })


@dataclass
class POSProductProcurement:
    """Product or service procurement to add to an existing POS order."""

    quantity: int
    product_id: Optional[int] = None
    service_id: Optional[int] = None

    def to_dict(self) -> dict[str, int]:
        if (self.product_id is None) == (self.service_id is None):
            raise ValueError("Provide exactly one of product_id or service_id")
        return omit_none({
            "quantity": self.quantity,
            "productId": self.product_id,
            "serviceId": self.service_id,
        })


@dataclass
class POSProcurementUpdate:
    """Quantity update for an existing POS procurement."""

    quantity: int

    def to_dict(self) -> dict[str, int]:
        return omit_none({"quantity": self.quantity})


@dataclass
class POSVoidData:
    """Optional POS fields accepted when voiding a POS order."""

    customer_id: Optional[int] = None
    mode_of_payment: Optional[str] = None
    discount: Optional[int] = None
    tax: Optional[float] = None
    branch_id: Optional[int] = None
    table_id: Optional[int] = None
    has_tax: Optional[bool] = None
    procurements: Optional[list[POSPaymentProcurement]] = None

    def to_dict(self) -> dict[str, Any]:
        procurements = (
            [procurement.to_dict() for procurement in self.procurements]
            if self.procurements is not None
            else None
        )
        return omit_none({
            "customerId": self.customer_id,
            "modeOfPayment": self.mode_of_payment,
            "discount": self.discount,
            "tax": self.tax,
            "branchId": self.branch_id,
            "tableId": self.table_id,
            "hasTax": self.has_tax,
            "procurements": procurements,
        })
