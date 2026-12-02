from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.dataclasses.pos import (
    POSCreate,
    POSPaymentProcurement,
    POSProcurement,
    POSProcurementUpdate,
    POSProductProcurement,
    POSVoidData,
    PosUpdate,
)
from branddrive.resources.pos import POS


@pytest.fixture
def pos_and_client():
    client = Mock(spec=httpx.Client)
    return POS(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": "Operation successful"},
    )


class TestPOS:
    def test_create_pos_preserves_empty_procurements(self):
        data = POSCreate(
            customer_id=2,
            mode_of_payment="CASH",
            discount=0,
            tax=0.0,
            branch_id=4,
            procurements=[],
        )

        assert data.to_dict()["procurements"] == []

    def test_create_pos_posts_payload(self, pos_and_client):
        pos, client = pos_and_client
        data = POSCreate(
            customer_id=2,
            mode_of_payment="CASH",
            discount=0,
            tax=0.0,
            branch_id=4,
            procurements=[POSProcurement(id=8)],
        )
        client.request.return_value = make_response(201)

        result = pos.create_pos(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/pos",
            json=data.to_dict(),
        )
        assert result["status"] == "Operation successful"

    def test_add_payment_uses_pos_payment_path(self, pos_and_client):
        pos, client = pos_and_client
        procurement = POSPaymentProcurement(
            amount=100,
            category_id=3,
            description="Cash payment",
        )
        client.request.return_value = make_response()

        pos.add_payment(12, [procurement])

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/pos/12/payment",
            json={"procurements": [procurement.to_dict()]},
        )

    def test_add_product_procurement_sends_product_ids(self, pos_and_client):
        pos, client = pos_and_client
        procurements = [
            POSProductProcurement(product_id=21, quantity=2),
            POSProductProcurement(product_id=22, quantity=1),
        ]
        client.request.return_value = make_response()

        pos.add_product_procurement(12, procurements)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/pos/12/procurement",
            json={
                "procurements": [
                    {"productId": 21, "quantity": 2},
                    {"productId": 22, "quantity": 1},
                ]
            },
        )

    def test_add_service_procurement_sends_service_id(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.add_service_procurement(
            12,
            [POSProductProcurement(service_id=5, quantity=3)],
        )

        assert client.request.call_args.args == (
            "POST",
            "/api/v1/pos/12/procurement",
        )
        assert client.request.call_args.kwargs["json"] == {
            "procurements": [{"serviceId": 5, "quantity": 3}]
        }

    def test_send_to_kitchen(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.send_to_kitchen(12)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/pos/kitchen",
            json={"posId": 12},
        )

    def test_list_pos_filters_and_paginates(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.list_pos(offset=10, limit=20, branch_id=4)

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/pos",
            params={
                "offset": 10,
                "type": "closed",
                "limit": 20,
                "branchId": 4,
            },
        )

    @pytest.mark.parametrize(
        ("pos_id", "customer_name"),
        [(12, None), (None, "Amina")],
    )
    def test_retrieve_pos_accepts_one_lookup_filter(
        self,
        pos_and_client,
        pos_id,
        customer_name,
    ):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.retrieve_pos(pos_id=pos_id, customer_name=customer_name)

        expected_params = (
            {"posId": pos_id}
            if pos_id is not None
            else {"custName": customer_name}
        )
        client.request.assert_called_once_with(
            "GET",
            "/api/v1/pos/getBy",
            params=expected_params,
        )

    def test_retrieve_pos_requires_exactly_one_filter(self, pos_and_client):
        pos, client = pos_and_client

        with pytest.raises(ValueError, match="exactly one"):
            pos.retrieve_pos()
        with pytest.raises(ValueError, match="exactly one"):
            pos.retrieve_pos(pos_id=12, customer_name="Amina")

        client.request.assert_not_called()

    def test_customer_view(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.customer_view(12)

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/pos/12/customer/view",
        )

    def test_kitchen_list_sends_filters(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.kitchen_list("2026-12-01", "2026-12-02", "table 4")

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/pos/kitchen",
            json={
                "startDate": "2026-12-01",
                "endDate": "2026-12-02",
                "search": "table 4",
            },
        )

    def test_update_pos_patches_only_supplied_fields(self, pos_and_client):
        pos, client = pos_and_client
        data = PosUpdate(discount=15, table_id=3)
        client.request.return_value = make_response()

        pos.update_pos(12, data)

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/pos/12",
            json={"discount": 15, "tableId": 3},
        )

    def test_void_pos_sends_optional_fields(self, pos_and_client):
        pos, client = pos_and_client
        data = POSVoidData(customer_id=2, has_tax=True)
        client.request.return_value = make_response()

        pos.void_pos(12, data)

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/pos/12/void",
            json={"customerId": 2, "hasTax": True},
        )

    def test_void_pos_serializes_nested_procurements_and_omits_none(self):
        payload = POSVoidData(
            procurements=[POSPaymentProcurement(amount=0)],
        ).to_dict()

        assert payload == {"procurements": [{"amount": 0}]}

    def test_update_procurement(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.update_procurement(8, POSProcurementUpdate(quantity=4))

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/pos/procurement/8",
            json={"quantity": 4},
        )

    def test_toggle_kitchen(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.toggle_kitchen(12, 8)

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/pos/12/procurement/8/kitchen/toggle",
        )

    def test_delete_pos_bulk(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.delete_pos([12, 13])

        client.request.assert_called_once_with(
            "DELETE",
            "/api/v1/pos",
            json={"posIds": [12, 13]},
        )

    def test_delete_procurements_bulk(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.delete_procurements([8, 9])

        client.request.assert_called_once_with(
            "DELETE",
            "/api/v1/pos/procurement",
            json={"procurementIds": [8, 9]},
        )

    def test_delete_payment(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = make_response()

        pos.delete_payment(12, 20)

        client.request.assert_called_once_with(
            "DELETE",
            "/api/v1/pos/12/payment/20",
        )

    def test_api_errors_are_raised(self, pos_and_client):
        pos, client = pos_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            pos.customer_view(12)

    @pytest.mark.parametrize("pos_id", [True, "12", 0, -1])
    def test_invalid_pos_ids_are_rejected(self, pos_and_client, pos_id):
        pos, client = pos_and_client

        with pytest.raises((TypeError, ValueError)):
            pos.customer_view(pos_id)

        client.request.assert_not_called()

    def test_product_procurement_requires_one_product_or_service_id(self):
        with pytest.raises(ValueError, match="exactly one"):
            POSProductProcurement(quantity=1).to_dict()
        with pytest.raises(ValueError, match="exactly one"):
            POSProductProcurement(
                product_id=2,
                service_id=3,
                quantity=1,
            ).to_dict()
