from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.config import get_database
from app.routes import user_routes, org_routes

# 1. Define the lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to DB
    print("Starting up...")
    get_database()
    yield
    # Shutdown: (Optional cleanup code goes here)
    print("Shutting down...")

# 2. Pass lifespan to FastAPI
app = FastAPI(lifespan=lifespan)

app.include_router(user_routes.router)
app.include_router(org_routes.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Organization Management Service"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)