from __future__ import annotations

from datetime import date
from typing import Any
from urllib.parse import quote

import httpx

from ..branddrive.exceptions import handle_api_exception
from ..dataclasses.invoices import (
    InvoiceCreate,
    InvoiceCreateSend,
    InvoiceUpdate,
    RecurringScheduleCreate,
    RecurringScheduleUpdate,
)
from ..dataclasses.products import ProcurementData, UpdateProcurementData


class Invoice:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")

    @staticmethod
    def _validate_date(name: str, value: date) -> None:
        """ Ensure that every date obj is in the future"""
        if value < date.today():
            raise ValueError(f"{name} cannot be less than now")

    @staticmethod
    def _path_id(name: str, value: int) -> str:
        Invoice._validate_id(name, value)
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    def _handle_binary_response(self, response: httpx.Response) -> bytes:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.content

    def create_invoice(self, invoice_data: InvoiceCreate) -> dict[str, Any]:
        """Create a new invoice."""
        response = self.client.request(
            "POST",
            "/api/v1/invoice",
            json=invoice_data.to_dict(),
        )
        return self._handle_response(response)

    def create_send_invoice(
        self,
        invoice_data: InvoiceCreateSend,
    ) -> dict[str, Any]:
        """Create an invoice and optionally send it to the customer's email."""
        if invoice_data.send and invoice_data.customer_id is None:
            raise ValueError("customer_id is required when send is True")

        response = self.client.request(
            "POST",
            "/api/v1/invoice",
            json=invoice_data.to_dict(),
        )
        return self._handle_response(response)

    def send_invoice(self, invoice_id: int) -> dict[str, Any]:
        """Send an invoice PDF to the associated customer."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "POST",
            f"/api/v1/invoice/pdf/{invoice_path_id}",
        )
        return self._handle_response(response)

    def list_invoices(
        self,
        currency_id: int = 0,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]:
        """List invoices with optional currency filtering and pagination."""
        for name, value in (
            ("currency_id", currency_id),
            ("limit", limit),
            ("offset", offset),
        ):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")

        if currency_id < 0:
            raise ValueError("currency_id must be greater than or equal to 0")
        if limit < 1:
            raise ValueError("limit must be greater than 0")
        if offset < 0:
            raise ValueError("offset must be greater than or equal to 0")

        response = self.client.request(
            "GET",
            "/api/v1/invoice",
            params={
                "currencyId": currency_id,
                "limit": limit,
                "offset": offset,
            },
        )
        return self._handle_response(response)

    def retrieve_invoice(self, invoice_id: int) -> dict[str, Any]:
        """Retrieve a single invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "GET",
            f"/api/v1/invoice/{invoice_path_id}",
        )
        return self._handle_response(response)

    def preview_invoice(self, invoice_id: int) -> bytes:
        """Download the PDF representation of an invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "GET",
            f"/api/v1/invoice/{invoice_path_id}/pdf",
        )
        return self._handle_binary_response(response)

    def update_invoice(
        self,
        invoice_id: int,
        invoice_data: InvoiceUpdate,
    ) -> dict[str, Any]:
        """Update an invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "PATCH",
            f"/api/v1/invoice/{invoice_path_id}",
            json=invoice_data.to_dict(),
        )
        return self._handle_response(response)

    def update_send_invoice(
        self,
        invoice_id: int,
        invoice_data: InvoiceUpdate,
    ) -> dict[str, Any]:
        """Update an invoice and send the PDF to the customer."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        payload = invoice_data.to_dict()
        payload["send"] = True
        response = self.client.request(
            "PATCH",
            f"/api/v1/invoice/{invoice_path_id}",
            json=payload,
        )
        return self._handle_response(response)

    def list_procurements(self, invoice_id: int) -> dict[str, Any]:
        """Get the product procurements associated with an invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "GET",
            f"/api/v1/invoice/{invoice_path_id}/procurement",
        )
        return self._handle_response(response)

    def add_procurement(
        self,
        invoice_id: int,
        procurement: ProcurementData,
    ) -> dict[str, Any]:
        """Add a product procurement to an invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "POST",
            f"/api/v1/invoice/{invoice_path_id}/procurement",
            json=procurement.to_dict(),
        )
        return self._handle_response(response)

    def update_procurement(
        self,
        invoice_id: int,
        procurement_id: int,
        procurement_data: UpdateProcurementData,
    ) -> dict[str, Any]:
        """Update a product procurement on an invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        procurement_path_id = self._path_id("procurement_id", procurement_id)
        response = self.client.request(
            "PATCH",
            f"/api/v1/invoice/{invoice_path_id}/procurement/{procurement_path_id}",
            json=procurement_data.to_dict(),
        )
        return self._handle_response(response)

    def delete_procurement(
        self,
        invoice_id: int,
        procurement_id: int,
    ) -> dict[str, Any]:
        """Remove a product procurement from an invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        procurement_path_id = self._path_id("procurement_id", procurement_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/invoice/{invoice_path_id}/procurement/{procurement_path_id}",
        )
        return self._handle_response(response)

    def delete_invoice(self, invoice_id: int) -> dict[str, Any]:
        """Delete an invoice."""
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/invoice/{invoice_path_id}",
        )
        return self._handle_response(response)

    def create_recurring_schedule(
        self,
        invoice_id: int,
        schedule_data: RecurringScheduleCreate,
    ) -> dict[str, Any]:
        """Create a recurring schedule for an invoice."""

        Invoice._validate_date("start_date", schedule_data.start_date)
        Invoice._validate_date("end_date", schedule_data.end_date)

        if schedule_data.specifically_on:
            Invoice._validate_date("specifically_on", schedule_data.specifically_on)
            
        invoice_path_id = self._path_id("invoice_id", invoice_id)
        response = self.client.request(
            "POST",
            f"/api/v1/invoice/{invoice_path_id}/schedule",
            json=schedule_data.to_dict(),
        )
        return self._handle_response(response)

    def update_recurring_schedule(
        self,
        invoice_schedule_id: int,
        schedule_data: RecurringScheduleUpdate,
    ) -> dict[str, Any]:
        """Update an invoice recurring schedule."""

        Invoice._validate_date("start_date", schedule_data.start_date)
        Invoice._validate_date("end_date", schedule_data.end_date)
        Invoice._validate_date("specifically_on", schedule_data.specifically_on)
        schedule_path_id = self._path_id(
            "invoice_schedule_id",
            invoice_schedule_id,
        )
        response = self.client.request(
            "PATCH",
            f"/api/v1/invoice/{schedule_path_id}/schedule",
            json=schedule_data.to_dict(),
        )
        return self._handle_response(response)
