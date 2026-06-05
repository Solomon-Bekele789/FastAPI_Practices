from pydantic import BaseModel
from typing import Optional

# User schemas
class UserRegister(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# Contact schemas
class ContactSchema(BaseModel):
    name: str
    phone: str
    email: str