from pydantic import BaseModel, EmailStr, Field
from typing import Annotated
from datetime import date


class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str


class ContactBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    birthday: date

class ContactCreate(ContactBase):
    pass

class ContactUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    birthday: date | None = None

class ContactOut(ContactBase):
    id: int
    class Config:
        from_attributes = True
from pydantic import BaseModel, EmailStr

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    verified: bool

    class Config:
         from_attributes = True
class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetSet(BaseModel):
    token: str
    new_password: Annotated[str, Field(min_length=8)]
from pydantic import BaseModel, EmailStr

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetSet(BaseModel):
    token: str
    new_password: str
