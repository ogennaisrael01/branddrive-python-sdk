from __future__ import annotations

import math
from typing import Any
from urllib.parse import quote

import httpx

from ..exceptions import handle_api_exception
from ..dataclasses.wallets import (
    WalletBusinessTransferData,
    WalletExternalTransferData,
    WalletFundData,
    WalletPersonalTransferData,
)


class Wallet:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _path_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    @staticmethod
    def _validate_amount(amount: int | float) -> None:
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("amount must be a number")
        if isinstance(amount, float) and not math.isfinite(amount):
            raise ValueError("amount must be finite")
        if amount <= 0:
            raise ValueError("amount must be greater than 0")

    @staticmethod
    def _validate_tx_pin(tx_pin: int) -> None:
        if isinstance(tx_pin, bool) or not isinstance(tx_pin, int):
            raise TypeError("tx_pin must be an integer")

    @staticmethod
    def _validate_bank_field(name: str, value: str | int) -> None:
        if isinstance(value, bool) or not isinstance(value, (str, int)):
            raise TypeError(f"{name} must be a string or integer")
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"{name} must not be empty")
        if isinstance(value, int) and value < 1:
            raise ValueError(f"{name} must be greater than 0")

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    def _handle_binary_response(self, response: httpx.Response) -> bytes:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.content

    def get_wallet_details(self, wallet_id: int) -> dict[str, Any]:
        """Get wallet details."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        response = self.client.request(
            "GET",
            f"/api/v1/wallet/{wallet_path_id}",
        )
        return self._handle_response(response)

    def get_transaction_details(
        self,
        wallet_id: int,
        transaction_id: int,
    ) -> dict[str, Any]:
        """Get transaction details for a wallet."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        transaction_path_id = self._path_id(
            "transaction_id",
            transaction_id,
        )
        response = self.client.request(
            "GET",
            f"/api/v1/wallet/{wallet_path_id}/transaction/{transaction_path_id}",
        )
        return self._handle_response(response)

    def get_wallet_transactions(self, wallet_id: int) -> dict[str, Any]:
        """Get transactions for a wallet."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        response = self.client.request(
            "GET",
            f"/api/v1/wallet/{wallet_path_id}/transaction",
        )
        return self._handle_response(response)

    def export_wallet_transactions(self, wallet_id: int) -> bytes:
        """Export transactions for a wallet."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        response = self.client.request(
            "GET",
            f"/api/v1/wallet/{wallet_path_id}/transaction/export",
        )
        return self._handle_binary_response(response)

    def fund_wallet(
        self,
        wallet_id: int,
        funding_data: WalletFundData,
    ) -> dict[str, Any]:
        """Fund a wallet."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        self._validate_amount(funding_data.amount)
        response = self.client.request(
            "POST",
            f"/api/v1/wallet/{wallet_path_id}/fund",
            json=funding_data.to_dict(),
        )
        return self._handle_response(response)

    def transfer_to_business_wallet(
        self,
        wallet_id: int,
        transfer_data: WalletBusinessTransferData,
    ) -> dict[str, Any]:
        """Transfer funds to another business wallet."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        self._path_id("to_wallet_id", transfer_data.to_wallet_id)
        self._validate_amount(transfer_data.amount)
        self._validate_tx_pin(transfer_data.tx_pin)
        response = self.client.request(
            "POST",
            f"/api/v1/wallet/{wallet_path_id}/transfer/business",
            json=transfer_data.to_dict(),
        )
        return self._handle_response(response)

    def transfer_to_personal_wallet(
        self,
        wallet_id: int,
        transfer_data: WalletPersonalTransferData,
    ) -> dict[str, Any]:
        """Transfer funds to a personal wallet."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        self._path_id(
            "to_personal_wallet_id",
            transfer_data.to_personal_wallet_id,
        )
        self._validate_amount(transfer_data.amount)
        self._validate_tx_pin(transfer_data.tx_pin)
        response = self.client.request(
            "POST",
            f"/api/v1/wallet/{wallet_path_id}/transfer/personal",
            json=transfer_data.to_dict(),
        )
        return self._handle_response(response)

    def transfer_to_external_bank_account(
        self,
        wallet_id: int,
        transfer_data: WalletExternalTransferData,
    ) -> dict[str, Any]:
        """Transfer funds to an external bank account."""
        wallet_path_id = self._path_id("wallet_id", wallet_id)
        self._validate_amount(transfer_data.amount)
        self._validate_tx_pin(transfer_data.tx_pin)
        self._validate_bank_field(
            "account_number",
            transfer_data.account_number,
        )
        self._validate_bank_field("bank_code", transfer_data.bank_code)
        if transfer_data.beneficiary_id is not None:
            if not isinstance(transfer_data.beneficiary_id, str):
                raise TypeError("beneficiary_id must be a string")
            if not transfer_data.beneficiary_id.strip():
                raise ValueError("beneficiary_id must not be empty")
        response = self.client.request(
            "POST",
            f"/api/v1/wallet/{wallet_path_id}/transfer/external",
            json=transfer_data.to_dict(),
        )
        return self._handle_response(response)

    def get_platform_charges(self, amount: int) -> dict[str, Any]:
        """Get platform charges for a transaction amount."""
        amount_path = self._path_id("amount", amount)
        response = self.client.request(
            "GET",
            f"/api/v1/wallet/transaction/fees/{amount_path}",
        )
        return self._handle_response(response)

    def get_debit_transaction_receipt(self, transaction_id: int) -> bytes:
        """Download a debit transaction receipt."""
        transaction_path_id = self._path_id(
            "transaction_id",
            transaction_id,
        )
        response = self.client.request(
            "GET",
            f"/api/v1/wallet/transaction/{transaction_path_id}/receipt",
        )
        return self._handle_binary_response(response)
