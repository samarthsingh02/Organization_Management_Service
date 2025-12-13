from fastapi import APIRouter, HTTPException, status
from app.models.org_model import OrgCreateRequest, OrgResponse
from app.config import get_database
from passlib.context import CryptContext

router = APIRouter()
# We need password hashing here
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/org/create", response_model=OrgResponse, status_code=status.HTTP_201_CREATED)
def create_organization(org_data: OrgCreateRequest):
    db = get_database()

    # 1. Master Database Collections
    orgs_collection = db["organizations"]
    users_collection = db["users"]

    # 2. Validate Organization Name (Must be unique)
    if orgs_collection.find_one({"organization_name": org_data.organization_name}):
        raise HTTPException(status_code=400, detail="Organization name already exists")

    # 3. Validate Admin Email (Must be unique)
    if users_collection.find_one({"email": org_data.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    # 4. Generate Dynamic Collection Name (e.g., "org_tesla")
    # We clean the name to make it safe for MongoDB
    safe_name = org_data.organization_name.replace(" ", "_").lower()
    dynamic_collection_name = f"org_{safe_name}"

    # 5. Create the Admin User in Master DB
    hashed_password = pwd_context.hash(org_data.password)
    new_admin = {
        "email": org_data.email,
        "password": hashed_password,
        "role": "admin",
        "organization_name": org_data.organization_name
    }
    users_collection.insert_one(new_admin)

    # 6. Store Organization Metadata in Master DB
    new_org = {
        "organization_name": org_data.organization_name,
        "collection_name": dynamic_collection_name,
        "admin_email": org_data.email
    }
    orgs_collection.insert_one(new_org)

    # 7. (Optional) Initialize the Dynamic Collection
    # This effectively "creates" the collection by inserting a config doc
    db[dynamic_collection_name].insert_one({
        "type": "config",
        "info": f"Collection for {org_data.organization_name}"
    })

    return {
        "message": "Organization created successfully",
        "organization_name": new_org["organization_name"],
        "collection_name": new_org["collection_name"],
        "admin_email": new_org["admin_email"]
    }