from __future__ import annotations

from typing import Any, Protocol

from ..dataclasses.invoices import (
    InvoiceCreate,
    InvoiceCreateSend,
    InvoiceUpdate,
    RecurringScheduleCreate,
    RecurringScheduleUpdate,
)
from ..dataclasses.products import ProcurementData, UpdateProcurementData


class _InvoiceAPI(Protocol):
    def create_invoice(self, invoice_data: InvoiceCreate) -> dict[str, Any]: ...

    def create_send_invoice(
        self,
        invoice_data: InvoiceCreateSend,
    ) -> dict[str, Any]: ...

    def send_invoice(self, invoice_id: int) -> dict[str, Any]: ...

    def list_invoices(
        self,
        currency_id: int = 0,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]: ...

    def retrieve_invoice(self, invoice_id: int) -> dict[str, Any]: ...

    def preview_invoice(self, invoice_id: int) -> bytes: ...

    def update_invoice(
        self,
        invoice_id: int,
        invoice_data: InvoiceUpdate,
    ) -> dict[str, Any]: ...

    def update_send_invoice(
        self,
        invoice_id: int,
        invoice_data: InvoiceUpdate,
    ) -> dict[str, Any]: ...

    def list_procurements(self, invoice_id: int) -> dict[str, Any]: ...

    def add_procurement(
        self,
        invoice_id: int,
        procurement: ProcurementData,
    ) -> dict[str, Any]: ...

    def update_procurement(
        self,
        invoice_id: int,
        procurement_id: int,
        procurement_data: UpdateProcurementData,
    ) -> dict[str, Any]: ...

    def delete_procurement(
        self,
        invoice_id: int,
        procurement_id: int,
    ) -> dict[str, Any]: ...

    def delete_invoice(self, invoice_id: int) -> dict[str, Any]: ...

    def create_recurring_schedule(
        self,
        invoice_id: int,
        schedule_data: RecurringScheduleCreate,
    ) -> dict[str, Any]: ...

    def update_recurring_schedule(
        self,
        invoice_schedule_id: int,
        schedule_data: RecurringScheduleUpdate,
    ) -> dict[str, Any]: ...
