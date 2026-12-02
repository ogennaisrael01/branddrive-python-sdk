from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.dataclasses.services import (
    ServiceCategoryCreate,
    ServiceCategoryUpdate,
    ServiceCreate,
    UpdateServiceData,
)
from branddrive.resources.services import Service


@pytest.fixture
def service_and_client():
    client = Mock(spec=httpx.Client)
    return Service(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": "Operation successful"},
    )


class TestServiceData:
    def test_create_service_serializes_api_field_names_and_omits_none(self):
        data = ServiceCreate(
            category_id=4,
            name="Cleaning",
            cost="10000",
            service_image="image-url",
            currency=0,
        )

        assert data.to_dict() == {
            "categoryId": 4,
            "name": "Cleaning",
            "cost": "10000",
            "serviceImage": "image-url",
            "currency": 0,
        }

    def test_update_service_serializes_only_provided_fields(self):
        assert UpdateServiceData(
            name="Updated service",
            cost=0,
        ).to_dict() == {
            "name": "Updated service",
            "cost": 0,
        }

    def test_category_serializers(self):
        assert ServiceCategoryCreate("Cleaning").to_dict() == {
            "name": "Cleaning",
        }
        assert ServiceCategoryUpdate(description="Updated").to_dict() == {
            "description": "Updated",
        }


class TestService:
    def test_create_service(self, service_and_client):
        service, client = service_and_client
        data = ServiceCreate(name="Cleaning", category_id=4)
        response_body = {"service": {"id": 12}}
        client.request.return_value = make_response(201, response_body)

        result = service.create_service(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/services",
            json=data.to_dict(),
        )
        assert result == response_body

    def test_list_services_sends_documented_filters(self, service_and_client):
        service, client = service_and_client
        client.request.return_value = make_response()

        service.list_services(
            limit=20,
            offset=5,
            search="clean",
            sort=1,
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/services",
            params={
                "limit": 20,
                "offset": 5,
                "search": "clean",
                "sort": 1,
            },
        )

    @pytest.mark.parametrize(
        ("kwargs", "error"),
        [
            ({"limit": 0}, ValueError),
            ({"offset": -1}, ValueError),
            ({"limit": True}, TypeError),
            ({"sort": "asc"}, TypeError),
            ({"search": 1}, TypeError),
        ],
    )
    def test_list_services_validates_filters(
        self, service_and_client, kwargs, error
    ):
        service, client = service_and_client

        with pytest.raises(error):
            service.list_services(**kwargs)

        client.request.assert_not_called()

    def test_retrieve_update_delete_and_bulk_delete(self, service_and_client):
        service, client = service_and_client
        client.request.return_value = make_response()

        service.retrieve_service(12)
        service.update_service(12, UpdateServiceData(name="Updated"))
        service.delete_service(12)
        service.delete_bulk_services([12, 13])

        assert client.request.call_args_list[0].args == (
            "GET",
            "/api/v1/services/12",
        )
        assert client.request.call_args_list[1].args == (
            "PATCH",
            "/api/v1/services/12",
        )
        assert client.request.call_args_list[1].kwargs["json"] == {
            "name": "Updated"
        }
        assert client.request.call_args_list[2].args == (
            "DELETE",
            "/api/v1/services/12",
        )
        assert client.request.call_args_list[3] == (
            ("DELETE", "/api/v1/services/bulk"),
            {"json": {"bulkServiceIds": [12, 13]}},
        )

    @pytest.mark.parametrize("service_id", [True, "12", 0, -1])
    def test_service_id_validation(self, service_and_client, service_id):
        service, client = service_and_client

        with pytest.raises((TypeError, ValueError)):
            service.retrieve_service(service_id)

        client.request.assert_not_called()

    @pytest.mark.parametrize("service_ids", [[], [0], [1, True], [1, "2"]])
    def test_bulk_delete_validates_ids(self, service_and_client, service_ids):
        service, client = service_and_client

        with pytest.raises((TypeError, ValueError)):
            service.delete_bulk_services(service_ids)

        client.request.assert_not_called()

    def test_category_operations(self, service_and_client):
        service, client = service_and_client
        client.request.return_value = make_response()

        service.category.create_category(ServiceCategoryCreate("Cleaning"))
        service.category.list_categories(limit=5)
        service.category.update_category(
            4,
            ServiceCategoryUpdate(name="Updated"),
        )
        service.category.delete_category(4)

        assert client.request.call_args_list[0] == (
            ("POST", "/api/v1/services/category"),
            {"json": {"name": "Cleaning"}},
        )
        assert client.request.call_args_list[1] == (
            ("GET", "/api/v1/services/category"),
            {"params": {"limit": 5}},
        )
        assert client.request.call_args_list[2] == (
            ("PATCH", "/api/v1/services/category/4"),
            {"json": {"name": "Updated"}},
        )
        assert client.request.call_args_list[3].args == (
            "DELETE",
            "/api/v1/services/category/4",
        )

    def test_category_limit_none_omits_query_parameter(self, service_and_client):
        service, client = service_and_client
        client.request.return_value = make_response()

        service.category.list_categories(limit=None)

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/services/category",
            params={},
        )

    def test_api_errors_are_raised(self, service_and_client):
        service, client = service_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            service.list_services()
