from src.branddrive import BrandDriveClient
from src.resources import CustomerData

def testapi(customer_data: CustomerData):
    client = BrandDriveClient(timeout=10, max_retries=2)
    result = client.products.
    print(result)
if __name__ == "__main__":
    customer = CustomerData(
        first_name="Amina",
        branch_id=1,
        birth_day=15,
        birth_month=6,
        email="amina@example.com",  # optional
    )
    testapi(customer)
