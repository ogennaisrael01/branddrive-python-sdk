from unittest.mock import Mock

import httpx
import pytest

from datetime import date, timedelta

from branddrive.resources.invoices import (
    Invoice,
    InvoiceCreate,
    InvoiceCreateSend,
    InvoiceUpdate,
    RecurringScheduleCreate,
    RecurringScheduleUpdate,
)
from branddrive.dataclasses.products import ProcurementData, UpdateProcurementData


@pytest.fixture
def invoice_and_client():
    client = Mock(spec=httpx.Client)
    return Invoice(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": True, "data": []},
    )


class TestListInvoices:
    def test_returns_invoices_with_filters_and_pagination(
        self, invoice_and_client
    ):
        invoice, client = invoice_and_client
        response_body = {
            "status": True,
            "data": [{"id": 123, "invoiceName": "Website work"}],
        }
        client.request.return_value = make_response(200, response_body)

        result = invoice.list_invoices(
            currency_id=1,
            limit=25,
            offset=5,
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/invoice",
            params={
                "currencyId": 1,
                "limit": 25,
                "offset": 5,
            },
        )
        assert result == response_body

    def test_uses_default_pagination_and_no_currency_filter(
        self, invoice_and_client
    ):
        invoice, client = invoice_and_client
        client.request.return_value = make_response()

        result = invoice.list_invoices()

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/invoice",
            params={
                "currencyId": 0,
                "limit": 10,
                "offset": 0,
            },
        )
        assert result == {"status": True, "data": []}

    @pytest.mark.parametrize("name,value", [
        ("currency_id", -1),
        ("limit", 0),
        ("offset", -1),
    ])
    def test_rejects_out_of_range_values(
        self, invoice_and_client, name, value
    ):
        invoice, client = invoice_and_client
        kwargs = {name: value}

        with pytest.raises(ValueError):
            invoice.list_invoices(**kwargs)

        client.request.assert_not_called()

    @pytest.mark.parametrize("name,value", [
        ("currency_id", "1"),
        ("limit", True),
        ("offset", 1.5),
    ])
    def test_rejects_non_integer_values(
        self, invoice_and_client, name, value
    ):
        invoice, client = invoice_and_client
        kwargs = {name: value}

        with pytest.raises(TypeError):
            invoice.list_invoices(**kwargs)

        client.request.assert_not_called()


class TestInvoicePayloads:
    def test_invoice_create_serializes_dates_and_product_procurements(self):
        procurement = ProcurementData(
            product_id=7,
            description="Laptop",
            price=500,
            quantity=2,
            is_tax_added=True,
            tax=50,
        )
        data = InvoiceCreate(
            branch_id=1,
            issued_at=date(2026, 11, 27),
            due_at=date(2026, 12, 27),
            currency="NGN",
            customer_id=3,
            invoice_name="November invoice",
            procurements=[procurement],
        )

        payload = data.to_dict()

        assert payload["issuedAt"] == "2026-11-27"
        assert payload["dueAt"] == "2026-12-27"
        assert payload["customerId"] == 3
        assert payload["procurements"] == [procurement.to_dict()]

    def test_invoice_payload_omits_none_but_keeps_empty_values(self):
        data = InvoiceCreate(
            branch_id=1,
            issued_at=date(2026, 11, 27),
            due_at=date(2026, 12, 27),
            currency="NGN",
            customer_id=3,
            invoice_name="November invoice",
            procurements=[],
            payment_methods=[],
        )

        payload = data.to_dict()

        assert payload["procurements"] == []
        assert payload["paymentMethods"] == []
        assert "description" not in payload
        assert "SONumber" not in payload

    def test_invoice_create_send_omits_none_and_keeps_false(self):
        payload = InvoiceCreateSend(branch_id=1).to_dict()

        assert payload == {"branchId": 1, "send": False}

    def test_update_procurement_serializes_only_supplied_fields(self):
        data = UpdateProcurementData(
            description="Updated laptop",
            quantity=3,
        )

        assert data.to_dict() == {
            "description": "Updated laptop",
            "quantity": 3,
        }


class TestInvoiceOperations:
    def test_create_invoice(self, invoice_and_client):
        invoice, client = invoice_and_client
        procurement = ProcurementData(7, "Laptop", 500, 2)
        data = InvoiceCreate(
            branch_id=1,
            issued_at=date(2026, 11, 27),
            due_at=date(2026, 12, 27),
            currency="NGN",
            customer_id=3,
            invoice_name="November invoice",
            procurements=[procurement],
        )
        client.request.return_value = make_response(201)

        result = invoice.create_invoice(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/invoice",
            json=data.to_dict(),
        )
        assert result == {"status": True, "data": []}

    def test_create_send_requires_customer_when_sending(
        self, invoice_and_client
    ):
        invoice, client = invoice_and_client
        data = InvoiceCreateSend(branch_id=1, send=True)

        with pytest.raises(ValueError, match="customer_id is required"):
            invoice.create_send_invoice(data)

        client.request.assert_not_called()

    def test_send_invoice(self, invoice_and_client):
        invoice, client = invoice_and_client
        client.request.return_value = make_response(200)

        result = invoice.send_invoice(123)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/invoice/pdf/123",
        )
        assert result == {"status": True, "data": []}

    def test_preview_invoice_returns_pdf_bytes(self, invoice_and_client):
        invoice, client = invoice_and_client
        client.request.return_value = httpx.Response(
            200,
            content=b"%PDF-test",
        )

        result = invoice.preview_invoice(123)

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/invoice/123/pdf",
        )
        assert result == b"%PDF-test"

    def test_retrieve_and_update_invoice(self, invoice_and_client):
        invoice, client = invoice_and_client
        client.request.return_value = make_response(200)
        data = InvoiceUpdate(
            branch_id=1,
            send=False,
            invoice_name="Updated invoice",
        )

        invoice.retrieve_invoice(123)
        invoice.update_invoice(123, data)

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/invoice/123",
        )
        assert client.request.call_args_list[1].args == (
            "PATCH",
            "/api/v1/invoice/123",
        )
        assert client.request.call_args_list[1].kwargs["json"]["send"] is False

    def test_update_send_invoice_forces_send(self, invoice_and_client):
        invoice, client = invoice_and_client
        client.request.return_value = make_response(200)
        data = InvoiceUpdate(branch_id=1, send=False)

        invoice.update_send_invoice(123, data)

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/invoice/123",
            json=data.to_dict() | {"send": True},
        )

    def test_procurement_operations(self, invoice_and_client):
        invoice, client = invoice_and_client
        client.request.return_value = make_response(200)
        procurement = ProcurementData(7, "Laptop", 500, 2)
        update = UpdateProcurementData(quantity=3)

        invoice.list_procurements(123)
        invoice.add_procurement(123, procurement)
        invoice.update_procurement(123, 45, update)
        invoice.delete_procurement(123, 45)

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/invoice/123/procurement",
        )
        assert client.request.call_args_list[1].args == (
            "POST",
            "/api/v1/invoice/123/procurement",
        )
        assert client.request.call_args_list[2].args == (
            "PATCH",
            "/api/v1/invoice/123/procurement/45",
        )
        assert client.request.call_args_list[3].args == (
            "DELETE",
            "/api/v1/invoice/123/procurement/45",
        )

    def test_delete_invoice(self, invoice_and_client):
        invoice, client = invoice_and_client
        client.request.return_value = make_response(200)

        invoice.delete_invoice(123)

        client.request.assert_called_once_with(
            "DELETE",
            "/api/v1/invoice/123",
        )

    def test_recurring_schedule_operations(self, invoice_and_client):
        invoice, client = invoice_and_client
        client.request.return_value = make_response(200)
        start_date = date.today() + timedelta(days=30)
        end_date = date.today() + timedelta(days=395)
        create = RecurringScheduleCreate(
            start_date=start_date,
            end_date=end_date,
            frequency="MONTHLY",
        )
        update = RecurringScheduleUpdate(
            start_date=start_date,
            end_date=end_date,
            frequency="MONTHLY",
            specifically_on=start_date + timedelta(days=14),
        )

        invoice.create_recurring_schedule(123, create)
        invoice.update_recurring_schedule(45, update)

        assert client.request.call_args_list[0].args == (
            "POST",
            "/api/v1/invoice/123/schedule",
        )
        assert client.request.call_args_list[1].args == (
            "PATCH",
            "/api/v1/invoice/45/schedule",
        )

    @pytest.mark.parametrize("method_name", [
        "retrieve_invoice",
        "preview_invoice",
        "delete_invoice",
        "send_invoice",
    ])
    def test_invoice_id_validation(self, invoice_and_client, method_name):
        invoice, client = invoice_and_client

        with pytest.raises(TypeError):
            getattr(invoice, method_name)(True)

        client.request.assert_not_called()
