
from branddrive import BrandDriveClient

def main() -> None:
    client = BrandDriveClient(timeout=10, max_retries=2)
    try:
        result = client.analytics.get_performance_overview()
        print(result)
    finally:
        client.close()

if __name__ == "__main__":
    main()
