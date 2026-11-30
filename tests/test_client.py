
from src.branddrive.client import Client, BrandDriveClient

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
        