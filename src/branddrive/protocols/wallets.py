from __future__ import annotations

from typing import Any, Protocol

from ..dataclasses.wallets import (
    WalletBusinessTransferData,
    WalletExternalTransferData,
    WalletFundData,
    WalletPersonalTransferData,
)


class _WalletAPI(Protocol):
    def get_wallet_details(self, wallet_id: int) -> dict[str, Any]: ...

    def get_transaction_details(
        self,
        wallet_id: int,
        transaction_id: int,
    ) -> dict[str, Any]: ...

    def get_wallet_transactions(self, wallet_id: int) -> dict[str, Any]: ...

    def export_wallet_transactions(self, wallet_id: int) -> bytes: ...

    def fund_wallet(
        self,
        wallet_id: int,
        funding_data: WalletFundData,
    ) -> dict[str, Any]: ...

    def transfer_to_business_wallet(
        self,
        wallet_id: int,
        transfer_data: WalletBusinessTransferData,
    ) -> dict[str, Any]: ...

    def transfer_to_personal_wallet(
        self,
        wallet_id: int,
        transfer_data: WalletPersonalTransferData,
    ) -> dict[str, Any]: ...

    def transfer_to_external_bank_account(
        self,
        wallet_id: int,
        transfer_data: WalletExternalTransferData,
    ) -> dict[str, Any]: ...

    def get_platform_charges(self, amount: int) -> dict[str, Any]: ...

    def get_debit_transaction_receipt(self, transaction_id: int) -> bytes: ...
