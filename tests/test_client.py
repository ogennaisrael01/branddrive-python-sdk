
from branddrive.client import Client, BrandDriveClient
import httpx

class TestClient:

    def test_client_initialization(self):

        api_key = "test_api_key"
        base_url = "https://api.branddrive.com"
        client = Client(api_key=api_key, base_url=base_url)

        assert client is not None
        assert client.api_key == api_key
        assert client.base_url == base_url
        assert client.timeout == 30  # Default timeout

    def test_branddrive_client_initialization(self):
        api_key = "test_api_key"
        base_url = "https://api.branddrive.com"
        timeout = 10
        max_retries = 3

        client = BrandDriveClient(api_key=api_key, base_url=base_url, timeout=timeout, max_retries=max_retries)

        assert client is not None
        assert client._httpx is not None
        assert client.vendors is not None
        assert client.purchase_orders is not None
        assert client.expenses is not None
        assert client.wallets is not None
        assert client.payment_links is not None
        assert client.analytics is not None

    def test_client_sets_content_type_for_request_body(self):
        http_client = Client(
            api_key="test_api_key",
            base_url="https://api.branddrive.com",
        )._client()
        try:
            json_request = http_client.build_request(
                "POST",
                "/vendor",
                json={"firstname": "Amina"},
            )
            multipart_request = http_client.build_request(
                "POST",
                "/vendor/import",
                files={"Data": ("vendors.csv", b"firstname\nAmina", "text/csv")},
            )
        finally:
            http_client.close()

        assert json_request.headers["content-type"] == "application/json"
        assert multipart_request.headers["content-type"].startswith(
            "multipart/form-data; boundary="
        )
        