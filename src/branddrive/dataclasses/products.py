from __future__ import annotations

from typing import Optional, Any
from dataclasses import dataclass

from ._utils import omit_none

@dataclass
class ProcurementData:
    """A product procurement associated with an invoice."""

    product_id: int
    description: str
    price: int
    quantity: int
    is_tax_added: bool = False
    tax: int = 0

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "productId": self.product_id,
            "description": self.description,
            "price": self.price,
            "quantity": self.quantity,
            "isTaxAdded": self.is_tax_added,
            "tax": self.tax,
        })


@dataclass
class UpdateProcurementData:
    """Partial product-procurement fields for a PATCH request."""

    product_id: Optional[int] = None
    description: Optional[str] = None
    price: Optional[int] = None
    quantity: Optional[int] = None
    is_tax_added: Optional[bool] = None
    tax: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "productId": self.product_id,
            "description": self.description,
            "price": self.price,
            "quantity": self.quantity,
            "isTaxAdded": self.is_tax_added,
            "tax": self.tax,
        })


@dataclass
class SingleProductCreate:
    """Fields used to create a single product."""

    name: str
    category_id: int
    selling_price: int
    cost_price: int
    branch_id: int
    product_type: str = "SINGLE"
    description: Optional[str] = None
    type: str = "SINGLE"

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "type": self.type,
            "productType": self.product_type,
            "name": self.name,
            "categoryId": self.category_id,
            "description": self.description,
            "sellingPrice": self.selling_price,
            "costPrice": self.cost_price,
            "branchId": self.branch_id,
        })


@dataclass
class UpdateProductData:
    """Partial fields used to update a product."""

    description: Optional[str] = None
    stock: Optional[int] = None
    name: Optional[str] = None
    minimum_stock_alert: Optional[int] = None
    selling_price: Optional[int] = None
    markup: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "description": self.description,
            "stock": self.stock,
            "name": self.name,
            "minimumStockAlert": self.minimum_stock_alert,
            "sellingPrice": self.selling_price,
            "markup": self.markup,
        })

@dataclass
class ProductDistributionCreate:
    damaged_stock: Optional[int] = 0
    health_stock: Optional[int] = 0
    expired_stock: Optional[int] = 0
    returned_stock: Optional[int] = 0
    branch_id: Optional[int] = 0
    discount: Optional[int] = 0

    def to_dict(self) -> dict[str, Any]:

        return omit_none({
            "damagedStock": self.damaged_stock,
            "healthStock": self.health_stock,
            "expiredStock": self.expired_stock,
            "returnedStock": self.returned_stock,
            "branchId": self.branch_id,
            "discount": self.discount
        })

@dataclass
class ProductDistributionUpdate(ProductDistributionCreate):
    id: int = 1

    def to_dict(self) -> dict[str, Any]:
        return omit_none({
            "damagedStock": self.damaged_stock,
            "healthStock": self.health_stock,
            "expiredStock": self.expired_stock,
            "returnedStock": self.returned_stock,
            "branchId": self.branch_id,
            "discount": self.discount,
        })

@dataclass
class ProductVariationCreate:
    amount: Optional[int] = 0
    name: Optional[str] = None
    stock: Optional[int] = 0

    def to_dict(self) -> dict[str, str | int | None]:
        return omit_none({
            "amount": self.amount,
            "name": self.name,
            "stock": self.stock,
        })

@dataclass
class ProductCategoryCreate:
    name: str
    description: str

    def to_dict(self) -> dict[str, str]:
        return omit_none({
            "name": self.name,
            "description": self.description,
        })

@dataclass
class ProductCategoryUpdate:
    name: Optional[str] = None
    description: Optional[str] = None

    def to_dict(self) -> dict[str, str]:
        return omit_none({
            "name": self.name,
            "description": self.description,
        })