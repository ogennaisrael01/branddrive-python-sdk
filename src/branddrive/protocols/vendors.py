from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol, Optional

from ..dataclasses.vendors import VendorData, UpdateVendorData


class _VendorAPI(Protocol):
    def create_vendor(self, vendor_data: VendorData) -> dict[str, Any]: ...

    def import_csv(
        self,
        file_path: str | Path,
        file_field: str = "Data",
    ) -> dict[str, Any]: ...

    def export(
        self,
        branch_id: Optional[int] = None,
        email: Optional[str] = None,
        file_type: Optional[str] = "csv",
    ) -> bytes: ...

    def list_vendors(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]: ...

    def retrieve_vendor(self, vendor_id: int) -> dict[str, Any]: ...

    def update_vendor(
        self,
        vendor_id: int,
        vendor_data: UpdateVendorData,
    ) -> dict[str, Any]: ...

    def toggle_status(self, vendor_id: int) -> dict[str, Any]: ...
