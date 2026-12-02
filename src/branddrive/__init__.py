from typing import TYPE_CHECKING, Any

version = '0.1.1'
if TYPE_CHECKING:
    from .client import BrandDriveClient
    from .exceptions import APIException, InvalidAPIKeyException, InvalidBaseURLException

def __getattr__(name: str) -> Any:
    if name == "BrandDriveClient":
        from .client import BrandDriveClient

        return BrandDriveClient
    if name in {
        "APIException",
        "InvalidAPIKeyException",
        "InvalidBaseURLException",
    }:
        from .exceptions import (
            APIException,
            InvalidAPIKeyException,
            InvalidBaseURLException,
        )

        return locals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "BrandDriveClient",
    "APIException",
    "InvalidAPIKeyException",
    "InvalidBaseURLException"
]