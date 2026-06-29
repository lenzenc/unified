from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel

T = TypeVar("T")


class PaginationParams:
    def __init__(
        self,
        limit: int = Query(default=50, ge=1, le=500, description="Number of results to return"),
        offset: int = Query(default=0, ge=0, description="Number of results to skip"),
    ):
        self.limit = limit
        self.offset = offset


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int

    model_config = {"arbitrary_types_allowed": True}
