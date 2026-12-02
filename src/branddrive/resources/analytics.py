from __future__ import annotations

from datetime import date, datetime
from typing import Any

import httpx

from ..exceptions import handle_api_exception


class Analytics:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _branch_id(branch_id: int) -> int:
        if isinstance(branch_id, bool) or not isinstance(branch_id, int):
            raise TypeError("branch_id must be an integer")
        if branch_id < 1:
            raise ValueError("branch_id must be greater than 0")
        return branch_id

    @staticmethod
    def _date_param(name: str, value: date | None) -> str | None:
        if value is None:
            return None
        if isinstance(value, datetime) or not isinstance(value, date):
            raise TypeError(f"{name} must be a datetime.date instance")
        return value.isoformat()

    @classmethod
    def _required_date_param(cls, name: str, value: date) -> str:
        result = cls._date_param(name, value)
        if result is None:
            raise ValueError(f"{name} is required")
        return result

    @staticmethod
    def _required_text(name: str, value: str) -> str:
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string")
        if not value.strip():
            raise ValueError(f"{name} must not be empty")
        return value

    def _get(
        self,
        path: str,
        params: dict[str, int | str | None],
    ) -> dict[str, Any]:
        response = self.client.request(
            "GET",
            path,
            params={key: value for key, value in params.items() if value is not None},
        )
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    def get_profit_and_loss(
        self,
        branch_id: int,
        duration: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]:
        """Get profit and loss for a branch and reporting duration."""
        branch_id = self._branch_id(branch_id)
        duration = self._required_text("duration", duration)
        return self._get(
            "/api/v1/analytics/profit-and-loss",
            {
                "branchId": branch_id,
                "duration": duration,
                "startDate": self._date_param("start_date", start_date),
                "endDate": self._date_param("end_date", end_date),
            },
        )

    def get_sales_and_income(
        self,
        branch_id: int,
        start_date: date,
        end_date: date,
        resolution: str | None = None,
    ) -> dict[str, Any]:
        """Get sales and income over a date range."""
        branch_id = self._branch_id(branch_id)
        if resolution is not None:
            resolution = self._required_text("resolution", resolution)
        return self._get(
            "/api/v1/analytics/sales-and-income",
            {
                "branchId": branch_id,
                "resolution": resolution,
                "startDate": self._required_date_param(
                    "start_date",
                    start_date,
                ),
                "endDate": self._required_date_param("end_date", end_date),
            },
        )

    def get_performance_overview(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]:
        """Get performance metrics for an optional date range."""
        return self._get(
            "/api/v1/analytics/performance/overview/",
            {
                "startDate": self._date_param("start_date", start_date),
                "endDate": self._date_param("end_date", end_date),
            },
        )

    def get_total_payment_distribution(
        self,
        start_date: date,
        end_date: date,
        branch_id: int,
    ) -> dict[str, Any]:
        """Get payment totals grouped by payment method."""
        branch_id = self._branch_id(branch_id)
        return self._get(
            "/api/v1/analytics/payment/distribution",
            {
                "startDate": self._required_date_param(
                    "start_date",
                    start_date,
                ),
                "endDate": self._required_date_param("end_date", end_date),
                "branchId": branch_id,
            },
        )

    def get_orders_by_team(
        self,
        branch_id: int,
        team_email: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]:
        """Get orders attributed to a team member."""
        branch_id = self._branch_id(branch_id)
        team_email = self._required_text("team_email", team_email)
        return self._get(
            "/api/v1/analytics/order/team",
            {
                "branchId": branch_id,
                "teamEmail": team_email,
                "startDate": self._date_param("start_date", start_date),
                "endDate": self._date_param("end_date", end_date),
            },
        )

    def get_leaderboard(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]:
        """Get leaderboard metrics for an optional date range."""
        return self._get(
            "/api/v1/analytics/leader-board",
            {
                "startDate": self._date_param("start_date", start_date),
                "endDate": self._date_param("end_date", end_date),
            },
        )

    def get_banking_and_wallet(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]:
        """Get banking and wallet activity for an optional date range."""
        return self._get(
            "/api/v1/analytics/banking-and-wallet/",
            {
                "startDate": self._date_param("start_date", start_date),
                "endDate": self._date_param("end_date", end_date),
            },
        )

    def get_cpv(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]:
        """Get customer purchase value metrics for an optional date range."""
        return self._get(
            "/api/v1/analytics/cpv",
            {
                "startDate": self._date_param("start_date", start_date),
                "endDate": self._date_param("end_date", end_date),
            },
        )
