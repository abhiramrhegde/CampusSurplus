import json
import os
import random
import shutil
import uuid
import database as db

SOURCE_IMAGES = [
    os.path.join("sample_images", "cover.jpg"),
    os.path.join("sample_images", "pages.jpg"),
    os.path.join("sample_images", "back.jpg"),
]


def seed_books_with_your_images(book_count=50):
    db.init_db()

    for img_path in SOURCE_IMAGES:
        if not os.path.exists(img_path):
            print(f"Missing source image: {img_path}")
            return

    users = db.load_users()
    sellers = [u for u in users if u.get("role") == "seller"]
    if not sellers:
        print("No sellers found in users.json. Run seed_sellers.py first.")
        return

    catalog = [
        ("Engineering Mathematics I", "B.S. Grewal", "Mathematics", "Clean pages, minor pencil markings on chapter 3."),
        ("Data Structures and Algorithms", "Thomas H. Cormen", "Computer Science", "Good condition, cover slightly worn."),
        ("Operating System Concepts", "Abraham Silberschatz", "Operating Systems", "Latest edition, all pages intact."),
        ("Digital Logic Design", "Morris Mano", "Electronics", "Includes solved practice problems."),
        ("Database System Concepts", "Henry F. Korth", "Databases", "Well kept, no torn pages."),
        ("Physics for Engineers", "Halliday & Resnick", "Physics", "Ideal for first-year lab and theory prep."),
    ]

    books = db.load_books()
    added = 0

    for _ in range(book_count):
        seller = random.choice(sellers)
        title, author, subject, notes = random.choice(catalog)

        copied_paths = []
        for src in SOURCE_IMAGES:
            ext = os.path.splitext(src)[1].lower() or ".jpg"
            dest_name = f"{uuid.uuid4()}{ext}"
            dest_path = os.path.join(db.UPLOADS_DIR, dest_name)
            shutil.copy2(src, dest_path)
            copied_paths.append(dest_path)

        book = {
            "id": str(uuid.uuid4()),
            "seller_name": seller["name"],
            "seller_phone": seller["phone"],
            "title": title,
            "author": author,
            "subject": subject,
            "price": random.choice([150.0, 200.0, 250.0, 300.0, 400.0, 500.0]),
            "quantity": random.randint(1, 3),
            "description": f"{notes} Pickup at {seller['address']}.",
            "images": copied_paths,
        }
        books.append(book)
        added += 1

    with open(db.BOOKS_FILE, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=4)

    print(f"Added {added} book listings using your {len(SOURCE_IMAGES)} images.")


if __name__ == "__main__":
    seed_books_with_your_images(book_count=50)