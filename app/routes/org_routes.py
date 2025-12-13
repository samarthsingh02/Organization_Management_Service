from fastapi import APIRouter, HTTPException, status, Depends
from app.models.org_model import OrgCreateRequest, OrgResponse, OrgUpdateRequest
from app.config import get_database
from app.utils.auth import get_current_user
from passlib.context import CryptContext

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# --- 1. CREATE ORGANIZATION ---
@router.post("/org/create", response_model=OrgResponse, status_code=status.HTTP_201_CREATED)
def create_organization(org_data: OrgCreateRequest):
    db = get_database()
    orgs_collection = db["organizations"]
    users_collection = db["users"]

    if orgs_collection.find_one({"organization_name": org_data.organization_name}):
        raise HTTPException(status_code=400, detail="Organization name already exists")

    if users_collection.find_one({"email": org_data.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    safe_name = org_data.organization_name.replace(" ", "_").lower()
    dynamic_collection_name = f"org_{safe_name}"

    hashed_password = pwd_context.hash(org_data.password)
    new_admin = {
        "email": org_data.email,
        "password": hashed_password,
        "role": "admin",
        "organization_name": org_data.organization_name
    }
    users_collection.insert_one(new_admin)

    new_org = {
        "organization_name": org_data.organization_name,
        "collection_name": dynamic_collection_name,
        "admin_email": org_data.email
    }
    orgs_collection.insert_one(new_org)

    db[dynamic_collection_name].insert_one({"type": "config", "info": f"Collection for {org_data.organization_name}"})

    return {
        "message": "Organization created successfully",
        "organization_name": new_org["organization_name"],
        "collection_name": new_org["collection_name"],
        "admin_email": new_org["admin_email"]
    }


# --- 2. GET ORGANIZATION (Req 2) ---
@router.get("/org/get")
def get_organization(organization_name: str):
    db = get_database()
    org = db["organizations"].find_one({"organization_name": organization_name})

    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    return {
        "organization_name": org["organization_name"],
        "collection_name": org["collection_name"],
        "admin_email": org["admin_email"]
    }


# --- 3. UPDATE ORGANIZATION (Req 3) ---
@router.put("/org/update")
def update_organization(org_data: OrgUpdateRequest):
    db = get_database()
    orgs_collection = db["organizations"]
    users_collection = db["users"]

    # 1. Find the current admin to know which org they control
    current_admin = users_collection.find_one({"email": org_data.email})
    if not current_admin or not pwd_context.verify(org_data.password, current_admin["password"]):
        raise HTTPException(status_code=401, detail="Invalid admin credentials")

    old_org_name = current_admin["organization_name"]
    old_org = orgs_collection.find_one({"organization_name": old_org_name})

    if not old_org:
        raise HTTPException(status_code=404, detail="Original organization not found")

    # 2. Check if NEW name is taken
    if org_data.organization_name != old_org_name:
        if orgs_collection.find_one({"organization_name": org_data.organization_name}):
            raise HTTPException(status_code=400, detail="New organization name already exists")

    # 3. Rename the Dynamic Collection (Migration)
    safe_name = org_data.organization_name.replace(" ", "_").lower()
    new_collection_name = f"org_{safe_name}"
    old_collection_name = old_org["collection_name"]

    if old_collection_name != new_collection_name:
        # MongoDB Rename Command: Efficiently migrates data
        try:
            db[old_collection_name].rename(new_collection_name)
        except Exception as e:
            # If old collection didn't exist, just create new one
            db.create_collection(new_collection_name)

    # 4. Update Master Metadata
    orgs_collection.update_one(
        {"organization_name": old_org_name},
        {"$set": {"organization_name": org_data.organization_name, "collection_name": new_collection_name}}
    )

    # 5. Update Admin User Record
    users_collection.update_one(
        {"email": org_data.email},
        {"$set": {"organization_name": org_data.organization_name}}
    )

    return {"message": "Organization updated and data migrated successfully", "new_name": org_data.organization_name}


# --- 4. DELETE ORGANIZATION (Req 4) ---
@router.delete("/org/delete")
def delete_organization(organization_name: str, current_user: dict = Depends(get_current_user)):
    # Security: Ensure the logged-in user owns the org they are deleting
    if current_user.get("organization_name") != organization_name:
        raise HTTPException(status_code=403, detail="You are not authorized to delete this organization")

    db = get_database()
    org_doc = db["organizations"].find_one({"organization_name": organization_name})

    if not org_doc:
        raise HTTPException(status_code=404, detail="Organization not found")

    # 1. Drop the Dynamic Collection
    collection_name = org_doc["collection_name"]
    db.drop_collection(collection_name)

    # 2. Remove Metadata
    db["organizations"].delete_one({"organization_name": organization_name})

    # 3. Remove Admin User (Optional, but clean)
    db["users"].delete_one({"email": current_user["email"]})

    return {"message": f"Organization {organization_name} and its data have been deleted"}