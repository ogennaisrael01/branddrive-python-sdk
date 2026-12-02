from __future__ import annotations

from typing import Any, Optional
from urllib.parse import quote

import httpx

from ..exceptions import handle_api_exception
from ..dataclasses.services import (
    ServiceCategoryCreate,
    ServiceCategoryUpdate,
    ServiceCreate,
    UpdateServiceData,
)
from ..protocols.services import _ServiceAPI, _ServiceCategoryAPI
from ._utils import validate_pagination


class Service:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client
        self.category: _ServiceCategoryAPI = Category(client)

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

    def create_service(self, service_data: ServiceCreate) -> dict[str, Any]:
        """Create a service."""
        response = self.client.request(
            "POST",
            "/api/v1/services",
            json=service_data.to_dict(),
        )
        return self._handle_response(response)

    def list_services(
        self,
        limit: int = 10,
        offset: int = 0,
        search: Optional[str] = None,
        sort: Optional[int] = None,
    ) -> dict[str, Any]:
        """List services with pagination and optional search/sort."""
        validate_pagination(limit, offset)
        if search is not None and not isinstance(search, str):
            raise TypeError("search must be a string")
        if sort is not None and (
            isinstance(sort, bool) or not isinstance(sort, int)
        ):
            raise TypeError("sort must be an integer")

        params: dict[str, int | str] = {
            "limit": limit,
            "offset": offset,
        }
        if search is not None:
            params["search"] = search
        if sort is not None:
            params["sort"] = sort

        response = self.client.request(
            "GET",
            "/api/v1/services",
            params=params,
        )
        return self._handle_response(response)

    def retrieve_service(self, service_id: int) -> dict[str, Any]:
        """Retrieve one service."""
        service_path_id = self._validate_id("service_id", service_id)
        response = self.client.request(
            "GET",
            f"/api/v1/services/{service_path_id}",
        )
        return self._handle_response(response)

    def update_service(
        self,
        service_id: int,
        service_data: UpdateServiceData,
    ) -> dict[str, Any]:
        """Update a service."""
        service_path_id = self._validate_id("service_id", service_id)
        response = self.client.request(
            "PATCH",
            f"/api/v1/services/{service_path_id}",
            json=service_data.to_dict(),
        )
        return self._handle_response(response)

    def delete_service(self, service_id: int) -> dict[str, Any]:
        """Delete one service."""
        service_path_id = self._validate_id("service_id", service_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/services/{service_path_id}",
        )
        return self._handle_response(response)

    def delete_bulk_services(self, service_ids: list[int]) -> dict[str, Any]:
        """Delete multiple services."""
        if not isinstance(service_ids, list) or not service_ids:
            raise ValueError("service_ids must be a non-empty list")
        for service_id in service_ids:
            self._validate_id("service_id", service_id)

        response = self.client.request(
            "DELETE",
            "/api/v1/services/bulk",
            json={"bulkServiceIds": service_ids},
        )
        return self._handle_response(response)


class Category(Service):
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    def create_category(
        self,
        category_data: ServiceCategoryCreate,
    ) -> dict[str, Any]:
        """Create a service category."""
        response = self.client.request(
            "POST",
            "/api/v1/services/category",
            json=category_data.to_dict(),
        )
        return self._handle_response(response)

    def list_categories(self, limit: Optional[int] = 10) -> dict[str, Any]:
        """List service categories."""
        if limit is not None:
            if isinstance(limit, bool) or not isinstance(limit, int):
                raise TypeError("limit must be an integer")
            if limit < 1:
                raise ValueError("limit must be greater than 0")

        params = {"limit": limit} if limit is not None else {}
        response = self.client.request(
            "GET",
            "/api/v1/services/category",
            params=params,
        )
        return self._handle_response(response)

    def update_category(
        self,
        category_id: int,
        category_data: ServiceCategoryUpdate,
    ) -> dict[str, Any]:
        """Update a service category."""
        category_path_id = self._validate_id(
            "category_id",
            category_id,
        )
        response = self.client.request(
            "PATCH",
            f"/api/v1/services/category/{category_path_id}",
            json=category_data.to_dict(),
        )
        return self._handle_response(response)

    def delete_category(self, category_id: int) -> dict[str, Any]:
        """Delete a service category."""
        category_path_id = self._validate_id(
            "category_id",
            category_id,
        )
        response = self.client.request(
            "DELETE",
            f"/api/v1/services/category/{category_path_id}",
        )
        return self._handle_response(response)
