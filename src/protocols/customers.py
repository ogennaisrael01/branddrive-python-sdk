from __future__ import annotations

from pathlib import Path
from typing import Any, Optional, Protocol

from ..dataclasses.customers import CustomerData, UpdateCustomerData


class _CustomerAPI(Protocol):
    def create_customer(self, customer_data: CustomerData) -> dict[str, Any]: ...

    def import_csv(
        self,
        file_path: str | Path,
        file_field: str = "file",
    ) -> dict[str, Any]: ...

    def export(
        self,
        email: Optional[str] = None,
        file_type: Optional[str] = None,
    ) -> bytes: ...

    def retrieve_customer(self, customer_id: int) -> dict[str, Any]: ...

    def update_customer(
        self,
        customer_id: int,
        customer_data: UpdateCustomerData,
    ) -> dict[str, Any]: ...

    def toggle_status(self, customer_id: int) -> dict[str, Any]: ...

    def delete_customer(self, customer_id: int) -> dict[str, Any]: ...

    def list_cusotmers(
        self,
        search: Optional[str] = None,
        sort: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]: ...
