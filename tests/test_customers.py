from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.resources import Customer, CustomerData, UpdateCustomerData


@pytest.fixture
def customer_and_client():
    client = Mock(spec=httpx.Client)
    return Customer(client), client


def make_response(status_code=200, body=None, headers=None):
    return httpx.Response(
        status_code,
        json=body or {"status": True, "data": {"id": 123}},
        headers=headers,
    )


class TestCustomerData:
    def test_to_dict_maps_customer_fields_to_api_names(self):
        data = CustomerData(
            first_name="Amina",
            branch_id=2,
            birth_day=3,
            birth_month=6,
            last_name="Eze",
            company_name="Example Ltd",
            email="amina@example.com",
            phone="123456789",
            address="Main Street",
            country_code="NG",
            state_code="LA",
            city_id=10,
        )

        assert data.to_dict() == {
            "firstname": "Amina",
            "lastname": "Eze",
            "company": "Example Ltd",
            "email": "amina@example.com",
            "phone": "123456789",
            "address": "Main Street",
            "countryCode": "NG",
            "stateCode": "LA",
            "cityId": 10,
            "branchId": 2,
            "birthDay": 3,
            "birthMonth": 6,
        }

    def test_to_dict_omits_unspecified_optional_fields(self):
        data = CustomerData(
            first_name="Amina",
            branch_id=2,
            birth_day=3,
            birth_month=6,
        )

        result = data.to_dict()

        assert result["firstname"] == "Amina"
        assert result["branchId"] == 2
        assert "lastname" not in result
        assert "email" not in result

    def test_to_dict_preserves_explicit_falsey_values(self):
        data = CustomerData(
            first_name="Amina",
            branch_id=0,
            birth_day=0,
            birth_month=0,
            email="",
        )

        assert data.to_dict()["branchId"] == 0
        assert data.to_dict()["birthDay"] == 0
        assert data.to_dict()["email"] == ""


class TestUpdateCustomerData:
    def test_to_dict_maps_update_fields_to_api_names(self):
        data = UpdateCustomerData(
            firstname="Amina",
            lastname="Eze",
            birth_day=3,
            birth_month=6,
            company_name="Example Ltd",
            email="amina@example.com",
            phone="123456789",
            address="Main Street",
        )

        assert data.to_dict() == {
            "firstname": "Amina",
            "lastname": "Eze",
            "birthDay": 3,
            "birthMonth": 6,
            "email": "amina@example.com",
            "company": "Example Ltd",
            "phoneNumber": "123456789",
            "address": "Main Street",
        }


class TestCustomers:
    
    def test_create_customer_posts_payload_and_returns_response(
        self, customer_and_client
    ):
        customer, client = customer_and_client
        data = CustomerData(
            first_name="Amina",
            branch_id=2,
            birth_day=3,
            birth_month=6,
            last_name="Eze",
        )
        response_body = {"status": True, "data": {"id": 123}}
        client.request.return_value = make_response(201, response_body)

        result = customer.create_customer(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/customer",
            json=data.to_dict(),
        )
        assert result == response_body

    def test_import_csv_posts_file_as_multipart(self, customer_and_client, tmp_path):
        customer, client = customer_and_client
        csv_path = tmp_path / "customers.CSV"
        csv_path.write_bytes(b"firstname,email\nAmina,amina@example.com\n")
        uploaded_content = []

        def handle_upload(method, path, **kwargs):
            uploaded_content.append(kwargs["files"]["upload"][1].read())
            return make_response(200)

        client.request.side_effect = handle_upload

        result = customer.import_csv(str(csv_path), file_field="upload")

        client.request.assert_called_once()
        method, path = client.request.call_args.args
        files = client.request.call_args.kwargs["files"]
        filename, file_object, content_type = files["upload"]
        assert (method, path) == ("POST", "/api/v1/customer/import")
        assert filename == "customers.CSV"
        assert content_type == "text/csv"
        assert file_object.closed
        assert uploaded_content == [b"firstname,email\nAmina,amina@example.com\n"]
        assert result == {"status": True, "data": {"id": 123}}

    def test_import_csv_rejects_missing_file(self, customer_and_client, tmp_path):
        customer, client = customer_and_client
        missing_path = tmp_path / "missing.csv"

        with pytest.raises(FileNotFoundError, match="missing.csv not found"):
            customer.import_csv(missing_path)

        client.request.assert_not_called()

    def test_import_csv_rejects_directory(self, customer_and_client, tmp_path):
        customer, client = customer_and_client

        with pytest.raises(ValueError, match="Supported path must be a file"):
            customer.import_csv(tmp_path)

        client.request.assert_not_called()

    def test_import_csv_rejects_non_csv_file(self, customer_and_client, tmp_path):
        customer, client = customer_and_client
        text_path = tmp_path / "customers.txt"
        text_path.write_text("not a csv")

        with pytest.raises(ValueError, match="Only CSV file are supported"):
            customer.import_csv(text_path)

        client.request.assert_not_called()

    def test_export_sends_email_and_file_type_as_query_params(
        self, customer_and_client
    ):
        customer, client = customer_and_client
        client.request.return_value = httpx.Response(200, content=b"customer-export")

        result = customer.export("amina@example.com", "csv")

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/customer/download",
            params={"email": "amina@example.com", "type": "csv"},
        )
        assert result == b"customer-export"

    def test_retrieve_customer_uses_customer_id_in_path(self, customer_and_client):
        customer, client = customer_and_client
        response_body = {"status": True, "data": {"id": 123}}
        client.request.return_value = make_response(200, response_body)

        result = customer.retrieve_customer(123)

        client.request.assert_called_once_with("GET", "/api/v1/customer/123")
        assert result == response_body

    def test_update_customer_patches_payload(self, customer_and_client):
        customer, client = customer_and_client
        data = UpdateCustomerData(
            firstname="Amina",
            lastname="Eze",
            birth_day=3,
            birth_month=6,
            email="amina@example.com",
        )
        response_body = {"status": True, "data": {"id": 123}}
        client.request.return_value = make_response(200, response_body)

        result = customer.update_customer(123, data)

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/customer/123",
            json=data.to_dict(),
        )
        assert result == response_body

    def test_toggle_status_posts_customer_id(self, customer_and_client):
        customer, client = customer_and_client
        response_body = {"status": True}
        client.request.return_value = make_response(200, response_body)

        result = customer.toggle_status(123)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/customer/toggle-status",
            json={"customerId": 123},
        )
        assert result == response_body

    def test_delete_customer_deletes_customer_path(self, customer_and_client):
        customer, client = customer_and_client
        response_body = {"status": True}
        client.request.return_value = make_response(200, response_body)

        result = customer.delete_customer(123)

        client.request.assert_called_once_with("DELETE", "/api/v1/customer/123")
        assert result == response_body

    def test_list_customers_sends_filters_and_pagination(
        self, customer_and_client
    ):
        customer, client = customer_and_client
        response_body = {"status": True, "data": []}
        client.request.return_value = make_response(200, response_body)

        result = customer.list_cusotmers(
            search="Amina",
            sort="firstname:asc",
            limit=25,
            offset=5,
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/customer",
            params={
                "limit": 25,
                "offset": 5,
                "search": "Amina",
                "sort": "firstname:asc",
            },
        )
        assert result == response_body

    def test_list_customers_omits_empty_filters(self, customer_and_client):
        customer, client = customer_and_client
        client.request.return_value = make_response(200, {"status": True, "data": []})

        customer.list_cusotmers()

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/customer",
            params={"limit": 10, "offset": 0},
        )

    def test_api_error_is_raised_with_status_and_request_id(
        self, customer_and_client
    ):
        customer, client = customer_and_client
        client.request.return_value = make_response(
            403,
            {"message": "Invalid api key"},
            {"X-Request-ID": "request-123"},
        )
        data = CustomerData(
            first_name="Amina",
            branch_id=2,
            birth_day=3,
            birth_month=6,
        )

        with pytest.raises(APIException, match="Invalid api key") as error:
            customer.create_customer(data)

        assert error.value.status_code == 403
        assert error.value.request_id == "request-123"
