# BrandDrive Python SDK

A Python client for BrandDrive business resources, including customers, products,
invoices, POS, services, vendors, purchase orders, expenses, wallets, payment
links, and analytics.

## Requirements

- Python 3.12 or newer
- A BrandDrive API key

## Installation

Install the package from the repository:

```bash
python -m pip install .
```

For local development:

```bash
python -m pip install -e ".[dev]"
```

## Configuration

Set credentials in environment variables or pass them directly:

```bash
BRANDDRIVE_API_KEY=your-api-key
BRANDDRIVE_BASE_URL=https://api.branddrive.com
```

Copy `.env.example` to `.env` for local development. `.env` is ignored by Git.

## Quick start

```python
from branddrive import BrandDriveClient
from branddrive.dataclasses import CustomerData

with BrandDriveClient() as client:
    customer = CustomerData(
        first_name="Amina",
        branch_id=2,
        birth_day=3,
        birth_month=6,
        email="amina@example.com",
    )
    created = client.customers.create_customer(customer)
    print(created)
```

Credentials can also be supplied explicitly:

```python
client = BrandDriveClient(
    api_key="your-api-key",
    base_url="https://api.branddrive.com",
    timeout=10,
    max_retries=3,
)
```

Always close a client that is not used as a context manager:

```python
client.close()
```

## Resources

- `client.customers`
- `client.invoices`
- `client.products`
- `client.pos`
- `client.services`
- `client.vendors`
- `client.purchase_orders`
- `client.expenses`
- `client.wallets`
- `client.payment_links`
- `client.analytics`

Payload dataclasses are available under `branddrive.dataclasses`, for example
`from branddrive.dataclasses import CustomerData`.

## Error handling

```python
from branddrive.exceptions import APIException

try:
    client.customers.list_cusotmers(limit=10)
except APIException as exc:
    print(exc.status_code, exc.request_id, exc)
```

API methods return decoded JSON dictionaries. Export and download methods may
return `bytes`.

## Development

```bash
python -m pytest
python -m build
```

The build produces an installable wheel and source distribution in `dist/`.

See [deployment notes](docs/deployment.md) and [API usage](docs/api.md).