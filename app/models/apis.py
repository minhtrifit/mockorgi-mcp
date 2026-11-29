from typing import Literal

from pydantic import BaseModel

ApiMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


class ApiQueryInput(BaseModel):
    name: str
    value: str


class ApiHeaderInput(BaseModel):
    name: str
    value: str


class ApiBodyInput(BaseModel):
    data: str | None = None


class ApiResponseInput(BaseModel):
    name: str
    status: int
    response: str
    queries: list[ApiQueryInput]
    headers: list[ApiHeaderInput]
    body: ApiBodyInput | None = None


class ApiDefinitionInput(BaseModel):
    name: str
    method: ApiMethod
    responses: list[ApiResponseInput]
