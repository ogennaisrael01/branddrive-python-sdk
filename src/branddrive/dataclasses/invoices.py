from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Optional

from .products import ProcurementData
from .pos import _serialize_procurements
from ._utils import omit_none


def _iso_date(value: Optional[date]) -> Optional[str]:
    return value.isoformat() if value is not None else None

@dataclass
class InvoiceCreate:
    """Fields used to create a new invoice."""

    branch_id: int
    issued_at: date
    due_at: date
    currency: str
    customer_id: int
    invoice_name: str
    procurements: list[ProcurementData]
    description: Optional[str] = None
    SO_number: Optional[int] = None
    payment_methods: Optional[list[str]] = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "branchId": self.branch_id,
            "issuedAt": _iso_date(self.issued_at),
            "dueAt": _iso_date(self.due_at),
            "customerId": self.customer_id,
            "currency": self.currency,
            "invoiceName": self.invoice_name,
            "procurements": _serialize_procurements(self.procurements),
            "description": self.description,
            "SONumber": self.SO_number,
            "paymentMethods": self.payment_methods,
        }
        return omit_none(payload)

@dataclass
class InvoiceCreateSend:
    """Fields used to create an invoice and optionally send it."""

    branch_id: int
    send: bool = False
    issued_at: Optional[date] = None
    due_at: Optional[date] = None
    customer_id: Optional[int] = None
    SO_number: Optional[int] = None
    currency: Optional[str] = None
    note: Optional[str] = None
    invoice_name: Optional[str] = None
    procurements: Optional[list[ProcurementData]] = None
    payment_methods: Optional[list[str]] = None
    discount: Optional[int] = None
    total_amount_due: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "branchId": self.branch_id,
            "send": self.send,
            "issuedAt": _iso_date(self.issued_at),
            "dueAt": _iso_date(self.due_at),
            "customerId": self.customer_id,
            "SONumber": self.SO_number,
            "currency": self.currency,
            "note": self.note,
            "invoiceName": self.invoice_name,
            "procurements": _serialize_procurements(self.procurements),
            "paymentMethods": self.payment_methods,
            "discount": self.discount,
            "totalAmountDue": self.total_amount_due,
        })


@dataclass
class InvoiceUpdate(InvoiceCreateSend):
    """Fields used to update an invoice."""

    status: Optional[str] = None
    invoice_number: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        payload = super().to_dict()
        payload.update(omit_none({
            "status": self.status,
            "invoiceNumber": self.invoice_number,
        }))
        return payload


@dataclass
class RecurringScheduleCreate:
    """Fields used to create an invoice recurring schedule."""

    start_date: date
    end_date: date
    frequency: str
    specifically_on: Optional[date] = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "startDate": _iso_date(self.start_date),
            "endDate": _iso_date(self.end_date),
            "frequency": self.frequency,
            "specificallyOn": _iso_date(self.specifically_on),
        }
        return omit_none(payload)


@dataclass
class RecurringScheduleUpdate:
    """Fields used to update an invoice recurring schedule."""

    start_date: date
    end_date: date
    frequency: str
    specifically_on: date

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "startDate": _iso_date(self.start_date),
            "endDate": _iso_date(self.end_date),
            "frequency": self.frequency,
            "specificallyOn": _iso_date(self.specifically_on),
        })
