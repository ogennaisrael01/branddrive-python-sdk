from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Literal, Optional

from ._utils import omit_none

ExpensePaymentMethod = Literal[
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
class ExpenseLineItem:
    """A procurement line included when creating or updating an expense."""

    amount: int
    description: str
    category_id: int

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "amount": self.amount,
            "description": self.description,
            "categoryId": self.category_id,
        })


@dataclass
class ExpenseCreate:
    """Fields used to create an expense."""

    branch_id: int
    vendor_id: int
    note: Optional[str] = None
    procurements: Optional[list[ExpenseLineItem]] = None
    create_date: Optional[date] = None
    payment_method: Optional[ExpensePaymentMethod] = None
    paid_from: Optional[str] = None
    due_date: Optional[date] = None

    def to_dict(self) -> dict[str, Any]:
        procurements = (
            [procurement.to_dict() for procurement in self.procurements]
            if self.procurements is not None
            else None
        )
        return omit_none({
            "branchId": self.branch_id,
            "vendorId": self.vendor_id,
            "note": self.note,
            "procurements": procurements,
            "createDate": _iso_date(self.create_date),
            "paymentMethod": self.payment_method,
            "paidFrom": self.paid_from,
            "dueDate": _iso_date(self.due_date),
        })


@dataclass
class ExpenseUpdate:
    """Fields accepted when updating an expense."""

    branch_id: int
    note: Optional[str] = None
    procurements: Optional[list[ExpenseLineItem]] = None
    vendor_id: Optional[int] = None
    payment_method: Optional[ExpensePaymentMethod] = None
    due_date: Optional[date] = None

    def to_dict(self) -> dict[str, Any]:
        procurements = (
            [procurement.to_dict() for procurement in self.procurements]
            if self.procurements is not None
            else None
        )
        return omit_none({
            "branchId": self.branch_id,
            "note": self.note,
            "procurements": procurements,
            "vendorId": self.vendor_id,
            "paymentMethod": self.payment_method,
            "dueDate": _iso_date(self.due_date),
        })


@dataclass
class ExpenseProcurementCreate:
    """A procurement added to an existing expense."""

    expense_id: int
    amount: int
    description: str
    category_id: int

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "expenseId": self.expense_id,
            "amount": self.amount,
            "description": self.description,
            "categoryId": self.category_id,
        })


@dataclass
class ExpenseProcurementUpdate:
    """Optional fields accepted when updating an expense procurement."""

    amount: Optional[int] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    name: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "amount": self.amount,
            "description": self.description,
            "categoryId": self.category_id,
            "name": self.name,
        })


@dataclass
class ExpensePaymentCreate:
    """A payment recorded against an expense."""

    expense_id: int
    amount: int
    payment_date: date
    paid_from: str
    payment_method: ExpensePaymentMethod
    note: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "expenseId": self.expense_id,
            "amount": self.amount,
            "paymentDate": _iso_date(self.payment_date),
            "paidFrom": self.paid_from,
            "paymentMethod": self.payment_method,
            "note": self.note,
        })
