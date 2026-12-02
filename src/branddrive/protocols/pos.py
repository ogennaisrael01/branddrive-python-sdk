from __future__ import annotations

from typing import Any, Iterable, Optional, Protocol

from ..dataclasses.pos import (
    POSCreate,
    POSPaymentProcurement,
    POSProductProcurement,
    POSProcurementUpdate,
    POSVoidData,
    PosUpdate,
)


class _POSAPI(Protocol):
    def create_pos(self, pos_data: POSCreate) -> dict[str, Any]: ...

    def add_payment(
        self,
        pos_id: int,
        procurements: Optional[Iterable[POSPaymentProcurement]] = None,
    ) -> dict[str, Any]: ...

    def add_service_procurement(
        self,
        pos_id: int,
        procurements: Iterable[POSProductProcurement],
    ) -> dict[str, Any]: ...

    def add_product_procurement(
        self,
        pos_id: int,
        procurements: Iterable[POSProductProcurement],
    ) -> dict[str, Any]: ...

    def send_to_kitchen(self, pos_id: int) -> dict[str, Any]: ...

    def list_pos(
        self,
        offset: int = 0,
        limit: int = 10,
        branch_id: Optional[int] = None,
        type: str = "closed",
    ) -> dict[str, Any]: ...

    def retrieve_pos(
        self,
        pos_id: Optional[int] = None,
        customer_name: Optional[str] = None,
    ) -> dict[str, Any]: ...

    def customer_view(self, pos_id: int) -> dict[str, Any]: ...

    def kitchen_list(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        search: Optional[str] = None,
    ) -> dict[str, Any]: ...

    def update_pos(self, pos_id: int, pos_data: PosUpdate) -> dict[str, Any]: ...

    def void_pos(
        self,
        pos_id: int,
        pos_data: Optional[POSVoidData] = None,
    ) -> dict[str, Any]: ...

    def update_procurement(
        self,
        procurement_id: int,
        procurement_data: POSProcurementUpdate,
    ) -> dict[str, Any]: ...

    def toggle_kitchen(
        self,
        pos_id: int,
        procurement_id: int,
    ) -> dict[str, Any]: ...

    def delete_pos(self, pos_ids: list[int]) -> dict[str, Any]: ...

    def delete_procurements(
        self,
        procurement_ids: list[int],
    ) -> dict[str, Any]: ...

    def delete_payment(self, pos_id: int, payment_id: int) -> dict[str, Any]: ...