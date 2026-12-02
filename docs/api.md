# API usage

Create one `BrandDriveClient` and use its resource properties. The SDK sends JSON
for normal payloads and multipart form data for CSV imports.

## Customers

```python
from branddrive import BrandDriveClient
from branddrive.dataclasses import CustomerData, UpdateCustomerData

with BrandDriveClient() as client:
    created = client.customers.create_customer(
        CustomerData(
            first_name="Amina",
            branch_id=1,
            birth_day=3,
            birth_month=6,
        )
    )

    customer_id = created["data"]["id"]
    client.customers.update_customer(
        customer_id,
        UpdateCustomerData(email="new@example.com"),
    )
    client.customers.export(email="amina@example.com", file_type="csv")
    client.customers.import_csv("customers.csv")
```

## Products

```python
from branddrive import BrandDriveClient
from branddrive.dataclasses import SingleProductCreate

with BrandDriveClient() as client:
    client.products.single.create_product(
        SingleProductCreate(
            name="Laptop",
            category_id=12,
            selling_price=500,
            cost_price=350,
            branch_id=3,
        )
    )
```

## Retries

The client retries transport errors and HTTP 500 responses using exponential
backoff. `max_retries` controls the number of retry attempts after the initial
request.

## Validation and exceptions

- Invalid required configuration raises `InvalidAPIKeyException` or
  `InvalidBaseURLException`.
- Resource identifiers and pagination values are validated before requests.
- Non-success API responses raise `APIException`.
- Network failures that exhaust retries are re-raised as `httpx` transport errors.
