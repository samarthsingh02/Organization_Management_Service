import os
import truststore
truststore.inject_into_ssl()
from pymongo import MongoClient
from dotenv import load_dotenv

# 1. Load variables from .env file
load_dotenv()

# 2. Get the URI
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "organization_db"


# 3. Create a function to get the database client
def get_database():
    if not MONGO_URI:
        raise ValueError("No MONGO_URI found in .env file")

    try:
        # Create a new client and connect to the server
        client = MongoClient(MONGO_URI)

        # Send a ping to confirm a successful connection
        client.admin.command('ping')
        print("Pinged your deployment. You successfully connected to MongoDB!")

        # Return the client (or a specific database if you prefer)
        return client[DB_NAME]

    except Exception as e:
        print(f"Connection failed: {e}")
        return None


# Test the connection immediately when this file is run
if __name__ == "__main__":
    get_database()