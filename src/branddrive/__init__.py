from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .client import BrandDriveClient


def __getattr__(name: str) -> Any:
    if name == "BrandDriveClient":
        from .client import BrandDriveClient

        return BrandDriveClient
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["BrandDriveClient"]