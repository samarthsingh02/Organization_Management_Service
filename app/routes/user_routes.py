from datetime import timedelta
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm # <--- CHANGED THIS
from app.models.user_model import Token
from app.utils.auth import verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.config import get_database

router = APIRouter()


@router.post("/admin/login", response_model=Token)
def admin_login(form_data: OAuth2PasswordRequestForm = Depends()):  # <--- CHANGED THIS
    db = get_database()
    users_collection = db["users"]

    # Swagger UI sends the email in the 'username' field
    # So we search for email=form_data.username
    user = users_collection.find_one({"email": form_data.username})

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # Verify password
    if not verify_password(form_data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # Create Access Token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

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