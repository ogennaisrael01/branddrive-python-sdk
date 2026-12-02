from __future__ import annotations

from typing import Any
from urllib.parse import quote

import httpx

from ..exceptions import handle_api_exception
from ..dataclasses.expenses import (
    ExpenseCreate,
    ExpensePaymentCreate,
    ExpenseProcurementCreate,
    ExpenseProcurementUpdate,
    ExpenseUpdate,
)


class _ExpenseResource:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()


class Expense(_ExpenseResource):
    def __init__(self, client: httpx.Client) -> None:
        super().__init__(client)
        self.procurements = ExpenseProcurement(client)
        self.payments = ExpensePayment(client)

    def create_expense(self, expense_data: ExpenseCreate) -> dict[str, Any]:
        """Create an expense record."""
        for name, value in (
            ("branch_id", expense_data.branch_id),
            ("vendor_id", expense_data.vendor_id),
        ):
            self._validate_id(name, value)
        response = self.client.request(
            "POST",
            "/api/v1/expense",
            json=expense_data.to_dict(),
        )
        return self._handle_response(response)

    def list_expenses(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]:
        """List expenses with pagination."""
        for name, value in (("limit", limit), ("offset", offset)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
        if limit < 1:
            raise ValueError("limit must be greater than 0")
        if offset < 0:
            raise ValueError("offset must be greater than or equal to 0")

        response = self.client.request(
            "GET",
            "/api/v1/expense",
            params={"limit": limit, "offset": offset},
        )
        return self._handle_response(response)

    def retrieve_expense(self, expense_id: int) -> dict[str, Any]:
        """Retrieve an expense by ID."""
        expense_path_id = self._validate_id("expense_id", expense_id)
        response = self.client.request(
            "GET",
            f"/api/v1/expense/{expense_path_id}",
        )
        return self._handle_response(response)

    def get_expense_categories(self) -> dict[str, Any]:
        """Get the expense categories available to the business."""
        response = self.client.request(
            "GET",
            "/api/v1/expense/categories",
        )
        return self._handle_response(response)

    def update_expense(
        self,
        expense_id: int,
        expense_data: ExpenseUpdate,
    ) -> dict[str, Any]:
        """Update an expense record."""
        expense_path_id = self._validate_id("expense_id", expense_id)
        self._validate_id("branch_id", expense_data.branch_id)
        response = self.client.request(
            "PATCH",
            f"/api/v1/expense/{expense_path_id}",
            json=expense_data.to_dict(),
        )
        return self._handle_response(response)

    def delete_expense(self, expense_id: int) -> dict[str, Any]:
        """Delete an expense record."""
        expense_path_id = self._validate_id("expense_id", expense_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/expense/{expense_path_id}",
        )
        return self._handle_response(response)


class ExpenseProcurement(_ExpenseResource):
    def add_procurement(
        self,
        procurement_data: ExpenseProcurementCreate,
    ) -> dict[str, Any]:
        """Add a procurement line to an expense."""
        self._validate_id("expense_id", procurement_data.expense_id)
        self._validate_id("category_id", procurement_data.category_id)
        response = self.client.request(
            "POST",
            "/api/v1/expense/procurement",
            json=procurement_data.to_dict(),
        )
        return self._handle_response(response)

    def update_procurement(
        self,
        expense_id: int,
        procurement_id: int,
        procurement_data: ExpenseProcurementUpdate,
    ) -> dict[str, Any]:
        """Update a procurement line on an expense."""
        expense_path_id = self._validate_id("expense_id", expense_id)
        procurement_path_id = self._validate_id(
            "procurement_id",
            procurement_id,
        )
        if not procurement_data.to_dict():
            raise ValueError("At least one procurement field must be provided")
        if procurement_data.category_id is not None:
            self._validate_id("category_id", procurement_data.category_id)

        response = self.client.request(
            "PATCH",
            f"/api/v1/expense/{expense_path_id}/procurement/{procurement_path_id}",
            json=procurement_data.to_dict(),
        )
        return self._handle_response(response)

    def delete_procurement(
        self,
        expense_id: int,
        procurement_id: int,
    ) -> dict[str, Any]:
        """Delete a procurement line from an expense."""
        expense_path_id = self._validate_id("expense_id", expense_id)
        procurement_path_id = self._validate_id(
            "procurement_id",
            procurement_id,
        )
        response = self.client.request(
            "DELETE",
            f"/api/v1/expense/{expense_path_id}/procurement/{procurement_path_id}",
        )
        return self._handle_response(response)


class ExpensePayment(_ExpenseResource):
    def record_payment(
        self,
        payment_data: ExpensePaymentCreate,
    ) -> dict[str, Any]:
        """Record a payment against an expense."""
        self._validate_id("expense_id", payment_data.expense_id)
        response = self.client.request(
            "POST",
            "/api/v1/expense/recordPayment",
            json=payment_data.to_dict(),
        )
        return self._handle_response(response)

    def add_payment(
        self,
        payment_data: ExpensePaymentCreate,
    ) -> dict[str, Any]:
        """Alias for record_payment."""
        return self.record_payment(payment_data)

    def remove_payment(
        self,
        expense_id: int,
        payment_id: int,
    ) -> dict[str, Any]:
        """Remove a payment from an expense."""
        expense_path_id = self._validate_id("expense_id", expense_id)
        payment_path_id = self._validate_id("payment_id", payment_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/expense/{expense_path_id}/payment/{payment_path_id}",
        )
        return self._handle_response(response)
