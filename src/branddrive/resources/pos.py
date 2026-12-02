from __future__ import annotations

from typing import Any, Iterable, Optional
from urllib.parse import quote

import httpx

from ..exceptions import handle_api_exception
from ..dataclasses.pos import (
    POSCreate,
    POSPaymentProcurement,
    POSProductProcurement,
    POSProcurementUpdate,
    POSVoidData,
    PosUpdate,
)

class POS:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    @staticmethod
    def _validate_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    @classmethod
    def _serialize_procurements(
        cls,
        procurements: Optional[Iterable[POSPaymentProcurement]],
    ) -> list[dict[str, Any]]:
        return [
            procurement.to_dict()
            for procurement in procurements or ()
        ]

    @classmethod
    def _serialize_order_procurements(
        cls,
        procurements: Iterable[POSProductProcurement],
    ) -> list[dict[str, int]]:
        serialized = []
        for procurement in procurements:
            if isinstance(procurement.quantity, bool) or not isinstance(
                procurement.quantity, int
            ):
                raise TypeError("quantity must be an integer")
            if procurement.quantity < 1:
                raise ValueError("quantity must be greater than 0")

            for name, value in (
                ("product_id", procurement.product_id),
                ("service_id", procurement.service_id),
            ):
                if value is not None:
                    cls._validate_id(name, value)
            serialized.append(procurement.to_dict())
        return serialized

    def create_pos(self, pos_data: POSCreate) -> dict[str, Any]:
        """Create a point-of-sale order."""
        for name, value in (
            ("customer_id", pos_data.customer_id),
            ("branch_id", pos_data.branch_id),
            ("table_id", pos_data.table_id),
        ):
            if value is not None:
                self._validate_id(name, value)

        response = self.client.request(
            "POST",
            "/api/v1/pos",
            json=pos_data.to_dict(),
        )
        return self._handle_response(response)

    def add_payment(
        self,
        pos_id: int,
        procurements: Optional[Iterable[POSPaymentProcurement]] = None,
    ) -> dict[str, Any]:
        """Add payment procurement entries to a POS order."""
        pos_path_id = self._validate_id("pos_id", pos_id)
        response = self.client.request(
            "POST",
            f"/api/v1/pos/{pos_path_id}/payment",
            json={"procurements": self._serialize_procurements(procurements)},
        )
        return self._handle_response(response)

    def add_service_procurement(
        self,
        pos_id: int,
        procurements: Iterable[POSProductProcurement],
    ) -> dict[str, Any]:
        """Add service procurements to an existing POS order."""
        pos_path_id = self._validate_id("pos_id", pos_id)
        payload = self._serialize_order_procurements(procurements)
        response = self.client.request(
            "POST",
            f"/api/v1/pos/{pos_path_id}/procurement",
            json={"procurements": payload},
        )
        return self._handle_response(response)

    def add_product_procurement(
        self,
        pos_id: int,
        procurements: Iterable[POSProductProcurement],
    ) -> dict[str, Any]:
        """Add product procurements to an existing POS order."""
        return self.add_service_procurement(pos_id, procurements)

    def send_to_kitchen(self, pos_id: int) -> dict[str, Any]:
        """Send a POS order's procurements to the kitchen."""
        self._validate_id("pos_id", pos_id)
        response = self.client.request(
            "POST",
            "/api/v1/pos/kitchen",
            json={"posId": pos_id},
        )
        return self._handle_response(response)

    def list_pos(
        self,
        offset: int = 0,
        limit: int = 10,
        branch_id: Optional[int] = None,
        type: str = "closed",
    ) -> dict[str, Any]:
        """List POS orders with pagination and optional branch filtering."""
        for name, value in (("offset", offset), ("limit", limit)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
        if offset < 0:
            raise ValueError("offset must be greater than or equal to 0")
        if limit < 1:
            raise ValueError("limit must be greater than 0")
        if branch_id is not None:
            self._validate_id("branch_id", branch_id)
        if not isinstance(type, str) or not type:
            raise ValueError("type must be a non-empty string")

        params: dict[str, Any] = {
            "offset": offset,
            "type": type,
            "limit": limit,
        }
        if branch_id is not None:
            params["branchId"] = branch_id

        response = self.client.request(
            "GET",
            "/api/v1/pos",
            params=params,
        )
        return self._handle_response(response)

    def retrieve_pos(
        self,
        pos_id: Optional[int] = None,
        customer_name: Optional[str] = None,
    ) -> dict[str, Any]:
        """Retrieve a POS order by its ID or customer name."""
        if (pos_id is None) == (customer_name is None):
            raise ValueError("Provide exactly one of pos_id or customer_name")

        params: dict[str, int | str] = {}
        if pos_id is not None:
            self._validate_id("pos_id", pos_id)
            params["posId"] = pos_id
        if customer_name is not None:
            if not isinstance(customer_name, str) or not customer_name.strip():
                raise ValueError("customer_name must be a non-empty string")
            params["custName"] = customer_name

        response = self.client.request(
            "GET",
            "/api/v1/pos/getBy",
            params=params,
        )
        return self._handle_response(response)

    def customer_view(self, pos_id: int) -> dict[str, Any]:
        """Get the customer-facing view of a POS order."""
        pos_path_id = self._validate_id("pos_id", pos_id)
        response = self.client.request(
            "GET",
            f"/api/v1/pos/{pos_path_id}/customer/view",
        )
        return self._handle_response(response)

    def kitchen_list(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        search: Optional[str] = None,
    ) -> dict[str, Any]:
        """Get kitchen orders, optionally filtered by date and search text."""
        payload: dict[str, str] = {}
        for name, value in (
            ("start_date", start_date),
            ("end_date", end_date),
            ("search", search),
        ):
            if value is not None:
                if not isinstance(value, str):
                    raise TypeError(f"{name} must be a string")
                if value:
                    api_name = {
                        "start_date": "startDate",
                        "end_date": "endDate",
                        "search": "search",
                    }[name]
                    payload[api_name] = value

        response = self.client.request(
            "GET",
            "/api/v1/pos/kitchen",
            json=payload,
        )
        return self._handle_response(response)

    def update_pos(self, pos_id: int, pos_data: PosUpdate) -> dict[str, Any]:
        """Update a POS order."""
        pos_path_id = self._validate_id("pos_id", pos_id)
        for name, value in (
            ("customer_id", pos_data.customer_id),
            ("branch_id", pos_data.branch_id),
            ("table_id", pos_data.table_id),
        ):
            if value is not None:
                self._validate_id(name, value)
        payload = pos_data.to_dict()
        if not payload:
            raise ValueError("At least one POS field must be provided")

        response = self.client.request(
            "PATCH",
            f"/api/v1/pos/{pos_path_id}",
            json=payload,
        )
        return self._handle_response(response)

    def void_pos(
        self,
        pos_id: int,
        pos_data: Optional[POSVoidData] = None,
    ) -> dict[str, Any]:
        """Void a POS order."""
        pos_path_id = self._validate_id("pos_id", pos_id)
        payload = pos_data.to_dict() if pos_data is not None else {}
        if pos_data is not None and pos_data.procurements is not None:
            payload['procurements'] = self._serialize_procurements(pos_data.procurements)

        for name, key in (
            ("customer_id", "customerId"),
            ("branch_id", "branchId"),
            ("table_id", "tableId"),
        ):
            value = payload.get(key)
            if value is not None:
                self._validate_id(name, value)

        response = self.client.request(
            "PATCH",
            f"/api/v1/pos/{pos_path_id}/void",
            json=payload,
        )
        return self._handle_response(response)

    def update_procurement(
        self,
        procurement_id: int,
        procurement_data: POSProcurementUpdate,
    ) -> dict[str, Any]:
        """Update the quantity of a POS procurement."""
        procurement_path_id = self._validate_id(
            "procurement_id",
            procurement_id,
        )
        quantity = procurement_data.quantity
        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise TypeError("quantity must be an integer")
        if quantity < 1:
            raise ValueError("quantity must be greater than 0")

        response = self.client.request(
            "PATCH",
            f"/api/v1/pos/procurement/{procurement_path_id}",
            json=procurement_data.to_dict(),
        )
        return self._handle_response(response)

    def toggle_kitchen(self, pos_id: int, procurement_id: int) -> dict[str, Any]:
        """Toggle the kitchen-ready state for a POS procurement."""
        pos_path_id = self._validate_id("pos_id", pos_id)
        procurement_path_id = self._validate_id(
            "procurement_id",
            procurement_id,
        )
        response = self.client.request(
            "PATCH",
            f"/api/v1/pos/{pos_path_id}/procurement/{procurement_path_id}/kitchen/toggle",
        )
        return self._handle_response(response)

    def delete_pos(self, pos_ids: list[int]) -> dict[str, Any]:
        """Delete multiple POS orders."""
        self._validate_ids("pos_ids", pos_ids)
        response = self.client.request(
            "DELETE",
            "/api/v1/pos",
            json={"posIds": pos_ids},
        )
        return self._handle_response(response)

    def delete_procurements(self, procurement_ids: list[int]) -> dict[str, Any]:
        """Delete multiple POS procurements."""
        self._validate_ids("procurement_ids", procurement_ids)
        response = self.client.request(
            "DELETE",
            "/api/v1/pos/procurement",
            json={"procurementIds": procurement_ids},
        )
        return self._handle_response(response)

    def delete_payment(self, pos_id: int, payment_id: int) -> dict[str, Any]:
        """Delete a payment from a POS order."""
        pos_path_id = self._validate_id("pos_id", pos_id)
        payment_path_id = self._validate_id("payment_id", payment_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/pos/{pos_path_id}/payment/{payment_path_id}",
        )
        return self._handle_response(response)

    @classmethod
    def _validate_ids(cls, name: str, values: list[int]) -> None:
        if not isinstance(values, list):
            raise TypeError(f"{name} must be a list")
        if not values:
            raise ValueError(f"{name} cannot be empty")
        for value in values:
            cls._validate_id(name[:-1], value)
