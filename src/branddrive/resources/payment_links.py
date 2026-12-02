from __future__ import annotations

import math
from typing import Any
from urllib.parse import quote

import httpx

from ..exceptions import handle_api_exception
from ..dataclasses.payment_links import (
    PaymentLinkCategoryCreate,
    PaymentLinkCategoryData,
    PaymentLinkCreate,
    PaymentLinkPayData,
    PaymentLinkSubscriptionDuration,
    PaymentLinkUpdate,
)


class _PaymentLinkResource:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    @staticmethod
    def _validate_string(name: str, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string")
        if not value.strip():
            raise ValueError(f"{name} must not be empty")

    @staticmethod
    def _validate_amount(amount: int | float) -> None:
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("amount must be a number")
        if isinstance(amount, float) and not math.isfinite(amount):
            raise ValueError("amount must be finite")
        if amount <= 0:
            raise ValueError("amount must be greater than 0")

    @staticmethod
    def _validate_subscription_duration(
        duration: PaymentLinkSubscriptionDuration | None,
    ) -> None:
        allowed = {"MONTHLY", "YEARLY", "HOURLY", "DAILY"}
        if duration is None:
            return
        if not isinstance(duration, str):
            raise TypeError("sub_duration must be a string")
        if duration not in allowed:
            raise ValueError("sub_duration must be MONTHLY, YEARLY, HOURLY, or DAILY")

    def _validate_category_data(self, category: PaymentLinkCategoryData) -> None:
        if category.amount is not None:
            self._validate_amount(category.amount)
        if category.title is not None:
            self._validate_string("category title", category.title)
        if category.description is not None and not isinstance(
            category.description,
            str,
        ):
            raise TypeError("category description must be a string")
        if category.id is not None:
            self._validate_id("category_id", category.id)

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()


class PaymentLinkCategory(_PaymentLinkResource):
    def add_category(
        self,
        payment_link_id: int,
        category_data: PaymentLinkCategoryCreate,
    ) -> dict[str, Any]:
        """Add a priced category to a payment link."""
        payment_link_path_id = self._validate_id(
            "payment_link_id",
            payment_link_id,
        )
        self._validate_amount(category_data.amount)
        self._validate_string("title", category_data.title)
        if category_data.description is not None and not isinstance(
            category_data.description,
            str,
        ):
            raise TypeError("description must be a string")
        response = self.client.request(
            "POST",
            f"/api/v1/payment-link/{payment_link_path_id}/category",
            json=category_data.to_dict(),
        )
        return self._handle_response(response)

    def remove_category(
        self,
        payment_link_id: int,
        category_id: int,
    ) -> dict[str, Any]:
        """Remove a category from a payment link."""
        payment_link_path_id = self._validate_id(
            "payment_link_id",
            payment_link_id,
        )
        category_path_id = self._validate_id("category_id", category_id)
        response = self.client.request(
            "DELETE",
            f"/api/v1/payment-link/{payment_link_path_id}/category/{category_path_id}",
        )
        return self._handle_response(response)


class PaymentLink(_PaymentLinkResource):
    def __init__(self, client: httpx.Client) -> None:
        super().__init__(client)
        self.categories = PaymentLinkCategory(client)

    def create_payment_link(
        self,
        payment_link_data: PaymentLinkCreate,
    ) -> dict[str, Any]:
        """Create a payment link."""
        for name, value in (
            ("description", payment_link_data.description),
            ("title", payment_link_data.title),
            ("payment_link_path", payment_link_data.payment_link_path),
            ("categories", payment_link_data.categories),
        ):
            self._validate_string(name, value)
        if not isinstance(payment_link_data.is_amount_fixed, bool):
            raise TypeError("is_amount_fixed must be a boolean")
        if payment_link_data.is_sub is not None and not isinstance(
            payment_link_data.is_sub,
            bool,
        ):
            raise TypeError("is_sub must be a boolean")
        if payment_link_data.sub_interval is not None:
            self._validate_id("sub_interval", payment_link_data.sub_interval)
        self._validate_subscription_duration(payment_link_data.sub_duration)
        for name, value in (
            ("redirect_url", payment_link_data.redirect_url),
            ("bg_image", payment_link_data.bg_image),
        ):
            if value is not None and not isinstance(value, str):
                raise TypeError(f"{name} must be a string")
        response = self.client.request(
            "POST",
            "/api/v1/payment-link",
            json=payment_link_data.to_dict(),
        )
        return self._handle_response(response)

    def list_payment_links(self) -> dict[str, Any]:
        """Get all payment links."""
        response = self.client.request(
            "GET",
            "/api/v1/payment-link",
        )
        return self._handle_response(response)

    def list_payments(self) -> dict[str, Any]:
        """Get all payments made through payment links."""
        response = self.client.request(
            "GET",
            "/api/v1/payment-link/payment",
        )
        return self._handle_response(response)

    def pay(self, payment_data: PaymentLinkPayData) -> dict[str, Any]:
        """Submit a payment through a payment link."""
        for name, value in (
            ("payment_link_code", payment_data.payment_link_code),
            ("customer_email", payment_data.customer_email),
            ("first_name", payment_data.first_name),
            ("last_name", payment_data.last_name),
            ("phone_number", payment_data.phone_number),
        ):
            self._validate_string(name, value)
        self._validate_amount(payment_data.amount)
        response = self.client.request(
            "POST",
            "/api/v1/payment-link/pay",
            json=payment_data.to_dict(),
        )
        return self._handle_response(response)

    def validate_payment_link(self, code: str) -> dict[str, Any]:
        """Validate a payment link using its secret code."""
        self._validate_string("code", code)
        code_path = quote(code, safe="")
        response = self.client.request(
            "GET",
            f"/api/v1/payment-link/{code_path}/validate",
        )
        return self._handle_response(response)

    def update_payment_link(
        self,
        payment_link_id: int,
        payment_link_data: PaymentLinkUpdate,
    ) -> dict[str, Any]:
        """Update a payment link."""
        payment_link_path_id = self._validate_id(
            "payment_link_id",
            payment_link_id,
        )
        payload = payment_link_data.to_dict()
        if not payload:
            raise ValueError("At least one payment link field must be provided")
        for name, value in (
            ("description", payment_link_data.description),
            ("title", payment_link_data.title),
            ("payment_link_path", payment_link_data.payment_link_path),
        ):
            if value is not None:
                self._validate_string(name, value)
        for name, value in (
            ("redirect_url", payment_link_data.redirect_url),
            ("bg_image", payment_link_data.bg_image),
        ):
            if value is not None and not isinstance(value, str):
                raise TypeError(f"{name} must be a string")
        if payment_link_data.sub_interval is not None:
            self._validate_id("sub_interval", payment_link_data.sub_interval)
        self._validate_subscription_duration(payment_link_data.sub_duration)
        if payment_link_data.is_amount_fixed is not None and not isinstance(
            payment_link_data.is_amount_fixed,
            bool,
        ):
            raise TypeError("is_amount_fixed must be a boolean")
        if payment_link_data.is_sub is not None and not isinstance(
            payment_link_data.is_sub,
            bool,
        ):
            raise TypeError("is_sub must be a boolean")
        if payment_link_data.categories is not None:
            for category in payment_link_data.categories:
                self._validate_category_data(category)
        response = self.client.request(
            "PATCH",
            f"/api/v1/payment-link/{payment_link_path_id}",
            json=payload,
        )
        return self._handle_response(response)

    def delete_payment_link(self, payment_link_id: int) -> dict[str, Any]:
        """Delete a payment link."""
        payment_link_path_id = self._validate_id(
            "payment_link_id",
            payment_link_id,
        )
        response = self.client.request(
            "DELETE",
            f"/api/v1/payment-link/{payment_link_path_id}",
        )
        return self._handle_response(response)
