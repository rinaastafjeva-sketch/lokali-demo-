from pydantic import BaseModel


class LoginIn(BaseModel):
    email: str
    password: str


class RegisterIn(BaseModel):
    name: str
    email: str
    password: str


class ReviewIn(BaseModel):
    text: str


class ModerateIn(BaseModel):
    status: str


class CollectionIn(BaseModel):
    title: str
    description: str = ""