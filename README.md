# Organization Management Service

A Multi-Tenant Backend Service built with FastAPI and MongoDB.

## Features
* **Multi-Tenancy:** Automatically creates dedicated collections (`org_name`) for each new organization.
* **Dynamic Migration:** Renaming an organization automatically migrates all data to a new collection using MongoDB's atomic rename.
* **Authentication:** JWT-based Admin login with role-based protection.
* **Master Database:** Centralized metadata management.

## Tech Stack
* **Framework:** Python FastAPI
* **Database:** MongoDB (using PyMongo & Truststore for SSL)
* **Auth:** JWT (Python-Jose) + Bcrypt (Passlib)

## Setup Instructions
1.  **Clone the repository**
2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Environment Setup:**
    Create a `.env` file in the root directory:
    ```env
    MONGO_URI=mongodb+srv://<your_connection_string> 
    # OR for local: MONGO_URI=mongodb://localhost:27017
    SECRET_KEY=supersecretkey
    ALGORITHM=HS256
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ```
4.  **Run the Server:**
    ```bash
    python main.py
    ```
5.  **Access Documentation:**
    Open `http://127.0.0.1:8000/docs` to use the Swagger UI.

## Design Choices & Trade-offs
* **Architecture:** I chose a **"Collection-based Multi-tenancy"** approach. Each organization gets its own collection (`org_{name}`).
    * *Trade-off:* This provides excellent data isolation and easy backups per tenant. However, in a massive scale (100k+ tenants), this could strain MongoDB's namespace limits compared to a single-collection "row-based" approach.
* **Migration Strategy:** The `PUT` endpoint uses MongoDB's native `rename` command.
    * *Trade-off:* This is atomic and fast for single-instance databases but requires care in sharded cluster environments.