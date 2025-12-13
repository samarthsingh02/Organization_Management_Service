from datetime import timedelta
from fastapi import APIRouter, HTTPException, status
from app.models.user_model import UserLogin, Token
from app.utils.auth import verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.config import get_database

router = APIRouter()


# REQ 5: Endpoint is now /admin/login
@router.post("/admin/login", response_model=Token)
def admin_login(form_data: UserLogin):
    db = get_database()
    users_collection = db["users"]

    # 1. Find user by email
    user = users_collection.find_one({"email": form_data.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # 2. Verify password
    if not verify_password(form_data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # 3. Create Access Token with Organization Info
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # We add 'org' to the token payload so we know which collection to access later
    token_payload = {
        "sub": user["email"],
        "org": user.get("organization_name"),
        "role": user.get("role")
    }

    access_token = create_access_token(
        data=token_payload,
        expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}