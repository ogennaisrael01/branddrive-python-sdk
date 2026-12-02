from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional
from urllib.parse import quote

import httpx

from ..exceptions import handle_api_exception
from ..dataclasses.purchase_orders import (
    PurchaseOrderCreate,
    PurchaseOrderPaymentCreate,
    PurchaseOrderProcurementCreate,
    PurchaseOrderUpdate,
)


class PurchaseOrder:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")

    @staticmethod
    def _path_id(name: str, value: int) -> str:
        PurchaseOrder._validate_id(name, value)
        return quote(str(value), safe="")

    @staticmethod
    def _handle_response(response: httpx.Response) -> dict[str, Any]:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    @staticmethod
    def _handle_binary_response(response: httpx.Response) -> bytes:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.content

    def create_purchase_order(
        self,
        purchase_order_data: PurchaseOrderCreate,
    ) -> dict[str, Any]:
        """Create a purchase order."""
        response = self.client.request(
            "POST",
            "/api/v1/purchase-order/",
            json=purchase_order_data.to_dict(),
        )
        return self._handle_response(response)

    def list_purchase_orders(
        self,
        currency_id: int,
        branch_id: Optional[int] = None,
        limit: int = 10,
        offset: int = 0,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> dict[str, Any]:
        """List purchase orders with optional filters and pagination."""
        self._validate_id("currency_id", currency_id)
        if branch_id is not None:
            self._validate_id("branch_id", branch_id)

        for name, value in (("limit", limit), ("offset", offset)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
        if limit < 1:
            raise ValueError("limit must be greater than 0")
        if offset < 0:
            raise ValueError("offset must be greater than or equal to 0")
        if start_date is not None and (
            isinstance(start_date, datetime) or not isinstance(start_date, date)
        ):
            raise TypeError("start_date must be a date")
        if end_date is not None and (
            isinstance(end_date, datetime) or not isinstance(end_date, date)
        ):
            raise TypeError("end_date must be a date")

        params: dict[str, int | str] = {
            "currencyId": currency_id,
            "limit": limit,
            "offset": offset,
        }
        if branch_id is not None:
            params["branchId"] = branch_id
        if start_date is not None:
            params["startDate"] = start_date.isoformat()
        if end_date is not None:
            params["endDate"] = end_date.isoformat()

        response = self.client.request(
            "GET",
            "/api/v1/purchase-order",
            params=params,
        )
        return self._handle_response(response)

    def retrieve_purchase_order(
        self,
        purchase_order_id: int,
    ) -> dict[str, Any]:
        """Retrieve a purchase order by ID."""
        purchase_order_path_id = self._path_id(
            "purchase_order_id",
            purchase_order_id,
        )
        response = self.client.request(
            "GET",
            f"/api/v1/purchase-order/{purchase_order_path_id}",
        )
        return self._handle_response(response)

    def update_purchase_order(
        self,
        purchase_order_id: int,
        purchase_order_data: PurchaseOrderUpdate,
    ) -> dict[str, Any]:
        """Update a purchase order."""
        purchase_order_path_id = self._path_id(
            "purchase_order_id",
            purchase_order_id,
        )
        response = self.client.request(
            "PATCH",
            f"/api/v1/purchase-order/{purchase_order_path_id}",
            json=purchase_order_data.to_dict(),
        )
        return self._handle_response(response)

    def delete_purchase_order(
        self,
        purchase_order_id: int,
    ) -> dict[str, Any]:
        """Delete a purchase order."""
        purchase_order_path_id = self._path_id(
            "purchase_order_id",
            purchase_order_id,
        )
        response = self.client.request(
            "DELETE",
            f"/api/v1/purchase-order/{purchase_order_path_id}",
        )
        return self._handle_response(response)

    def add_procurement(
        self,
        purchase_order_id: int,
        procurement: PurchaseOrderProcurementCreate,
    ) -> dict[str, Any]:
        """Add a product procurement to a purchase order."""
        purchase_order_path_id = self._path_id(
            "purchase_order_id",
            purchase_order_id,
        )
        response = self.client.request(
            "POST",
            f"/api/v1/purchase-order/{purchase_order_path_id}/procurement",
            json=procurement.to_dict(),
        )
        return self._handle_response(response)

    def update_procurement(self, procurement_id: int) -> dict[str, Any]:
        """Update a purchase-order procurement using the documented endpoint."""
        procurement_path_id = self._path_id(
            "procurement_id",
            procurement_id,
        )
        response = self.client.request(
            "PATCH",
            f"/api/v1/purchase-order/procurement/{procurement_path_id}",
        )
        return self._handle_response(response)

    def delete_procurement(self, procurement_id: int) -> dict[str, Any]:
        """Delete a purchase-order procurement."""
        procurement_path_id = self._path_id(
            "procurement_id",
            procurement_id,
        )
        response = self.client.request(
            "DELETE",
            f"/api/v1/purchase-order/procurement/{procurement_path_id}",
        )
        return self._handle_response(response)

    def record_payment(
        self,
        purchase_order_id: int,
        payment_data: PurchaseOrderPaymentCreate,
    ) -> dict[str, Any]:
        """Record a payment against a purchase order."""
        purchase_order_path_id = self._path_id(
            "purchase_order_id",
            purchase_order_id,
        )
        response = self.client.request(
            "POST",
            f"/api/v1/purchase-order/{purchase_order_path_id}/payment/record",
            json=payment_data.to_dict(),
        )
        return self._handle_response(response)

    def delete_payment(
        self,
        purchase_order_id: int,
        payment_id: int,
    ) -> dict[str, Any]:
        """Delete a recorded purchase-order payment."""
        purchase_order_path_id = self._path_id(
            "purchase_order_id",
            purchase_order_id,
        )
        payment_path_id = self._path_id("payment_id", payment_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/purchase-order/{purchase_order_path_id}/payment/{payment_path_id}",
        )
        return self._handle_response(response)

    def export_payments(self) -> bytes:
        """Export purchase-order payment records."""
        response = self.client.request(
            "GET",
            "/api/v1/purchase-order/export",
        )
        return self._handle_binary_response(response)
