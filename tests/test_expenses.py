from datetime import date
from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.dataclasses.expenses import (
    ExpenseCreate,
    ExpenseLineItem,
    ExpensePaymentCreate,
    ExpenseProcurementCreate,
    ExpenseProcurementUpdate,
    ExpenseUpdate,
)
from branddrive.resources.expenses import Expense


@pytest.fixture
def expense_and_client():
    client = Mock(spec=httpx.Client)
    return Expense(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": "Operation successful"},
    )


class TestExpensePayloads:
    def test_create_expense_serializes_nested_procurements(self):
        data = ExpenseCreate(
            branch_id=2,
            vendor_id=7,
            note="Office supplies",
            procurements=[
                ExpenseLineItem(
                    amount=12000,
                    description="Printer paper",
                    category_id=4,
                )
            ],
            create_date=date(2026, 12, 1),
            payment_method="BANK TRANSFER",
            paid_from="Business account",
            due_date=date(2026, 12, 15),
        )

        assert data.to_dict() == {
            "branchId": 2,
            "vendorId": 7,
            "note": "Office supplies",
            "procurements": [
                {
                    "amount": 12000,
                    "description": "Printer paper",
                    "categoryId": 4,
                }
            ],
            "createDate": "2026-12-01",
            "paymentMethod": "BANK TRANSFER",
            "paidFrom": "Business account",
            "dueDate": "2026-12-15",
        }

    def test_update_expense_omits_unspecified_fields(self):
        assert ExpenseUpdate(branch_id=2, note="Updated").to_dict() == {
            "branchId": 2,
            "note": "Updated",
        }

    def test_procurement_and_payment_serializers_use_api_keys(self):
        procurement = ExpenseProcurementCreate(
            expense_id=12,
            amount=1000,
            description="Cleaning supplies",
            category_id=3,
        )
        payment = ExpensePaymentCreate(
            expense_id=12,
            amount=500,
            payment_date=date(2026, 12, 1),
            paid_from="Cash",
            payment_method="CASH PAYMENT",
        )

        assert procurement.to_dict() == {
            "expenseId": 12,
            "amount": 1000,
            "description": "Cleaning supplies",
            "categoryId": 3,
        }
        assert payment.to_dict() == {
            "expenseId": 12,
            "amount": 500,
            "paymentDate": "2026-12-01",
            "paidFrom": "Cash",
            "paymentMethod": "CASH PAYMENT",
        }

    def test_procurement_update_preserves_zero_and_empty_string(self):
        assert ExpenseProcurementUpdate(
            amount=0,
            description="",
        ).to_dict() == {"amount": 0, "description": ""}


class TestExpense:
    def test_create_expense(self, expense_and_client):
        expense, client = expense_and_client
        data = ExpenseCreate(branch_id=2, vendor_id=7)
        response_body = {"expense": {"id": 18}}
        client.request.return_value = make_response(201, response_body)

        result = expense.create_expense(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/expense",
            json=data.to_dict(),
        )
        assert result == response_body

    def test_list_expenses_sends_pagination(self, expense_and_client):
        expense, client = expense_and_client
        client.request.return_value = make_response()

        expense.list_expenses(limit=25, offset=3)

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/expense",
            params={"limit": 25, "offset": 3},
        )

    @pytest.mark.parametrize(
        ("limit", "offset", "error"),
        [
            (0, 0, ValueError),
            (10, -1, ValueError),
            (True, 0, TypeError),
            (10, 1.5, TypeError),
        ],
    )
    def test_list_expenses_validates_pagination(
        self, expense_and_client, limit, offset, error
    ):
        expense, client = expense_and_client

        with pytest.raises(error):
            expense.list_expenses(limit=limit, offset=offset)

        client.request.assert_not_called()

    def test_retrieve_categories_update_and_delete(self, expense_and_client):
        expense, client = expense_and_client
        client.request.return_value = make_response()

        expense.retrieve_expense(18)
        expense.get_expense_categories()
        expense.update_expense(18, ExpenseUpdate(branch_id=2, note="Updated"))
        expense.delete_expense(18)

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/expense/18",
        )
        assert client.request.call_args_list[1].args == (
            "GET",
            "/api/v1/expense/categories",
        )
        assert client.request.call_args_list[2].args == (
            "PATCH",
            "/api/v1/expense/18",
        )
        assert client.request.call_args_list[2].kwargs["json"] == {
            "branchId": 2,
            "note": "Updated",
        }
        assert client.request.call_args_list[3].args == (
            "DELETE",
            "/api/v1/expense/18",
        )

    def test_procurement_methods(self, expense_and_client):
        expense, client = expense_and_client
        client.request.return_value = make_response()
        procurement = ExpenseProcurementCreate(
            expense_id=18,
            amount=500,
            description="Cleaning supplies",
            category_id=3,
        )

        expense.procurements.add_procurement(procurement)
        expense.procurements.update_procurement(
            18,
            24,
            ExpenseProcurementUpdate(amount=250),
        )
        expense.procurements.delete_procurement(18, 24)

        assert client.request.call_args_list[0] == (
            ("POST", "/api/v1/expense/procurement"),
            {"json": procurement.to_dict()},
        )
        assert client.request.call_args_list[1] == (
            ("PATCH", "/api/v1/expense/18/procurement/24"),
            {"json": {"amount": 250}},
        )
        assert client.request.call_args_list[2].args == (
            "DELETE",
            "/api/v1/expense/18/procurement/24",
        )

    def test_procurement_update_rejects_empty_payload(self, expense_and_client):
        expense, client = expense_and_client

        with pytest.raises(ValueError, match="At least one"):
            expense.procurements.update_procurement(
                18,
                24,
                ExpenseProcurementUpdate(),
            )

        client.request.assert_not_called()

    def test_payment_methods(self, expense_and_client):
        expense, client = expense_and_client
        client.request.return_value = make_response()
        payment = ExpensePaymentCreate(
            expense_id=18,
            amount=500,
            payment_date=date(2026, 12, 1),
            paid_from="Cash",
            payment_method="CASH PAYMENT",
        )

        expense.payments.record_payment(payment)
        expense.payments.remove_payment(18, 31)

        assert client.request.call_args_list[0] == (
            ("POST", "/api/v1/expense/recordPayment"),
            {"json": payment.to_dict()},
        )
        assert client.request.call_args_list[1].args == (
            "DELETE",
            "/api/v1/expense/18/payment/31",
        )

    @pytest.mark.parametrize("expense_id", [True, "18", 0, -1])
    def test_invalid_expense_ids_are_rejected(self, expense_and_client, expense_id):
        expense, client = expense_and_client

        with pytest.raises((TypeError, ValueError)):
            expense.retrieve_expense(expense_id)

        client.request.assert_not_called()

    def test_api_errors_are_raised(self, expense_and_client):
        expense, client = expense_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            expense.get_expense_categories()
