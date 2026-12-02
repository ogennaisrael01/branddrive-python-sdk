from __future__ import annotations

from typing import Any, Protocol

from ..dataclasses.payment_links import (
    PaymentLinkCategoryCreate,
    PaymentLinkCreate,
    PaymentLinkPayData,
    PaymentLinkUpdate,
)


class _PaymentLinkCategoryAPI(Protocol):
    def add_category(
        self,
        payment_link_id: int,
        category_data: PaymentLinkCategoryCreate,
    ) -> dict[str, Any]: ...

    def remove_category(
        self,
        payment_link_id: int,
        category_id: int,
    ) -> dict[str, Any]: ...


class _PaymentLinkAPI(Protocol):
    categories: _PaymentLinkCategoryAPI

    def create_payment_link(
        self,
        payment_link_data: PaymentLinkCreate,
    ) -> dict[str, Any]: ...

    def list_payment_links(self) -> dict[str, Any]: ...

    def list_payments(self) -> dict[str, Any]: ...

    def pay(self, payment_data: PaymentLinkPayData) -> dict[str, Any]: ...

    def validate_payment_link(self, code: str) -> dict[str, Any]: ...

    def update_payment_link(
        self,
        payment_link_id: int,
        payment_link_data: PaymentLinkUpdate,
    ) -> dict[str, Any]: ...

    def delete_payment_link(self, payment_link_id: int) -> dict[str, Any]: ...
