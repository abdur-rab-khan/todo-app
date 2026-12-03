from pydantic import BaseModel


class APIResponse[T](BaseModel):
    status: int = 200
    message: str = ""
    data: T | None
