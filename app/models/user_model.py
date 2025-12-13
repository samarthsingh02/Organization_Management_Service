from pydantic import BaseModel, EmailStr, Field
from typing import Optional


# 1. Schema for receiving data (e.g. when registering)
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)


# 2. Schema for returning data (we hide the password!)
class UserResponse(BaseModel):
    id: str
    username: str
    email: EmailStr

    # This config allows Pydantic to read data even if it's not a dict
    class Config:
        from_attributes = True

# 3. Schema for the Login Request
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# 4. Schema for the Token Response
class Token(BaseModel):
    access_token: str
    token_type: str