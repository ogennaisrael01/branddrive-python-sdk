from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ._utils import omit_none


@dataclass
class WalletFundData:
    """Request payload for funding a wallet."""

    amount: int | float

    def to_dict(self) -> dict[str, Any]:
        return {"amount": self.amount}


@dataclass
class WalletBusinessTransferData:
    """Request payload for a transfer to another business wallet."""

    to_wallet_id: int
    amount: int | float
    tx_pin: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "toWalletId": self.to_wallet_id,
            "amount": self.amount,
            "txPin": self.tx_pin,
        }


@dataclass
class WalletPersonalTransferData:
    """Request payload for a transfer to a personal wallet."""

    to_personal_wallet_id: int
    amount: int | float
    tx_pin: int
    narration: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "toPersonalWalletId": self.to_personal_wallet_id,
            "amount": self.amount,
            "txPin": self.tx_pin,
            "narration": self.narration,
        })


@dataclass
class WalletExternalTransferData:
    """Request payload for a transfer to an external bank account."""

    amount: int | float
    tx_pin: int
    account_number: str | int
    bank_code: str | int
    beneficiary_id: Optional[str] = None
    narration: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "amount": self.amount,
            "txPin": self.tx_pin,
            "accountNumber": self.account_number,
            "bankCode": self.bank_code,
            "beneficiaryId": self.beneficiary_id,
            "narration": self.narration,
        })
