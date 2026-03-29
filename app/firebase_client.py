# app/firebase_client.py

import firebase_admin
from firebase_admin import credentials, db
from typing import Optional, Dict, Any, List

# Firebase configuration
FIREBASE_KEY_PATH = "app/serviceAccountKey.json"
DATABASE_URL = "https://lewissolution-2c7ce-default-rtdb.firebaseio.com/"

# -------------------------
# Initialize Firebase safely
# -------------------------
try:
    if not firebase_admin._apps:
        cred = credentials.Certificate(FIREBASE_KEY_PATH)
        firebase_admin.initialize_app(cred, {
            "databaseURL": DATABASE_URL
        })
except Exception as e:
    print("Firebase initialization error:", e)


# -------------------------
# Database references
# -------------------------
root_ref = db.reference("/")
users_ref = root_ref.child("users")
transactions_ref = root_ref.child("transactions")
items_ref = root_ref.child("items")


# -------------------------
# USER FUNCTIONS
# -------------------------

def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """Find user by username"""
    users = users_ref.get() or {}

    for uid, info in users.items():
        if info.get("username") == username:
            return info

    return None


def create_user(username: str, password: str, role: str = "normal") -> str:
    """Create new user"""

    new_user = users_ref.push()

    new_user.set({
        "username": username,
        "password": password,  # ⚠️ Hash this in production
        "role": role
    })

    return new_user.key


# -------------------------
# ITEM FUNCTIONS
# -------------------------

def get_items() -> Dict[str, Any]:
    """Get all items"""
    return items_ref.get() or {}


def add_item(name: str, price: float):
    """Add item to inventory"""

    item_ref = items_ref.push()

    item_ref.set({
        "name": name,
        "price": price
    })


# -------------------------
# TRANSACTION FUNCTIONS
# -------------------------

def get_transactions_for_user(username: str) -> List[Dict[str, Any]]:
    """Get all transactions belonging to a user"""

    transactions = transactions_ref.get() or {}

    return [
        t for t in transactions.values()
        if t.get("username") == username
    ]


def add_transaction(
    username: str,
    item: str,
    quantity: int,
    amount: float,
    date: str,
    time: str
) -> str:
    """Add a transaction"""

    trans_ref = transactions_ref.push()

    trans_ref.set({
        "username": username,
        "item": item,
        "quantity": quantity,
        "amount": amount,
        "date": date,
        "time": time
    })

    return trans_ref.key