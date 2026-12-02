from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.dataclasses.vendors import UpdateVendorData, VendorData
from branddrive.resources.vendors import Vendor


@pytest.fixture
def vendor_and_client():
    client = Mock(spec=httpx.Client)
    return Vendor(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": "Operation successful"},
    )


class TestVendorData:
    def test_create_payload_maps_fields_and_omits_none(self):
        data = VendorData(
            first_name="Amina",
            last_name="Eze",
            email="amina@example.com",
            phone="08100496945",
            branch_id=2,
        )

        assert data.to_dict() == {
            "firstname": "Amina",
            "lastname": "Eze",
            "email": "amina@example.com",
            "phone": "08100496945",
            "branchId": 2,
        }

    def test_update_payload_includes_only_supplied_fields(self):
        assert UpdateVendorData(first_name="Amina", branch_id=0).to_dict() == {
            "firstname": "Amina",
            "branchId": 0,
        }


class TestVendor:
    def test_create_vendor(self, vendor_and_client):
        vendor, client = vendor_and_client
        data = VendorData(
            first_name="Amina",
            last_name="Eze",
            email="amina@example.com",
            phone="08100496945",
            branch_id=2,
            company_name="Example Ltd",
            address="Main Street",
        )
        response_body = {"vendor": {"id": 123}}
        client.request.return_value = make_response(201, response_body)

        result = vendor.create_vendor(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/vendor",
            json=data.to_dict(),
        )
        assert result == response_body

    def test_import_csv_uses_documented_multipart_field(
        self, vendor_and_client, tmp_path
    ):
        vendor, client = vendor_and_client
        csv_path = tmp_path / "vendors.csv"
        csv_path.write_bytes(b"firstname,email\nAmina,amina@example.com\n")
        uploaded_content = []

        def handle_upload(method, path, **kwargs):
            uploaded_content.append(kwargs["files"]["Data"][1].read())
            return make_response(201)

        client.request.side_effect = handle_upload

        result = vendor.import_csv(csv_path)

        client.request.assert_called_once()
        method, path = client.request.call_args.args
        filename, file_object, content_type = client.request.call_args.kwargs[
            "files"
        ]["Data"]
        assert (method, path) == ("POST", "/api/v1/vendor/import")
        assert filename == "vendors.csv"
        assert content_type == "text/csv"
        assert file_object.closed
        assert uploaded_content == [b"firstname,email\nAmina,amina@example.com\n"]
        assert result == {"status": "Operation successful"}

    @pytest.mark.parametrize(
        ("file_path", "error", "message"),
        [
            ("missing.csv", FileNotFoundError, "not found"),
            ("vendors.txt", ValueError, "Only CSV files"),
        ],
    )
    def test_import_csv_validates_path(
        self,
        vendor_and_client,
        tmp_path,
        file_path,
        error,
        message,
    ):
        vendor, client = vendor_and_client
        path = tmp_path / file_path
        if path.suffix == ".txt":
            path.write_text("not a csv")

        with pytest.raises(error, match=message):
            vendor.import_csv(path)

        client.request.assert_not_called()

    def test_export_sends_query_parameters_and_returns_bytes(
        self, vendor_and_client
    ):
        vendor, client = vendor_and_client
        client.request.return_value = httpx.Response(200, content=b"vendor-csv")

        result = vendor.export(branch_id=4, email="a@example.com")

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/vendor/download",
            params={
                "branchId": 4,
                "email": "a@example.com",
                "type": "csv",
            },
        )
        assert result == b"vendor-csv"

    def test_list_vendors_sends_pagination(self, vendor_and_client):
        vendor, client = vendor_and_client
        response_body = {"vendor": [{"id": 1}]}
        client.request.return_value = make_response(200, response_body)

        result = vendor.list_vendors(limit=25, offset=5)

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/vendor",
            params={"offset": 5, "limit": 25},
        )
        assert result == response_body

    @pytest.mark.parametrize(
        ("limit", "offset", "error"),
        [
            (0, 0, ValueError),
            (10, -1, ValueError),
            (True, 0, TypeError),
            (10, 1.5, TypeError),
        ],
    )
    def test_list_vendors_validates_pagination(
        self, vendor_and_client, limit, offset, error
    ):
        vendor, client = vendor_and_client

        with pytest.raises(error):
            vendor.list_vendors(limit=limit, offset=offset)

        client.request.assert_not_called()

    def test_retrieve_and_update_vendor(self, vendor_and_client):
        vendor, client = vendor_and_client
        client.request.return_value = make_response(200, {"vendor": {"id": 12}})

        retrieved = vendor.retrieve_vendor(12)
        updated = vendor.update_vendor(
            12,
            UpdateVendorData(first_name="Updated"),
        )

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/vendor/12",
        )
        assert client.request.call_args_list[1].args == (
            "PATCH",
            "/api/v1/vendor/12",
        )
        assert client.request.call_args_list[1].kwargs["json"] == {
            "firstname": "Updated"
        }
        assert retrieved == updated == {"vendor": {"id": 12}}

    def test_toggle_status(self, vendor_and_client):
        vendor, client = vendor_and_client
        client.request.return_value = make_response()

        vendor.toggle_status(12)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/vendor/toggle-status",
            json={"vendorId": 12},
        )

    @pytest.mark.parametrize("vendor_id", [True, "12", 0, -1])
    def test_vendor_id_validation(self, vendor_and_client, vendor_id):
        vendor, client = vendor_and_client

        with pytest.raises((TypeError, ValueError)):
            vendor.retrieve_vendor(vendor_id)

        client.request.assert_not_called()

    def test_api_errors_are_raised(self, vendor_and_client):
        vendor, client = vendor_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            vendor.list_vendors()
