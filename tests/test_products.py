from unittest.mock import Mock

import httpx
import pytest

from branddrive.exceptions import APIException
from branddrive.resources.products import (
    Product,
    PricingDistribution,
    ProductDistributionCreate,
    ProductVariationCreate,
    SingleProductCreate,
    UpdateProductData,
)


@pytest.fixture
def product_and_client():
    client = Mock(spec=httpx.Client)
    return Product(client), client


def make_response(status_code=200, body=None):
    return httpx.Response(
        status_code,
        json=body or {"status": True, "data": {}},
    )


class TestSingleProductCreate:
    def test_to_dict_maps_create_fields_to_api_names(self):
        data = SingleProductCreate(
            name="Laptop",
            category_id=12,
            selling_price=500,
            cost_price=350,
            branch_id=3,
            description="Business laptop",
        )

        assert data.to_dict() == {
            "type": "SINGLE",
            "productType": "SINGLE",
            "name": "Laptop",
            "categoryId": 12,
            "description": "Business laptop",
            "sellingPrice": 500,
            "costPrice": 350,
            "branchId": 3,
        }


class TestUpdateProductData:
    def test_to_dict_maps_only_supplied_update_fields(self):
        data = UpdateProductData(
            name="Updated laptop",
            stock=50,
            selling_price=550,
        )

        assert data.to_dict() == {
            "name": "Updated laptop",
            "stock": 50,
            "sellingPrice": 550,
        }

    def test_to_dict_omits_none_and_keeps_falsey_values(self):
        data = UpdateProductData(stock=0, description="")

        assert data.to_dict() == {"description": "", "stock": 0}


def test_optional_product_dataclasses_omit_none_values():
    assert ProductDistributionCreate(
        damaged_stock=None,
        health_stock=0,
        expired_stock=None,
        returned_stock=None,
        branch_id=0,
        discount=None,
    ).to_dict() == {"healthStock": 0, "branchId": 0}
    assert ProductVariationCreate(
        amount=0,
        name=None,
        stock=None,
    ).to_dict() == {"amount": 0}


class TestSingleProduct:
    def test_create_product_posts_typed_payload(
        self,
        product_and_client,
    ):
        product, client = product_and_client
        data = SingleProductCreate(
            name="Laptop",
            category_id=12,
            selling_price=500,
            cost_price=350,
            branch_id=3,
            description="Business laptop",
        )
        client.request.return_value = make_response(200)

        result = product.single.create_product(data)

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/product",
            json=data.to_dict(),
        )
        assert result == {"status": True, "data": {}}

    @pytest.mark.parametrize(
        "field,value",
        [
            ("category_id", 0),
            ("selling_price", -1),
            ("cost_price", -1),
            ("branch_id", 0),
        ],
    )
    def test_create_product_rejects_invalid_numeric_values(
        self,
        product_and_client,
        field,
        value,
    ):
        product, client = product_and_client
        values = {
            "name": "Laptop",
            "category_id": 12,
            "selling_price": 500,
            "cost_price": 350,
            "branch_id": 3,
        }
        values[field] = value
        data = SingleProductCreate(**values)

        with pytest.raises(ValueError):
            product.single.create_product(data)

        client.request.assert_not_called()

    def test_create_product_rejects_empty_name(
        self,
        product_and_client,
    ):
        product, client = product_and_client
        data = SingleProductCreate(
            name=" ",
            category_id=12,
            selling_price=500,
            cost_price=350,
            branch_id=3,
        )

        with pytest.raises(ValueError, match="name"):
            product.single.create_product(data)

        client.request.assert_not_called()

    def test_get_variable_product_encodes_variable_name(
        self,
        product_and_client,
    ):
        product, client = product_and_client
        response_body = {"status": True, "data": {"name": "Blue Large"}}
        client.request.return_value = make_response(200, response_body)

        result = product.single.get_variable_product("Blue / Large")

        client.request.assert_called_once_with(
            "GET",
            "/api/v1/product/variable/Blue%20%2FLarge",
        )
        assert result == response_body

    @pytest.mark.parametrize("variable_name", ["", "   ", None])
    def test_get_variable_product_rejects_empty_names(
        self,
        product_and_client,
        variable_name,
    ):
        product, client = product_and_client

        with pytest.raises(ValueError, match="variable_name"):
            product.single.get_variable_product(variable_name)

        client.request.assert_not_called()

    def test_update_product_patches_supplied_fields(
        self,
        product_and_client,
    ):
        product, client = product_and_client
        data = UpdateProductData(
            name="Updated laptop",
            stock=50,
            selling_price=550,
        )
        client.request.return_value = make_response(200)

        result = product.single.update_product(123, data)

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/product/123",
            json=data.to_dict(),
        )
        assert result == {"status": True, "data": {}}

    def test_update_product_rejects_empty_payload(
        self,
        product_and_client,
    ):
        product, client = product_and_client

        with pytest.raises(ValueError, match="At least one"):
            product.single.update_product(123, UpdateProductData())

        client.request.assert_not_called()

    @pytest.mark.parametrize("product_id", [True, "123", 0, -1])
    def test_update_product_validates_product_id(
        self,
        product_and_client,
        product_id,
    ):
        product, client = product_and_client
        data = UpdateProductData(name="Updated laptop")

        with pytest.raises((TypeError, ValueError)):
            product.single.update_product(product_id, data)

        client.request.assert_not_called()


@pytest.fixture
def pricing_distribution_and_client():
    client = Mock(spec=httpx.Client)
    return PricingDistribution(client), client


class TestPricingDistribution:
    def test_add_sends_product_id_and_distribution_payload(
        self,
        pricing_distribution_and_client,
    ):
        pricing_distribution, client = pricing_distribution_and_client
        distributions = [{"branchId": 2, "price": 100}]
        response_body = {"status": "Operation successful"}
        client.request.return_value = make_response(200, response_body)

        result = pricing_distribution.add_pricing_distribution(
            15,
            distributions,
        )

        client.request.assert_called_once_with(
            "POST",
            "/api/v1/product/15/distributions/pricing",
            json={"priceDistributions": distributions},
        )
        assert result == response_body

    def test_update_sends_product_id_and_distribution_payload(
        self,
        pricing_distribution_and_client,
    ):
        pricing_distribution, client = pricing_distribution_and_client
        distributions = [{"branchId": 2, "price": 125}]
        client.request.return_value = make_response()

        pricing_distribution.update_pricing_distribution(
            15,
            distributions,
        )

        client.request.assert_called_once_with(
            "PATCH",
            "/api/v1/product/15/distributions/pricing",
            json={"priceDistributions": distributions},
        )

    def test_delete_sends_distribution_ids(self, pricing_distribution_and_client):
        pricing_distribution, client = pricing_distribution_and_client
        distribution_ids = [7, 8]
        client.request.return_value = make_response()

        pricing_distribution.delete_pricing_distribution(distribution_ids)

        client.request.assert_called_once_with(
            "DELETE",
            "/api/v1/product/distributions/pricing",
            json={"priceDistributionIds": distribution_ids},
        )

    @pytest.mark.parametrize("product_id", [True, "15", 0, -1])
    def test_add_rejects_invalid_product_id(
        self,
        pricing_distribution_and_client,
        product_id,
    ):
        pricing_distribution, client = pricing_distribution_and_client

        with pytest.raises((TypeError, ValueError)):
            pricing_distribution.add_pricing_distribution(product_id, [])

        client.request.assert_not_called()

    @pytest.mark.parametrize("distributions", [None, {}, [{"price": 100}, None]])
    def test_add_rejects_invalid_distribution_values(
        self,
        pricing_distribution_and_client,
        distributions,
    ):
        pricing_distribution, client = pricing_distribution_and_client

        with pytest.raises(TypeError):
            pricing_distribution.add_pricing_distribution(15, distributions)

        client.request.assert_not_called()

    def test_delete_requires_at_least_one_id(
        self,
        pricing_distribution_and_client,
    ):
        pricing_distribution, client = pricing_distribution_and_client

        with pytest.raises(ValueError, match="cannot be empty"):
            pricing_distribution.delete_pricing_distribution([])

        client.request.assert_not_called()

    def test_api_errors_are_raised(self, pricing_distribution_and_client):
        pricing_distribution, client = pricing_distribution_and_client
        client.request.return_value = httpx.Response(
            403,
            json={"message": "Forbidden"},
        )

        with pytest.raises(APIException, match="Forbidden"):
            pricing_distribution.delete_pricing_distribution([7])
