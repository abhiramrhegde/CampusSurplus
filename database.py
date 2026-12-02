import os
import json

# Define file paths
USERS_FILE = "users.json"
BOOKS_FILE = "books.json"
ORDERS_FILE = "orders.json"
UPLOADS_DIR = "uploads"

# Ensure necessary files and folders exist on startup
def init_db():
    if not os.path.exists(UPLOADS_DIR):
        os.makedirs(UPLOADS_DIR)
        
    for filename in [USERS_FILE, BOOKS_FILE, ORDERS_FILE]:
        if not os.path.exists(filename):
            with open(filename, "w") as f:
                json.dump([], f)

# --- USER FUNCTIONS ---
def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_user(user_data):
    users = load_users()
    users.append(user_data)
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def get_user_by_phone(phone):
    users = load_users()
    for user in users:
        if user.get("phone") == phone:
            return user
    return None

# --- BOOK FUNCTIONS ---
def load_books():
    if not os.path.exists(BOOKS_FILE):
        return []
    with open(BOOKS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_book(book_data):
    books = load_books()
    books.append(book_data)
    with open(BOOKS_FILE, "w") as f:
        json.dump(books, f, indent=4)

def update_book_quantity(book_id, new_quantity):
    books = load_books()
    for book in books:
        if book.get("id") == book_id:
            book["quantity"] = new_quantity
            break
    with open(BOOKS_FILE, "w") as f:
        json.dump(books, f, indent=4)

# --- ORDER FUNCTIONS ---
def load_orders():
    if not os.path.exists(ORDERS_FILE):
        return []
    with open(ORDERS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_order(order_data):
    orders = load_orders()
    orders.append(order_data)
    with open(ORDERS_FILE, "w") as f:
        json.dump(orders, f, indent=4)