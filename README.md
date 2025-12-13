# Organization Management Service

A Multi-Tenant Backend Service built with FastAPI and MongoDB.

## Features
* **Multi-Tenancy:** Automatically creates dedicated collections (`org_name`) for each new organization.
* **Dynamic Migration:** Renaming an organization automatically migrates all data to a new collection.
* **Authentication:** JWT-based Admin login and protection.
* **Master Database:** Centralized metadata management.

## Tech Stack
* **Framework:** Python FastAPI
* **Database:** MongoDB (using PyMongo)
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
    MONGO_URI=mongodb://localhost:27017
    SECRET_KEY=your_secret_key
    ALGORITHM=HS256
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ```
4.  **Run the Server:**
    ```bash
    python main.py
    ```
5.  **Access Documentation:**
    Open `http://127.0.0.1:8000/docs` to use the Swagger UI.

## API Endpoints
* `POST /org/create`: Register a new Organization & Admin.
* `GET /org/get`: Fetch organization details.
* `PUT /org/update`: Rename org and migrate data.
* `DELETE /org/delete`: Remove org and drop collection.
* `POST /admin/login`: Get Access Token.