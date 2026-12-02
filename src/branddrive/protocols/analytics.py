from __future__ import annotations

from datetime import date
from typing import Any, Protocol


class _AnalyticsAPI(Protocol):
    def get_profit_and_loss(
        self,
        branch_id: int,
        duration: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]: ...

    def get_sales_and_income(
        self,
        branch_id: int,
        start_date: date,
        end_date: date,
        resolution: str | None = None,
    ) -> dict[str, Any]: ...

    def get_performance_overview(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]: ...

    def get_total_payment_distribution(
        self,
        start_date: date,
        end_date: date,
        branch_id: int,
    ) -> dict[str, Any]: ...

    def get_orders_by_team(
        self,
        branch_id: int,
        team_email: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]: ...

    def get_leaderboard(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]: ...

    def get_banking_and_wallet(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]: ...

    def get_cpv(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]: ...
