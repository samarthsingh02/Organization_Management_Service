from pydantic import BaseModel, EmailStr
from typing import Optional

# Schema for creating an organization (Req 1 Input)
class OrgCreateRequest(BaseModel):
    organization_name: str
    email: EmailStr
    password: str

# Schema for the response
class OrgResponse(BaseModel):
    message: str
    organization_name: str
    collection_name: str
    admin_email: EmailStr

# Schema for updating an organization (Req 3 Input)
class OrgUpdateRequest(BaseModel):
    organization_name: str
    email: EmailStr
    password: str