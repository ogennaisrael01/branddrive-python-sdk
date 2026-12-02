from __future__ import annotations

from datetime import date
from typing import Any, Optional, Protocol

from ..dataclasses.purchase_orders import (
    PurchaseOrderCreate,
    PurchaseOrderPaymentCreate,
    PurchaseOrderProcurementCreate,
    PurchaseOrderUpdate,
)


class _PurchaseOrderAPI(Protocol):
    def create_purchase_order(
        self,
        purchase_order_data: PurchaseOrderCreate,
    ) -> dict[str, Any]: ...

    def list_purchase_orders(
        self,
        currency_id: int,
        branch_id: Optional[int] = None,
        limit: int = 10,
        offset: int = 0,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> dict[str, Any]: ...

    def retrieve_purchase_order(
        self,
        purchase_order_id: int,
    ) -> dict[str, Any]: ...

    def update_purchase_order(
        self,
        purchase_order_id: int,
        purchase_order_data: PurchaseOrderUpdate,
    ) -> dict[str, Any]: ...

    def delete_purchase_order(
        self,
        purchase_order_id: int,
    ) -> dict[str, Any]: ...

    def add_procurement(
        self,
        purchase_order_id: int,
        procurement: PurchaseOrderProcurementCreate,
    ) -> dict[str, Any]: ...

    def update_procurement(self, procurement_id: int) -> dict[str, Any]: ...

    def delete_procurement(self, procurement_id: int) -> dict[str, Any]: ...

    def record_payment(
        self,
        purchase_order_id: int,
        payment_data: PurchaseOrderPaymentCreate,
    ) -> dict[str, Any]: ...

    def delete_payment(
        self,
        purchase_order_id: int,
        payment_id: int,
    ) -> dict[str, Any]: ...

    def export_payments(self) -> bytes: ...
