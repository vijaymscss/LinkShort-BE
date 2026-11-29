from pydantic import BaseModel, HttpUrl, field_validator
from typing import Optional


class URLCreateRequest(BaseModel):
    original_url: HttpUrl

    @field_validator("original_url")
    @classmethod
    def validate_url_scheme(cls, value):
        if value.scheme not in ["http", "https"]:
            raise ValueError("Only HTTP and HTTPS URLs are allowed")

        return value


class URLCreateResponse(BaseModel):
    original_url: str
    short_code: str
    short_url: str
    is_existing: bool = False