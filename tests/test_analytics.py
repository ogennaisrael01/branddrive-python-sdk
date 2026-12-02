from datetime import date, datetime
from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.resources.analytics import Analytics


@pytest.fixture
def analytics_and_client():
    client = Mock(spec=httpx.Client)
    client.request.return_value = httpx.Response(
        200,
        json={"result": {}},
    )
    return Analytics(client), client


class TestAnalytics:
    def test_profit_and_loss_passes_optional_dates(self, analytics_and_client):
        analytics, client = analytics_and_client

        analytics.get_profit_and_loss(
            4,
            "TY",
            date(2024, 1, 1),
            date(2024, 12, 31),
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/analytics/profit-and-loss",
            params={
                "branchId": 4,
                "duration": "TY",
                "startDate": "2024-01-01",
                "endDate": "2024-12-31",
            },
        )

    def test_sales_and_income(self, analytics_and_client):
        analytics, client = analytics_and_client

        analytics.get_sales_and_income(
            4,
            date(2024, 1, 1),
            date(2024, 12, 31),
            resolution="year",
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/analytics/sales-and-income",
            params={
                "branchId": 4,
                "resolution": "year",
                "startDate": "2024-01-01",
                "endDate": "2024-12-31",
            },
        )

    @pytest.mark.parametrize(
        ("method_name", "args", "expected_path", "expected_params"),
        [
            (
                "get_performance_overview",
                (),
                "/api/v1/analytics/performance/overview/",
                {},
            ),
            (
                "get_total_payment_distribution",
                (date(2024, 1, 1), date(2024, 1, 31), 4),
                "/api/v1/analytics/payment/distribution",
                {
                    "startDate": "2024-01-01",
                    "endDate": "2024-01-31",
                    "branchId": 4,
                },
            ),
            (
                "get_orders_by_team",
                (4, "team@example.com"),
                "/api/v1/analytics/order/team",
                {"branchId": 4, "teamEmail": "team@example.com"},
            ),
            (
                "get_leaderboard",
                (),
                "/api/v1/analytics/leader-board",
                {},
            ),
            (
                "get_banking_and_wallet",
                (),
                "/api/v1/analytics/banking-and-wallet/",
                {},
            ),
            (
                "get_cpv",
                (),
                "/api/v1/analytics/cpv",
                {},
            ),
        ],
    )
    def test_analytics_endpoint_routes(
        self,
        analytics_and_client,
        method_name,
        args,
        expected_path,
        expected_params,
    ):
        analytics, client = analytics_and_client

        getattr(analytics, method_name)(*args)

        client.request.assert_called_once_with(
            "GET",
            expected_path,
            params=expected_params,
        )

    def test_optional_dates_are_omitted(self, analytics_and_client):
        analytics, client = analytics_and_client

        analytics.get_profit_and_loss(4, "TY")

        assert client.request.call_args.kwargs["params"] == {
            "branchId": 4,
            "duration": "TY",
        }

    def test_required_date_rejects_missing_value(self, analytics_and_client):
        analytics, client = analytics_and_client

        with pytest.raises(ValueError, match="start_date is required"):
            analytics.get_sales_and_income(4, None, date(2024, 12, 31))

        client.request.assert_not_called()

    def test_datetime_is_not_accepted_as_date(self, analytics_and_client):
        analytics, client = analytics_and_client

        with pytest.raises(TypeError, match="start_date"):
            analytics.get_sales_and_income(
                4,
                datetime(2024, 1, 1),
                date(2024, 12, 31),
            )

        client.request.assert_not_called()

    def test_invalid_branch_id_is_rejected(self, analytics_and_client):
        analytics, client = analytics_and_client

        with pytest.raises((TypeError, ValueError)):
            analytics.get_profit_and_loss(True, "TY")

        client.request.assert_not_called()

    def test_api_errors_are_raised(self, analytics_and_client):
        analytics, client = analytics_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            analytics.get_cpv()
