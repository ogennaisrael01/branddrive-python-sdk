from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.dataclasses.payment_links import (
    PaymentLinkCategoryCreate,
    PaymentLinkCategoryData,
    PaymentLinkCreate,
    PaymentLinkPayData,
    PaymentLinkUpdate,
)
from branddrive.resources.payment_links import PaymentLink


@pytest.fixture
def payment_links_and_client():
    client = Mock(spec=httpx.Client)
    return PaymentLink(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": "Operation successful"},
    )


class TestPaymentLinkPayloads:
    def test_create_payload_omits_none_but_keeps_false(self):
        data = PaymentLinkCreate(
            is_amount_fixed=False,
            description="Donation",
            title="Support us",
            payment_link_path="support-us",
            categories="general",
            is_sub=False,
        )

        assert data.to_dict() == {
            "isAmountFixed": False,
            "description": "Donation",
            "title": "Support us",
            "paymentLinkPath": "support-us",
            "categories": "general",
            "isSub": False,
        }

    def test_update_payload_serializes_categories(self):
        data = PaymentLinkUpdate(
            is_amount_fixed=False,
            categories=[
                PaymentLinkCategoryData(
                    id=4,
                    amount=250,
                    title="Standard",
                )
            ],
        )

        assert data.to_dict() == {
            "isAmountFixed": False,
            "categories": [{"amount": 250, "title": "Standard", "id": 4}],
        }

    def test_payment_payload_uses_api_keys(self):
        data = PaymentLinkPayData(
            payment_link_code="abc123",
            amount=250,
            customer_email="customer@example.com",
            first_name="Amina",
            last_name="Eze",
            phone_number="08012345678",
        )

        assert data.to_dict() == {
            "paymentLinkCode": "abc123",
            "amount": 250,
            "customerEmail": "customer@example.com",
            "firstName": "Amina",
            "lastName": "Eze",
            "phoneNumber": "08012345678",
        }


class TestPaymentLink:
    def test_create_payment_link(self, payment_links_and_client):
        payment_links, client = payment_links_and_client
        client.request.return_value = make_response()
        data = PaymentLinkCreate(
            is_amount_fixed=True,
            description="Pay an invoice",
            title="Invoice payment",
            payment_link_path="invoice-payment",
            categories="invoice",
            redirect_url="https://example.com/thanks",
        )

        payment_links.create_payment_link(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/payment-link",
            json=data.to_dict(),
        )

    def test_list_links_and_payments(self, payment_links_and_client):
        payment_links, client = payment_links_and_client
        client.request.return_value = make_response()

        payment_links.list_payment_links()
        payment_links.list_payments()

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/payment-link",
        )
        assert client.request.call_args_list[1].args == (
            "GET",
            "/api/v1/payment-link/payment",
        )

    def test_pay(self, payment_links_and_client):
        payment_links, client = payment_links_and_client
        client.request.return_value = make_response()
        data = PaymentLinkPayData(
            payment_link_code="abc123",
            amount=250,
            customer_email="customer@example.com",
            first_name="Amina",
            last_name="Eze",
            phone_number="08012345678",
        )

        payment_links.pay(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/payment-link/pay",
            json=data.to_dict(),
        )

    def test_validate_code_is_url_encoded(self, payment_links_and_client):
        payment_links, client = payment_links_and_client
        client.request.return_value = make_response()

        payment_links.validate_payment_link("code/with space")

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/payment-link/code%2Fwith%20space/validate",
        )

    def test_update_and_delete_link(self, payment_links_and_client):
        payment_links, client = payment_links_and_client
        client.request.return_value = make_response()

        payment_links.update_payment_link(
            12,
            PaymentLinkUpdate(is_amount_fixed=False),
        )
        payment_links.delete_payment_link(12)

        assert client.request.call_args_list[0].args == (
            "PATCH",
            "/api/v1/payment-link/12",
        )
        assert client.request.call_args_list[0].kwargs == {
            "json": {"isAmountFixed": False}
        }
        assert client.request.call_args_list[1].args == (
            "DELETE",
            "/api/v1/payment-link/12",
        )

    def test_add_and_remove_category(self, payment_links_and_client):
        payment_links, client = payment_links_and_client
        client.request.return_value = make_response()

        payment_links.categories.add_category(
            12,
            PaymentLinkCategoryCreate(
                amount=750,
                title="Premium",
                description="Premium access",
            ),
        )
        payment_links.categories.remove_category(12, 7)

        assert client.request.call_args_list[0].args == (
            "POST",
            "/api/v1/payment-link/12/category",
        )
        assert client.request.call_args_list[0].kwargs == {
            "json": {
                "amount": 750,
                "title": "Premium",
                "description": "Premium access",
            }
        }
        assert client.request.call_args_list[1].args == (
            "DELETE",
            "/api/v1/payment-link/12/category/7",
        )

    def test_update_requires_at_least_one_field(self, payment_links_and_client):
        payment_links, client = payment_links_and_client

        with pytest.raises(ValueError, match="At least one"):
            payment_links.update_payment_link(12, PaymentLinkUpdate())

        client.request.assert_not_called()

    @pytest.mark.parametrize("amount", [0, -1, True, float("inf"), float("nan")])
    def test_invalid_pay_amount_is_rejected(
        self,
        payment_links_and_client,
        amount,
    ):
        payment_links, client = payment_links_and_client
        data = PaymentLinkPayData(
            payment_link_code="abc123",
            amount=amount,
            customer_email="customer@example.com",
            first_name="Amina",
            last_name="Eze",
            phone_number="08012345678",
        )

        with pytest.raises((TypeError, ValueError)):
            payment_links.pay(data)

        client.request.assert_not_called()

    def test_api_errors_are_raised(self, payment_links_and_client):
        payment_links, client = payment_links_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            payment_links.list_payment_links()
