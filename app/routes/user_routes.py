from fastapi import APIRouter, HTTPException, status
from app.models.user_model import UserCreate, UserResponse
from app.config import get_database
from passlib.context import CryptContext

# Setup router
router = APIRouter()

# Setup password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate):
    db = get_database()
    users_collection = db["users"]  # Creates a 'users' collection automatically

    # 1. Check if email already exists
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. Check if username already exists
    if users_collection.find_one({"username": user.username}):
        raise HTTPException(status_code=400, detail="Username already taken")

    # 3. Hash the password
    hashed_password = pwd_context.hash(user.password)

    # 4. Create user document
    new_user = {
        "username": user.username,
        "email": user.email,
        "password": hashed_password
    }

    # 5. Insert into MongoDB
    result = users_collection.insert_one(new_user)

    # 6. Return the created user (convert ObjectId to string if needed,
    # but for now we just return the data we have + the new ID)
    return {
        "id": str(result.inserted_id),
        "username": new_user["username"],
        "email": new_user["email"]
    }