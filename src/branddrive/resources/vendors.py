from __future__ import annotations

from pathlib import Path
from typing import Any, Optional
from urllib.parse import quote

import httpx

from ..exceptions import handle_api_exception
from ..dataclasses.vendors import VendorData, UpdateVendorData
from ._utils import validate_pagination


class Vendor:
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
        Vendor._validate_id(name, value)
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    def _handle_binary_response(self, response: httpx.Response) -> bytes:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.content

    def create_vendor(self, vendor_data: VendorData) -> dict[str, Any]:
        """Create a vendor record."""
        response = self.client.request(
            "POST",
            "/api/v1/vendor",
            json=vendor_data.to_dict(),
        )
        return self._handle_response(response)

    def import_csv(
        self,
        file_path: str | Path,
        file_field: str = "Data",
    ) -> dict[str, Any]:
        """Import vendor records from a CSV file."""
        if not isinstance(file_field, str) or not file_field.strip():
            raise ValueError("file_field must be a non-empty string")

        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"{file_path} not found.")
        if not path.is_file():
            raise ValueError("Supported path must be a file.")
        if path.suffix.lower() != ".csv":
            raise ValueError("Only CSV files are supported.")

        with path.open("rb") as csv_file:
            response = self.client.request(
                "POST",
                "/api/v1/vendor/import",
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
        branch_id: Optional[int] = None,
        email: Optional[str] = None,
        file_type: Optional[str] = "csv",
    ) -> bytes:
        """Download vendor records as a file."""
        params: dict[str, int | str] = {}
        if branch_id is not None:
            self._validate_id("branch_id", branch_id)
            params["branchId"] = branch_id
        if email is not None:
            if not isinstance(email, str):
                raise TypeError("email must be a string")
            params["email"] = email
        if file_type is not None:
            if not isinstance(file_type, str):
                raise TypeError("file_type must be a string")
            params["type"] = file_type

        response = self.client.request(
            "GET",
            "/api/v1/vendor/download",
            params=params,
        )
        return self._handle_binary_response(response)

    def list_vendors(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]:
        """List vendor records with pagination."""
        validate_pagination(limit, offset)
        response = self.client.request(
            "GET",
            "/api/v1/vendor",
            params={"offset": offset, "limit": limit},
        )
        return self._handle_response(response)

    def retrieve_vendor(self, vendor_id: int) -> dict[str, Any]:
        """Retrieve one vendor record."""
        vendor_path_id = self._path_id("vendor_id", vendor_id)
        response = self.client.request(
            "GET",
            f"/api/v1/vendor/{vendor_path_id}",
        )
        return self._handle_response(response)

    def update_vendor(
        self,
        vendor_id: int,
        vendor_data: UpdateVendorData,
    ) -> dict[str, Any]:
        """Update a vendor record."""
        vendor_path_id = self._path_id("vendor_id", vendor_id)
        response = self.client.request(
            "PATCH",
            f"/api/v1/vendor/{vendor_path_id}",
            json=vendor_data.to_dict(),
        )
        return self._handle_response(response)

    def toggle_status(self, vendor_id: int) -> dict[str, Any]:
        """Toggle a vendor's active status."""
        self._validate_id("vendor_id", vendor_id)
        response = self.client.request(
            "POST",
            "/api/v1/vendor/toggle-status",
            json={"vendorId": vendor_id},
        )
        return self._handle_response(response)
