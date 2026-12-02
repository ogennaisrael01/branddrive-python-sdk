from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.dataclasses.wallets import (
    WalletBusinessTransferData,
    WalletExternalTransferData,
    WalletFundData,
    WalletPersonalTransferData,
)
from branddrive.resources.wallets import Wallet


@pytest.fixture
def wallet_and_client():
    client = Mock(spec=httpx.Client)
    return Wallet(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": "Operation successful"},
    )


class TestWalletPayloads:
    def test_transfer_payloads_map_api_fields(self):
        assert WalletFundData(amount=10).to_dict() == {"amount": 10}
        assert WalletBusinessTransferData(
            to_wallet_id=3,
            amount=10,
            tx_pin=1234,
        ).to_dict() == {
            "toWalletId": 3,
            "amount": 10,
            "txPin": 1234,
        }
        assert WalletPersonalTransferData(
            to_personal_wallet_id=5,
            amount=10,
            tx_pin=1234,
        ).to_dict() == {
            "toPersonalWalletId": 5,
            "amount": 10,
            "txPin": 1234,
        }
        assert WalletExternalTransferData(
            amount=10,
            tx_pin=1234,
            account_number="0012345678",
            bank_code="001",
            beneficiary_id="beneficiary-1",
        ).to_dict() == {
            "amount": 10,
            "txPin": 1234,
            "accountNumber": "0012345678",
            "bankCode": "001",
            "beneficiaryId": "beneficiary-1",
        }


class TestWallet:
    def test_wallet_and_transaction_getters(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.return_value = make_response()

        wallet.get_wallet_details(3)
        wallet.get_wallet_transactions(3)
        wallet.get_transaction_details(3, 10)

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/wallet/3",
        )
        assert client.request.call_args_list[1].args == (
            "GET",
            "/api/v1/wallet/3/transaction",
        )
        assert client.request.call_args_list[2].args == (
            "GET",
            "/api/v1/wallet/3/transaction/10",
        )

    def test_fund_wallet(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.return_value = make_response()

        wallet.fund_wallet(3, WalletFundData(amount=2500))

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/wallet/3/fund",
            json={"amount": 2500},
        )

    def test_transfer_to_business_wallet(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.return_value = make_response()
        data = WalletBusinessTransferData(
            to_wallet_id=4,
            amount=5000.5,
            tx_pin=1234,
        )

        wallet.transfer_to_business_wallet(3, data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/wallet/3/transfer/business",
            json=data.to_dict(),
        )

    def test_transfer_to_personal_wallet(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.return_value = make_response()
        data = WalletPersonalTransferData(
            to_personal_wallet_id=8,
            amount=500,
            tx_pin=1234,
            narration="Reimbursement",
        )

        wallet.transfer_to_personal_wallet(3, data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/wallet/3/transfer/personal",
            json={
                "toPersonalWalletId": 8,
                "amount": 500,
                "txPin": 1234,
                "narration": "Reimbursement",
            },
        )

    def test_transfer_to_external_bank_account(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.return_value = make_response()
        data = WalletExternalTransferData(
            amount=1000,
            tx_pin=1234,
            account_number="0012345678",
            bank_code="001",
            beneficiary_id="beneficiary-1",
            narration="Invoice payment",
        )

        wallet.transfer_to_external_bank_account(3, data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/wallet/3/transfer/external",
            json=data.to_dict(),
        )

    def test_export_and_receipt_return_bytes(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.side_effect = [
            httpx.Response(200, content=b"wallet-transactions"),
            httpx.Response(200, content=b"debit-receipt"),
        ]

        exported = wallet.export_wallet_transactions(3)
        receipt = wallet.get_debit_transaction_receipt(10)

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/wallet/3/transaction/export",
        )
        assert client.request.call_args_list[1].args == (
            "GET",
            "/api/v1/wallet/transaction/10/receipt",
        )
        assert exported == b"wallet-transactions"
        assert receipt == b"debit-receipt"

    def test_get_platform_charges(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.return_value = make_response()

        wallet.get_platform_charges(2500)

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/wallet/transaction/fees/2500",
        )

    @pytest.mark.parametrize("wallet_id", [True, "3", 0, -1])
    def test_invalid_wallet_id_is_rejected(self, wallet_and_client, wallet_id):
        wallet, client = wallet_and_client

        with pytest.raises((TypeError, ValueError)):
            wallet.get_wallet_details(wallet_id)

        client.request.assert_not_called()

    @pytest.mark.parametrize("amount", [0, -1, True, float("inf"), float("nan")])
    def test_invalid_funding_amount_is_rejected(self, wallet_and_client, amount):
        wallet, client = wallet_and_client

        with pytest.raises((TypeError, ValueError)):
            wallet.fund_wallet(3, WalletFundData(amount=amount))

        client.request.assert_not_called()

    def test_invalid_transfer_pin_is_rejected(self, wallet_and_client):
        wallet, client = wallet_and_client
        data = WalletBusinessTransferData(
            to_wallet_id=4,
            amount=500,
            tx_pin=True,
        )

        with pytest.raises(TypeError, match="tx_pin"):
            wallet.transfer_to_business_wallet(3, data)

        client.request.assert_not_called()

    def test_invalid_bank_fields_are_rejected(self, wallet_and_client):
        wallet, client = wallet_and_client
        data = WalletExternalTransferData(
            amount=500,
            tx_pin=1234,
            account_number=" ",
            bank_code="001",
        )

        with pytest.raises(ValueError, match="account_number"):
            wallet.transfer_to_external_bank_account(3, data)

        client.request.assert_not_called()

    def test_api_errors_are_raised(self, wallet_and_client):
        wallet, client = wallet_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            wallet.get_wallet_details(3)
