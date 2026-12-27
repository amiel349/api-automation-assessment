from pydantic import Field, SecretStr

from models.base import ApiModel


class LoginResponse(ApiModel):
    id: int = Field(gt=0)
    username: str
    email: str
    access_token: SecretStr = Field(min_length=1)
    refresh_token: SecretStr = Field(min_length=1)


class User(ApiModel):
    id: int = Field(gt=0)
    username: str
    email: str
    first_name: str
    last_name: str
