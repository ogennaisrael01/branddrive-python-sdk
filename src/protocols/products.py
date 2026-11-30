from __future__ import annotations

from typing import Any, Protocol, Optional

from ..dataclasses.products import (
    ProductDistributionCreate,
    ProductDistributionUpdate,
    SingleProductCreate,
    UpdateProductData,
    ProductVariationCreate,
    ProductCategoryUpdate, 
    ProductCategoryCreate
)


class _SingleProductAPI(Protocol):
    def create_product(
        self,
        product_data: SingleProductCreate,
    ) -> dict[str, Any]: ...

    def get_variable_product(self, variable_name: str) -> dict[str, Any]: ...

    def update_product(
        self,
        product_id: int,
        product_data: UpdateProductData,
    ) -> dict[str, Any]: ...


class _GroupedProductAPI(Protocol):
    def create_grouped_products(
        self,
        products: list[SingleProductCreate],
    ) -> dict[str, Any]: ...


class _DistributionAPI(Protocol):
    def add_distribution(
        self,
        product_id: int,
        distribution: ProductDistributionCreate,
    ) -> dict[str, Any]: ...

    def update_distribution(
        self,
        product_id: int,
        distribution: ProductDistributionUpdate,
    ) -> dict[str, Any]: ...

    def delete_distribution(
        self,
        product_id: int,
        distribution_ids: list[int],
    ) -> dict[str, Any]: ...


class _PricingDistributionAPI(Protocol):
    def add_pricing_distribution(
        self,
        product_id: int,
        price_distributions: list[dict[str, Any]],
    ) -> dict[str, Any]: ...

    def update_pricing_distribution(
        self,
        product_id: int,
        price_distributions: list[dict[str, Any]],
    ) -> dict[str, Any]: ...

    def delete_pricing_distribution(
        self,
        price_distribution_ids: list[int],
    ) -> dict[str, Any]: ...

class _VariationAPI(Protocol):
    def regenerate_variation(
        self, 
        product_id: int, 
        variation: ProductVariationCreate
    ) -> dict[str, Any]: ...

    def update_variation(
        self,
        variation_id: int,
        variation: ProductVariationCreate
    ) -> dict[str, Any]: ...

    def delete_variation(
        self, 
        product_id: int,
        variation_name: str,
        attribute: str
    ) -> dict[str,  Any]: ...


class _CategoryAPI(Protocol):
    def create_category(
        self, 
        category: ProductCategoryCreate
    ) -> dict[str, Any]:...  

    def list_categories(
        self, 
        limit: int = 10 
    ) -> dict[str, Any]: ...

    def update_category(
        self,
        category_id: int,
        category_data: ProductCategoryUpdate
    ) -> dict[str, Any]: ...

    def delete_category(
        self,
        category_id: int
    ) -> dict[str, Any]: ...

class _ProductAPI(Protocol):
    single: _SingleProductAPI
    grouped: _GroupedProductAPI
    distribution: _DistributionAPI
    pricing_distribution: _PricingDistributionAPI
    variation: _VariationAPI
    category: _CategoryAPI

    def delete_products(
        self,
        product_ids: list[int]

    ) -> dict[str, Any]: ...

    def export_products(
        self,
        export_type: str,
        email: Optional[str] = None,
        branch_id: Optional[int] = None,
        search: Optional[str] = None,
        category_id: Optional[int] = None,
        limit: int = 10,
        offset: int = 0
    ) -> dict[str, Any]: ...

    def list_products(
        self,
        limit: int = 10,
        offset: int = 0,
        search: Optional[str] = None,
        sort: Optional[str] = None
    ) -> dict[str, Any]: ...