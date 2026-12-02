from datetime import date
from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.dataclasses.purchase_orders import (
    PurchaseOrderCreate,
    PurchaseOrderPaymentCreate,
    PurchaseOrderProcurementCreate,
    PurchaseOrderProduct,
    PurchaseOrderUpdate,
)
from branddrive.resources.purchase_orders import PurchaseOrder


@pytest.fixture
def purchase_order_and_client():
    client = Mock(spec=httpx.Client)
    return PurchaseOrder(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": "Operation successful"},
    )


class TestPurchaseOrderPayloads:
    def test_create_payload_maps_dates_and_nested_products(self):
        procurement = PurchaseOrderProduct(
            product_id=22,
            add_stock=5,
            price=200,
        )
        data = PurchaseOrderCreate(
            branch_id=5,
            vendor_id=2,
            payment_methods="USSD",
            procurements=[procurement],
            title="Monthly stock",
            note="Restock",
            description="Monthly purchase",
            po_number=33,
            discount=12,
            due_date=date(2026, 12, 10),
            purchase_date=date(2026, 12, 1),
        )

        assert data.to_dict() == {
            "branchId": 5,
            "vendorId": 2,
            "paymentMethods": "USSD",
            "procurements": [procurement.to_dict()],
            "title": "Monthly stock",
            "note": "Restock",
            "description": "Monthly purchase",
            "PONumber": 33,
            "discount": 12,
            "dueDate": "2026-12-10",
            "purchaseDate": "2026-12-01",
        }

    def test_update_payload_omits_none_and_keeps_zero(self):
        assert PurchaseOrderUpdate(
            discount=0,
            note="",
        ).to_dict() == {
            "note": "",
            "discount": 0,
        }

    def test_procurement_and_payment_payloads(self):
        procurement = PurchaseOrderProcurementCreate(
            product_id=22,
            product_name="Notebook",
            product_cost=250.5,
            quantity=3,
        )
        payment = PurchaseOrderPaymentCreate(
            payment_date=date(2026, 12, 2),
            amount=0,
            payment_method="BANK TRANSFER",
            note="",
        )

        assert procurement.to_dict() == {
            "productId": 22,
            "productName": "Notebook",
            "productCost": 250.5,
            "quantity": 3,
        }
        assert payment.to_dict() == {
            "paymentDate": "2026-12-02",
            "amount": 0,
            "paymentMethod": "BANK TRANSFER",
            "note": "",
        }


class TestPurchaseOrder:
    def test_create_purchase_order(self, purchase_order_and_client):
        purchase_order, client = purchase_order_and_client
        data = PurchaseOrderCreate(
            branch_id=5,
            vendor_id=2,
            payment_methods="USSD",
            procurements=[],
            title="Monthly stock",
            note="Restock",
            description="Monthly purchase",
            po_number=33,
            discount=12,
            due_date=date(2026, 12, 10),
            purchase_date=date(2026, 12, 1),
        )
        response_body = {"purchaseOrder": {"id": 7}}
        client.request.return_value = make_response(201, response_body)

        result = purchase_order.create_purchase_order(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/purchase-order/",
            json=data.to_dict(),
        )
        assert result == response_body

    def test_list_purchase_orders_sends_filters(self, purchase_order_and_client):
        purchase_order, client = purchase_order_and_client
        client.request.return_value = make_response()

        purchase_order.list_purchase_orders(
            currency_id=107,
            branch_id=5,
            limit=20,
            offset=1,
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 31),
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/purchase-order",
            params={
                "currencyId": 107,
                "limit": 20,
                "offset": 1,
                "branchId": 5,
                "startDate": "2026-12-01",
                "endDate": "2026-12-31",
            },
        )

    @pytest.mark.parametrize(
        ("kwargs", "error"),
        [
            ({"currency_id": 0}, ValueError),
            ({"currency_id": True}, TypeError),
            ({"currency_id": 1, "branch_id": -1}, ValueError),
            ({"currency_id": 1, "limit": 0}, ValueError),
            ({"currency_id": 1, "offset": -1}, ValueError),
            ({"currency_id": 1, "limit": True}, TypeError),
        ],
    )
    def test_list_validates_inputs(
        self, purchase_order_and_client, kwargs, error
    ):
        purchase_order, client = purchase_order_and_client

        with pytest.raises(error):
            purchase_order.list_purchase_orders(**kwargs)

        client.request.assert_not_called()

    def test_retrieve_update_delete_purchase_order(
        self, purchase_order_and_client
    ):
        purchase_order, client = purchase_order_and_client
        client.request.return_value = make_response()

        purchase_order.retrieve_purchase_order(7)
        purchase_order.update_purchase_order(7, PurchaseOrderUpdate(note="Revised"))
        purchase_order.delete_purchase_order(7)

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/purchase-order/7",
        )
        assert client.request.call_args_list[1].args == (
            "PATCH",
            "/api/v1/purchase-order/7",
        )
        assert client.request.call_args_list[1].kwargs["json"] == {
            "note": "Revised"
        }
        assert client.request.call_args_list[2].args == (
            "DELETE",
            "/api/v1/purchase-order/7",
        )

    def test_procurement_operations(self, purchase_order_and_client):
        purchase_order, client = purchase_order_and_client
        client.request.return_value = make_response()
        procurement = PurchaseOrderProcurementCreate(
            product_id=22,
            product_name="Notebook",
            product_cost=250,
            quantity=3,
        )

        purchase_order.add_procurement(7, procurement)
        purchase_order.update_procurement(18)
        purchase_order.delete_procurement(18)

        assert client.request.call_args_list[0] == (
            (
                "POST",
                "/api/v1/purchase-order/7/procurement",
            ),
            {"json": procurement.to_dict()},
        )
        assert client.request.call_args_list[1].args == (
            "PATCH",
            "/api/v1/purchase-order/procurement/18",
        )
        assert client.request.call_args_list[2].args == (
            "DELETE",
            "/api/v1/purchase-order/procurement/18",
        )

    def test_record_and_delete_payment(self, purchase_order_and_client):
        purchase_order, client = purchase_order_and_client
        client.request.return_value = make_response()
        payment = PurchaseOrderPaymentCreate(
            payment_date=date(2026, 12, 2),
            amount=2500,
            payment_method="CASH PAYMENT",
            paid_from="Till",
            note="First installment",
        )

        purchase_order.record_payment(7, payment)
        purchase_order.delete_payment(7, 21)

        assert client.request.call_args_list[0] == (
            (
                "POST",
                "/api/v1/purchase-order/7/payment/record",
            ),
            {"json": payment.to_dict()},
        )
        assert client.request.call_args_list[1].args == (
            "DELETE",
            "/api/v1/purchase-order/7/payment/21",
        )

    def test_export_payments_returns_response_bytes(self, purchase_order_and_client):
        purchase_order, client = purchase_order_and_client
        client.request.return_value = httpx.Response(
            200,
            content=b"purchase-order-payments",
        )

        result = purchase_order.export_payments()

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/purchase-order/export",
        )
        assert result == b"purchase-order-payments"

    @pytest.mark.parametrize("purchase_order_id", [True, "7", 0, -1])
    def test_invalid_purchase_order_ids_are_rejected(
        self,
        purchase_order_and_client,
        purchase_order_id,
    ):
        purchase_order, client = purchase_order_and_client

        with pytest.raises((TypeError, ValueError)):
            purchase_order.retrieve_purchase_order(purchase_order_id)

        client.request.assert_not_called()

    def test_api_errors_are_raised(self, purchase_order_and_client):
        purchase_order, client = purchase_order_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            purchase_order.list_purchase_orders(currency_id=1)
