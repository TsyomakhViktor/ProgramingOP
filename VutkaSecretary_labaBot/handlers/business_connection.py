from aiogram import Router
from aiogram.types import BusinessConnection


router = Router(name="business_connections")


async def handle_business_connection(connection: BusinessConnection) -> None:
    print("\n" + "=" * 60)
    print("🔗 BUSINESS CONNECTION")
    print("=" * 60)
    print(f"Connection ID: {connection.id}")
    print(f"Business user ID: {connection.user.id}")
    print(f"Enabled: {connection.is_enabled}")


router.observers["business_connection"].register(handle_business_connection)
