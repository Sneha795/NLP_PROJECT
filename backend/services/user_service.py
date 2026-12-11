from datetime import datetime, timezone
from uuid import uuid4

from utils.auth import hash_password, verify_password
from utils.database import get_database


def create_user(name: str, email: str, password: str, is_admin: bool = False) -> dict:
    db = get_database()
    if db["users"].find_one({"email": email.lower()}):
        raise ValueError("Email already registered")

    user = {
        "_id": str(uuid4()),
        "name": name.strip(),
        "email": email.lower().strip(),
        "password": hash_password(password),
        "is_admin": is_admin,
        "created_at": datetime.now(timezone.utc),
    }
    db["users"].insert_one(user)
    return serialize_user(user)


def authenticate_user(email: str, password: str) -> dict | None:
    db = get_database()
    user = db["users"].find_one({"email": email.lower().strip()})
    if not user or not verify_password(password, user["password"]):
        return None
    return serialize_user(user)


def get_user_by_id(user_id: str) -> dict | None:
    db = get_database()
    user = db["users"].find_one({"_id": user_id})
    return serialize_user(user) if user else None


def serialize_user(user: dict) -> dict:
    return {
        "id": user["_id"],
        "name": user["name"],
        "email": user["email"],
        "is_admin": user.get("is_admin", False),
        "created_at": user.get("created_at"),
    }


def ensure_admin_seed() -> None:
    db = get_database()
    admin_email = "admin@placementai.com"
    if not db["users"].find_one({"email": admin_email}):
        create_user("Admin User", admin_email, "admin123", is_admin=True)
