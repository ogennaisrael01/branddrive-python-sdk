from __future__ import annotations

from pathlib import Path
from typing import Any, Optional
from urllib.parse import quote

import httpx

from ..branddrive.exceptions import handle_api_exception
from ..dataclasses.customers import CustomerData, UpdateCustomerData


class Customer:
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
        Customer._validate_id(name, value)
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    def _handle_binary_response(self, response: httpx.Response) -> bytes:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.content

    def create_customer(
        self,
        customer_data: CustomerData,
    ) -> dict[str, Any]:
        """Create a customer."""
        response = self.client.request(
            "POST",
            "/api/v1/customer",
            json=customer_data.to_dict(),
        )
        return self._handle_response(response)

    def import_csv(
        self,
        file_path: str | Path,
        file_field: str = "file",
    ) -> dict[str, Any]:
        """Upload a CSV file to import customer records."""
        if not isinstance(file_field, str) or not file_field.strip():
            raise ValueError("file_field must be a non-empty string")

        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"{file_path} not found.")
        if not path.is_file():
            raise ValueError("Supported path must be a file.")
        if path.suffix.lower() != ".csv":
            raise ValueError("Only CSV file are supported.")

        with path.open("rb") as csv_file:
            response = self.client.request(
                "POST",
                "/api/v1/customer/import",
                files={
                    file_field: (
                        path.name,
                        csv_file,
                        "text/csv",
                    )
                },
            )
        return self._handle_response(response)

    def export(
        self,
        email: Optional[str] = None,
        file_type: Optional[str] = None,
    ) -> bytes:
        """Download customer records in the requested file format."""
        params: dict[str, str] = {}
        if email is not None:
            params["email"] = email
        if file_type is not None:
            params["type"] = file_type

        response = self.client.request(
            "GET",
            "/api/v1/customer/download",
            params=params,
        )
        return self._handle_binary_response(response)

    def retrieve_customer(self, customer_id: int) -> dict[str, Any]:
        """Retrieve one customer record."""
        customer_path_id = self._path_id("customer_id", customer_id)
        response = self.client.request(
            "GET",
            f"/api/v1/customer/{customer_path_id}",
        )
        return self._handle_response(response)

    def update_customer(
        self,
        customer_id: int,
        customer_data: UpdateCustomerData,
    ) -> dict[str, Any]:
        """Update a customer's record."""
        customer_path_id = self._path_id("customer_id", customer_id)
        response = self.client.request(
            "PATCH",
            f"/api/v1/customer/{customer_path_id}",
            json=customer_data.to_dict(),
        )
        return self._handle_response(response)

    def toggle_status(self, customer_id: int) -> dict[str, Any]:
        """Toggle a customer's active status."""
        self._validate_id("customer_id", customer_id)
        response = self.client.request(
            "POST",
            "/api/v1/customer/toggle-status",
            json={"customerId": int(customer_id)},
        )
        return self._handle_response(response)

    def delete_customer(self, customer_id: int) -> dict[str, Any]:
        """Delete a customer."""
        customer_path_id = self._path_id("customer_id", customer_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/customer/{customer_path_id}",
        )
        return self._handle_response(response)

    def _list_customers(
        self,
        search: Optional[str] = None,
        sort: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]:
        
        for name, value in (("limit", limit), ("offset", offset)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
        if limit < 1:
            raise ValueError("limit must be greater than 0")
        if offset < 0:
            raise ValueError("offset must be greater than or equal to 0")
        if search is not None and not isinstance(search, str):
            raise TypeError("search must be a string")
        if sort is not None and not isinstance(sort, str):
            raise TypeError("sort must be a string")
        if sort is not None and ":" not in sort:
            raise ValueError("sort must use the format field_name:asc or field_name:desc")

        params: dict[str, int | str] = {
            "limit": limit,
            "offset": offset,
        }
        if search:
            params["search"] = search
        if sort:
            params["sort"] = sort

        response = self.client.request(
            "GET",
            "/api/v1/customer",
            params=params,
        )
        return self._handle_response(response)

    def list_cusotmers(
        self,
        search: Optional[str] = None,
        sort: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]:
        """List customers with optional search, sorting, and pagination."""
        return self._list_customers(
            search=search,
            sort=sort,
            limit=limit,
            offset=offset,
        )
