# BrandDrive Python SDK

The BrandDrive Python SDK provides a synchronous Python client for the BrandDrive
API. It groups API operations into resource objects, handles authentication and
HTTP requests, and provides dataclasses for constructing request payloads.

The SDK supports customers, invoices, products, point of sale (POS), services,
vendors, purchase orders, expenses, wallets, payment links, and analytics.

## Requirements

- Python 3.12 or newer
- A BrandDrive API key with access to the API operations you intend to use

## Install

Install the published package from PyPI:

```bash
python -m pip install branddrive-python-sdk
```

To upgrade to the latest version:
 
```bash
pip install --upgrade branddrive-python-sdk
```

In a project using a dependency file, add `branddrive-python-sdk` to that file
and pin the version your application has tested.

## Configure credentials

The client reads its default credentials from environment variables:

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `BRANDDRIVE_API_KEY` | Yes | None | API key sent as a Bearer token |
| `BRANDDRIVE_BASE_URL` | No | `https://api.branddrive.com` | API base URL |

Set them in your shell or your deployment platform's secret manager. For local
development, the package also loads a `.env` file from the current working
directory if `python-dotenv` can find one. Never commit real API keys.

PowerShell:

```powershell
$env:BRANDDRIVE_API_KEY = "your-api-key"
$env:BRANDDRIVE_BASE_URL = "https://api.branddrive.com"
```

Linux or macOS:

```bash
export BRANDDRIVE_API_KEY="your-api-key"
export BRANDDRIVE_BASE_URL="https://api.branddrive.com"
```

You can also pass credentials directly to the client constructor. Explicit
arguments override the environment-derived defaults.

## Quick start

```python
from branddrive import BrandDriveClient
from branddrive.dataclasses import CustomerData

customer_data = CustomerData(
    first_name="Amina",
    branch_id=2,
    birth_day=3,
    birth_month=6,
    email="amina@example.com",
)

# The client closes its HTTP connection pool when the block exits.
with BrandDriveClient() as client:
    result = client.customers.create_customer(customer_data)
    print(result)
```

The response is the decoded JSON body returned by the BrandDrive API. The SDK
does not convert responses into response dataclasses.

## Creating and configuring the client

```python
from branddrive import BrandDriveClient

client = BrandDriveClient(
    api_key="your-api-key",
    base_url="https://api.branddrive.com",
    timeout=10,
    max_retries=3,
)
try:
    overview = client.analytics.get_performance_overview()
    print(overview)
finally:
    client.close()
```

`timeout` is the HTTP request timeout in seconds. The generic
`client.request(method, path, ...)` helper retries transport errors and HTTP 500
responses using exponential backoff. `max_retries` is the number of retry
attempts after the initial request. Resource methods use the underlying HTTPX
client directly, so they do not currently use this retry helper.

Prefer the context-manager form for normal application code so the underlying
HTTP connection pool is always closed.

## Available resources

Use the corresponding property on a `BrandDriveClient` instance:

| Property | Area |
| --- | --- |
| `client.customers` | Customer records, CSV import/export |
| `client.invoices` | Invoices, procurements, recurring schedules |
| `client.products` | Products, categories, variations, distributions |
| `client.pos` | POS orders, payments, and procurements |
| `client.services` | Services and service categories |
| `client.vendors` | Vendors, CSV import/export |
| `client.purchase_orders` | Purchase orders, procurements, payments |
| `client.expenses` | Expenses, procurements, and payments |
| `client.wallets` | Wallet details, transfers, funding, transactions |
| `client.payment_links` | Payment links, categories, and payments |
| `client.analytics` | Sales, performance, payment, and other analytics |

Resource methods generally return dictionaries containing the API's JSON
response. Methods that download a file, such as exports and invoice previews,
return `bytes`. CSV imports accept a filesystem path to a `.csv` file.

For example, product methods are grouped by operation:

```python
from branddrive import BrandDriveClient
from branddrive.dataclasses import SingleProductCreate

product_data = SingleProductCreate(
    name="Laptop",
    category_id=12,
    selling_price=500,
    cost_price=350,
    branch_id=3,
)

with BrandDriveClient() as client:
    result = client.products.single.create_product(product_data)
```

Payload dataclasses are available from `branddrive.dataclasses`. Resource
classes can be imported from `branddrive.resources` or their resource modules
when needed.

## Errors

```python
from branddrive import APIException, BrandDriveClient

try:
    with BrandDriveClient() as client:
        result = client.customers.retrieve_customer(customer_id=123)
except APIException as exc:
    # API errors include the HTTP status code and, when provided, request ID.
    print(exc.status_code, exc.request_id, str(exc))
```

Missing credentials raise `InvalidAPIKeyException`; an empty API base URL raises
`InvalidBaseURLException`. Resource methods may also raise `TypeError` or
`ValueError` when their arguments fail local validation. If
`client.request()` exhausts retries after a network failure, it re-raises the
underlying `httpx` transport exception.

## API reference and development

See the [API usage guide](https://github.com/ogennaisrael01/branddrive-python-sdk/blob/main/docs/api.md)
for more examples. The SDK source and tests are available in the
[GitHub repository](https://github.com/ogennaisrael01/branddrive-python-sdk).

To run tests or build the package from a checkout, first clone the repository
and change to its directory, then install its development dependencies:

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m build
```