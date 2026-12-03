import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Define file paths
USERS_FILE = BASE_DIR / "users.json"
BOOKS_FILE = BASE_DIR / "books.json"
ORDERS_FILE = BASE_DIR / "orders.json"
UPLOADS_DIR = BASE_DIR / "uploads"


# Ensure necessary files and folders exist on startup
def init_db():
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

    for filepath in [USERS_FILE, BOOKS_FILE, ORDERS_FILE]:
        if not filepath.exists():
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump([], f)


# --- USER FUNCTIONS ---
def load_users():
    if not USERS_FILE.exists():
        return []
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_user(user_data):
    users = load_users()
    users.append(user_data)
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4)


def get_user_by_phone(phone):
    users = load_users()
    for user in users:
        if user.get("phone") == phone:
            return user
    return None


# --- BOOK FUNCTIONS ---
def load_books():
    if not BOOKS_FILE.exists():
        return []
    with open(BOOKS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_book(book_data):
    books = load_books()
    books.append(book_data)
    with open(BOOKS_FILE, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=4)


def update_book_quantity(book_id, new_quantity):
    books = load_books()
    for book in books:
        if book.get("id") == book_id:
            book["quantity"] = new_quantity
            break
    with open(BOOKS_FILE, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=4)


# --- ORDER FUNCTIONS ---
def load_orders():
    if not ORDERS_FILE.exists():
        return []
    with open(ORDERS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_order(order_data):
    orders = load_orders()
    orders.append(order_data)
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=4)