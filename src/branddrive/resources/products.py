from __future__ import annotations

from ..exceptions import handle_api_exception
from ..dataclasses.products import (
    ProductDistributionCreate,
    ProductDistributionUpdate,
    SingleProductCreate,
    UpdateProductData,
    ProductVariationCreate,
    ProductCategoryCreate,
    ProductCategoryUpdate,
)
from ..protocols.products import (
    _DistributionAPI,
    _GroupedProductAPI,
    _PricingDistributionAPI,
    _SingleProductAPI,
    _VariationAPI,
    _CategoryAPI,
)

from urllib.parse import quote
from typing import Any, Optional

import httpx


def _validate_product_data(product_data: SingleProductCreate) -> None:
    for name, value in (
        ("selling_price", product_data.selling_price),
        ("cost_price", product_data.cost_price),
    ):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 0:
            raise ValueError(f"{name} must be greater than or equal to 0")
    for name, value in (
        ("category_id", product_data.category_id),
        ("branch_id", product_data.branch_id),
    ):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")

    if not isinstance(product_data.name, str) or not product_data.name.strip():
        raise ValueError("name must be a non-empty string")
    

class Product:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client
        self.single: _SingleProductAPI = Single(self.client)
        self.grouped: _GroupedProductAPI = Group(self.client)
        self.distribution: _DistributionAPI = Distribution(self.client)
        self.pricing_distribution: _PricingDistributionAPI = PricingDistribution(
            self.client
        )
        self.variation: _VariationAPI = Variation(self.client)
        self.category: _CategoryAPI = Category(self.client)

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    @staticmethod
    def _validate_id(name: str, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")

    def list_products(
        self,
        limit: int = 10,
        offset: int = 0,
        search: Optional[str] = None,
        sort: Optional[str] = None
    ) -> dict[str, Any]:
        """
        Get All Products
        """
        if limit < 1:
            raise ValueError("limit must be greater than 0")
        if offset < 0:
            raise ValueError("offset must be greater than or equal to 0")

        if search is not None and not isinstance(search, str):
            raise TypeError("search must be a string")
        if sort is not None and not isinstance(sort, str):
            raise TypeError("sort must be a string")

        params: dict[str, Any] = {
            "limit": limit,
            "offset": offset
        }
        if search: params["search"] = search
        if sort: params["sort"] = sort
        res = self.client.request(
            "GET",
            "/api/v1/product",
            params=params
        )
        return self._handle_response(res)

    def export_products(
        self,
        export_type: str,
        email: Optional[str] = None,
        branch_id: Optional[int] = None,
        search: Optional[str] = None,
        category_id: Optional[int] = None,
        limit: int = 10,
        offset: int = 0
    ) -> dict[str, Any]:

        """
        Export Products
        """
        valid_types = ('ALL', 'SINGLE', 'GROUPED', 'VARIANT')
        if export_type.upper() not in valid_types:
            raise ValueError(f"Invalid export types. {valid_types}")
        
        if branch_id: self._validate_id("branch_id", branch_id)
        if category_id: self._validate_id("category_id", category_id)

        if search is not None and not isinstance(search , str):
            raise TypeError("search must be a string")
        
        if limit < 1:
            raise ValueError("limit must be greater than 0")
        if offset < 0:
            raise ValueError("offset must be greater than or equal to 0")

        params: dict[str, Any] = {
            "limit": limit,
            "offset": offset
        }

        if email: params['email'] = email
        if branch_id: params["branchId"] = branch_id
        if category_id: params['categoryId'] = category_id
        if search: params['search'] = search

        res = self.client.request(
            "GET",
            f"/api/v1/product/export/{export_type.upper().strip()}",
            params=params
        )

        return self._handle_response(res)
    

    def delete_products(
        self,
        product_ids: list[int]

    ) -> dict[str, Any]:
        """
        Bulk Delete Product
        """
        for id in product_ids:
            self._validate_id("product_id", id)
            
        res = self.client.request(
            "DELETE",
            "/api/v1/product/bulk",
            json={"bulkProductIds": product_ids}
        )

        return self._handle_response(res)


class Single:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    @staticmethod
    def _validate_id(name: str, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")

    def create_product(
        self,
        product_data: SingleProductCreate,
    ) -> dict[str, Any]:
        """Create a single product."""

        _validate_product_data(product_data)

        response = self.client.request(
            "POST",
            "/api/v1/product",
            json=product_data.to_dict(),
        )
        return self._handle_response(response)

    def get_variable_product(self, variable_name: str) -> dict[str, Any]:
        """Get a product by its variable name."""
        if not isinstance(variable_name, str) or not variable_name.strip():
            raise ValueError("variable_name must be a non-empty string")

        normalized_name = variable_name.strip().replace(" / ", " /")
        encoded_name = quote(normalized_name, safe="")
        response = self.client.request(
            "GET",
            f"/api/v1/product/variable/{encoded_name}",
        )
        return self._handle_response(response)

    def update_product(
        self,
        product_id: int,
        product_data: UpdateProductData,
    ) -> dict[str, Any]:
        """Update a product."""
        self._validate_id("product_id", product_id)
        payload = product_data.to_dict()
        if not payload:
            raise ValueError("At least one product field must be provided")

        numeric_fields = (
            ("stock", "stock"),
            ("minimum_stock_alert", "minimumStockAlert"),
            ("selling_price", "sellingPrice"),
            ("markup", "markup"),
        )
        for attribute, key in numeric_fields:
            value = getattr(product_data, attribute)
            if value is not None:
                if isinstance(value, bool) or not isinstance(value, int):
                    raise TypeError(f"{attribute} must be an integer")
                if value < 0:
                    raise ValueError(f"{attribute} must be greater than or equal to 0")

        response = self.client.request(
            "PATCH",
            f"/api/v1/product/{product_id}",
            json=payload,
        )
        return self._handle_response(response)

class Group:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()


    def create_grouped_products(self, products: list[SingleProductCreate]) -> dict[str, Any]:
        """
        Create grouped product
        """
        if not products:
            raise ValueError("products field cannot be left empty")
        
        for data in products:
            _validate_product_data(data)

        payload = {
            "products": [product.to_dict() for product in products]
        }

        res = self.client.request(
            "POST",
            "/api/v1/products",
            json=payload
        )
        return self._handle_response(res)

class PricingDistribution:

    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    @staticmethod
    def _validate_price_distributions(
        price_distributions: list[dict[str, Any]],
    ) -> None:
        if not isinstance(price_distributions, list):
            raise TypeError("price_distributions must be a list")
        if any(not isinstance(item, dict) for item in price_distributions):
            raise TypeError("each price distribution must be a dictionary")

    def add_pricing_distribution(
        self,
        product_id: int,
        price_distributions: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Add pricing distributions to a product."""
        product_path_id = self._validate_id("product_id", product_id)
        self._validate_price_distributions(price_distributions)

        response = self.client.request(
            "POST",
            f"/api/v1/product/{product_path_id}/distributions/pricing",
            json={"priceDistributions": price_distributions},
        )
        return self._handle_response(response)

    def update_pricing_distribution(
        self,
        product_id: int,
        price_distributions: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Replace a product's pricing distributions."""
        product_path_id = self._validate_id("product_id", product_id)
        self._validate_price_distributions(price_distributions)

        response = self.client.request(
            "PATCH",
            f"/api/v1/product/{product_path_id}/distributions/pricing",
            json={"priceDistributions": price_distributions},
        )
        return self._handle_response(response)

    def delete_pricing_distribution(
        self,
        price_distribution_ids: list[int],
    ) -> dict[str, Any]:
        """Delete pricing distributions by their IDs."""
        if not isinstance(price_distribution_ids, list):
            raise TypeError("price_distribution_ids must be a list")
        if not price_distribution_ids:
            raise ValueError("price_distribution_ids cannot be empty")

        for distribution_id in price_distribution_ids:
            self._validate_id("price_distribution_id", distribution_id)

        response = self.client.request(
            "DELETE",
            "/api/v1/product/distributions/pricing",
            json={"priceDistributionIds": price_distribution_ids},
        )
        return self._handle_response(response)

class Distribution:

    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    @staticmethod
    def _validate_distributions(distributions: dict) -> None:
        for key, value in distributions.values():
            if not isinstance(value, int):
                raise TypeError(f"{key}, must be of type integer")
            if value < 0:
                raise ValueError(f"{key}, cannot be less than 0")

    def add_distribution(
        self, 
        product_id: int, 
        distribution: ProductDistributionCreate
    ) -> dict[str, Any]:
        """
        Add product distribution
        """
        product_path_id = self._validate_id("product_id", product_id)
        payload = distribution.to_dict()
        self._validate_distributions(payload)

        res = self.client.request(
            "POST",
            f"/api/v1/product/{product_path_id}/distributions",
            json=payload

        )
        return self._handle_response(res)

    def update_distribution(
        self, 
        product_id: int,
        distribution: ProductDistributionUpdate
    ) -> dict[str, Any]:
        """
        Update product distribution
        """
        product_path_id = self._validate_id("product_id", product_id)
        distribution_id = self._validate_id("distribution_id", distribution.id)
        payload = distribution.to_dict()
        self._validate_distributions(payload)

        res = self.client.request(
            "PATCH",
            f"api/v1/product/{product_path_id}/distributions",
            json=payload
        )
        return self._handle_response(res)
    

    def delete_distribution(
        self, 
        product_id: int,
        distribution_ids: list[int]
    ) -> dict[str, Any]:
        """
        Bulk delete product distributions
        """
        product_path_id = self._validate_id("product_id", product_id)
        for id in distribution_ids:
            self._validate_id("distribution_id", id)

        res = self.client.request(
            "DELETE",
            f"api/v1/product/{product_path_id}/distributions"
        )
        return self._handle_response(res)

class Variation:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    def regenerate_variation(
        self, 
        product_id: int, 
        variation: ProductVariationCreate
    ) -> dict[str, Any]:
        """
        Regenerate Product Variations
        """ 
        payload = variation.to_dict()
        if not payload:
            raise ValueError("Atleast one field must be present")

        product_id_path = self._validate_id("product_id", product_id)
        res = self.client.request(
            "POST",
            f"/api/v1/product/{product_id_path}/variation",
            json={ 'variations': payload }
        )

        return self._handle_response(res)

    def update_variation(
        self,
        variation_id: int,
        variation: ProductVariationCreate
    ) -> dict[str, Any]:
        """
        Update product variation
        """
        payload: dict[str, Any] = {}
        optional_fields = (
            ("amount"),
            ("name"),
            ('stock')
        )
        for key in optional_fields:
            value = getattr(variation, key)
            if value is not None:
                payload[key] = value

        variation_path_id = self._validate_id("variation_id", variation_id)
        res = self.client.request(
            "PATCH",
            f"api/v1/product/variation/{variation_path_id}",
            json=payload
        )
        return self._handle_response(res)

    def delete_variation(
        self, 
        product_id: int,
        variation_name: str,
        attribute: str
    ) -> dict[str,  Any]:
        """
        Delete product variation
        """
        product_path_id = self._validate_id("product_id", product_id)
        res = self.client.request(
            "DELETE",
            f"/api/v1/product/{product_path_id}/variation/{variation_name}/{attribute}"
        )
        return self._handle_response(res)

class Category:

    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def _validate_id(name: str, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be greater than 0")
        return quote(str(value), safe="")

    def _handle_response(self, response: httpx.Response) -> Any:
        if not response.is_success:
            raise handle_api_exception(response)
        return response.json()

    def create_category(
        self, 
        category: ProductCategoryCreate
    ) -> dict[str, Any]:
        """
        Create Product Category
        """
        if not isinstance(category.name, str) or not category.name.strip():
            raise ValueError('Category name  must be a non empty string')

        payload = category.to_dict()
        res = self.client.request(
            "POST",
            "/api/v1/product/category",
            json=payload
        )
        return self._handle_response(res)


    def list_categories(
        self, 
        limit: int = 10
    ) -> dict[str, Any]:
        """
        Get All Product Categories
        """
        if limit < 1:
            raise ValueError("limit cannot be less than 0")
        res = self.client.request(
            "GET",
            "/api/v1/product/category",
            params={"limit": limit}
        )
        return self._handle_response(res)

    def update_category(
        self,
        category_id: int,
        category_data: ProductCategoryUpdate
    ) -> dict[str, Any]:
        """
        Update product category
        """
        category_path_id = self._validate_id("category_id", category_id)
        payload = category_data.to_dict()
        if not payload:
            raise ValueError("Provide a field to update category")

        res = self.client.request(
            "PATCH",
            f"/api/v1/product/category/{category_path_id}",
            json=payload
        )
        return self._handle_response(res)

    def delete_category(
        self,
        category_id: int
    ) -> dict[str, Any]:
        """
        Delete product category
        """
        category_path_id = self._validate_id("catgory_id", category_id)
        res = self.client.request(
            "DELETE",
            f"/api/v1/product/category/{category_path_id}"
        )
        return self._handle_response(res)