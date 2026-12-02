from __future__ import annotations

from typing import Any, Protocol

from ..dataclasses.expenses import (
    ExpenseCreate,
    ExpensePaymentCreate,
    ExpenseProcurementCreate,
    ExpenseProcurementUpdate,
    ExpenseUpdate,
)


class _ExpenseProcurementAPI(Protocol):
    def add_procurement(
        self,
        procurement_data: ExpenseProcurementCreate,
    ) -> dict[str, Any]: ...

    def update_procurement(
        self,
        expense_id: int,
        procurement_id: int,
        procurement_data: ExpenseProcurementUpdate,
    ) -> dict[str, Any]: ...

    def delete_procurement(
        self,
        expense_id: int,
        procurement_id: int,
    ) -> dict[str, Any]: ...


class _ExpensePaymentAPI(Protocol):
    def record_payment(
        self,
        payment_data: ExpensePaymentCreate,
    ) -> dict[str, Any]: ...

    def remove_payment(
        self,
        expense_id: int,
        payment_id: int,
    ) -> dict[str, Any]: ...


class _ExpenseAPI(Protocol):
    procurements: _ExpenseProcurementAPI
    payments: _ExpensePaymentAPI

    def create_expense(self, expense_data: ExpenseCreate) -> dict[str, Any]: ...

    def list_expenses(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]: ...

    def retrieve_expense(self, expense_id: int) -> dict[str, Any]: ...

    def get_expense_categories(self) -> dict[str, Any]: ...

    def update_expense(
        self,
        expense_id: int,
        expense_data: ExpenseUpdate,
    ) -> dict[str, Any]: ...

    def delete_expense(self, expense_id: int) -> dict[str, Any]: ...
