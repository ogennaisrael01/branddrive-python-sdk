

def validate_pagination(limit: int, offset: int) -> None:
    for name, value in (("limit", limit), ("offset", offset)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
    if limit < 1:
        raise ValueError("limit must be greater than 0")
    if offset < 0:
        raise ValueError("offset must be greater than or equal to 0")
