import json
import os
import random
import uuid
import database as db


def generate_sellers(count=1000):
    db.init_db()

    first_names = [
        "Aarav", "Ananya", "Rohan", "Sneha", "Karthik", "Neha", "Vikram", "Pooja",
        "Aditya", "Divya", "Siddharth", "Meera", "Pranav", "Kavya", "Nikhil", "Shruti",
        "Rishabh", "Tanvi", "Harsh", "Anjali", "Varun", "Ishita", "Manish", "Nandini"
    ]
    last_names = [
        "Sharma", "Rao", "Nair", "Patel", "Kulkarni", "Joshi", "Iyer", "Reddy",
        "Menon", "Desai", "Hegde", "Gowda", "Verma", "Bhat", "Shetty", "Kamat"
    ]
    colleges = [
        "BMS College of Engineering",
        "RV College of Engineering",
        "PES University",
        "MS Ramaiah Institute of Technology",
        "Christ University",
        "St. Joseph's University"
    ]
    studies_list = [
        "1st Year B.E. CSE",
        "2nd Year B.E. ECE",
        "3rd Year B.E. Mechanical",
        "1st Year B.Sc.",
        "2nd Year B.Com",
        "2nd PUC"
    ]
    hostels = [
        "Boys Hostel Block A",
        "Boys Hostel Block B",
        "Girls Hostel Wing 1",
        "PG Residence - Main Road",
        "Campus Quarters",
        "Student Enclave"
    ]

    existing_users = db.load_users()
    used_phones = {u.get("phone") for u in existing_users}
    new_sellers = []

    for i in range(count):
        # Guarantee a unique 10-digit phone number starting with 9, 8, or 7
        while True:
            phone = f"{random.choice(['7', '8', '9'])}{random.randint(100000000, 999999999)}"
            if phone not in used_phones:
                used_phones.add(phone)
                break

        first = random.choice(first_names)
        last = random.choice(last_names)
        full_name = f"{first} {last} #{i + 1}"

        seller = {
            "id": str(uuid.uuid4()),
            "name": full_name,
            "phone": phone,
            "address": f"{random.choice(hostels)}, Room {random.randint(101, 450)}",
            "studies": random.choice(studies_list),
            "college": random.choice(colleges),
            "role": "seller"
        }
        new_sellers.append(seller)

    all_users = existing_users + new_sellers
    with open(db.USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_users, f, indent=4)

    print(f"Added {len(new_sellers)} sellers. Total records in {db.USERS_FILE}: {len(all_users)}")


if __name__ == "__main__":
    generate_sellers(1000)