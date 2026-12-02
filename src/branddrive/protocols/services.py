from __future__ import annotations

from typing import Any, Optional, Protocol

from ..dataclasses.services import (
    ServiceCategoryCreate,
    ServiceCategoryUpdate,
    ServiceCreate,
    UpdateServiceData,
)


class _ServiceCategoryAPI(Protocol):
    def create_category(self, category_data: ServiceCategoryCreate) -> dict[str, Any]: ...

    def list_categories(
        self,
        limit: Optional[int] = 10,
    ) -> dict[str, Any]: ...

    def update_category(
        self,
        category_id: int,
        category_data: ServiceCategoryUpdate,
    ) -> dict[str, Any]: ...

    def delete_category(
        self,
        category_id: int,
    ) -> dict[str, Any]: ...


class _ServiceAPI(Protocol):
    category: _ServiceCategoryAPI

    def create_service(self, service_data: ServiceCreate) -> dict[str, Any]: ...

    def list_services(
        self,
        limit: int = 10,
        offset: int = 0,
        search: Optional[str] = None,
        sort: Optional[int] = None,
    ) -> dict[str, Any]: ...

    def retrieve_service(self, service_id: int) -> dict[str, Any]: ...

    def update_service(
        self,
        service_id: int,
        service_data: UpdateServiceData,
    ) -> dict[str, Any]: ...

    def delete_service(self, service_id: int) -> dict[str, Any]: ...

    def delete_bulk_services(self, service_ids: list[int]) -> dict[str, Any]: ...