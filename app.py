import os
import uuid
from pathlib import Path
import streamlit as st
import database as db
def resolve_book_image(img_path):
    if not img_path:
        return None
    clean_str = str(img_path).replace("\\", "/")
    p = Path(clean_str)
    candidates = [
        p,
        db.BASE_DIR / p,
        db.UPLOADS_DIR / p.name,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None
# Initialize database files and uploads folder
db.init_db()

st.set_page_config(page_title="CampusSurplus - Used Books", page_icon="📚", layout="centered")

st.title("📚 CampusSurplus")
st.markdown("### The Campus Marketplace for Used Books")
st.write("Connect directly with students in your college to buy and sell textbooks with zero delivery fees!")
st.divider()

# Session state initialization for navigation
if "role" not in st.session_state:
    st.session_state.role = None
if "current_user" not in st.session_state:
    st.session_state.current_user = None

# --- LANDING SCREEN: SELECT ROLE ---
if st.session_state.role is None:
    st.markdown("### Are you looking to buy or sell books?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🛒 I want to Buy Books", use_container_width=True):
            st.session_state.role = "buyer"
            st.rerun()
    with col2:
        if st.button("📖 I want to Sell Books", use_container_width=True):
            st.session_state.role = "seller"
            st.rerun()

# --- BUYER FLOW ---
elif st.session_state.role == "buyer":
    if st.button("⬅ Back to Home"):
        st.session_state.role = None
        st.session_state.current_user = None
        st.rerun()

    st.header("🛒 Buyer Portal")
    
    # Step 1: Buyer Registration / Profile
    if not st.session_state.current_user:
        st.subheader("Step 1: Enter Your Details")
        with st.form("buyer_reg_form"):
            name = st.text_input("Full Name")
            phone = st.text_input("Phone Number")
            address = st.text_area("Address / Hostel / Residence")
            studies = st.text_input("Studies Finished (e.g., High School, 2nd PUC)")
            college = st.text_input("Current School or College Name")
            
            submitted = st.form_submit_button("Continue to Bookstore")
            if submitted:
                if name and phone and address and college:
                    user_data = {
                        "name": name,
                        "phone": phone,
                        "address": address,
                        "studies": studies,
                        "college": college,
                        "role": "buyer"
                    }
                    db.save_user(user_data)
                    st.session_state.current_user = user_data
                    st.success("Details saved successfully!")
                    st.rerun()
                else:
                    st.error("Please fill in all required fields.")
    else:
        # Step 2: Amazon-style Browsing & Search
        user = st.session_state.current_user
        st.info(f"Welcome, **{user['name']}** | College: **{user['college']}**")
        
        st.subheader("Search Available Books")
        search_query = st.text_input("Search by Book Title, Author, or Subject").lower()
        
        books = db.load_books()
        # Filter books that have quantity > 0
        available_books = [b for b in books if b.get("quantity", 0) > 0]
        
        if search_query:
            available_books = [
                b for b in available_books 
                if search_query in b["title"].lower() 
                or search_query in b["author"].lower() 
                or search_query in b["subject"].lower()
            ]
            
        st.markdown(f"**Found {len(available_books)} book(s) available**")
        st.divider()
        
        for book in available_books:
            col_img, col_info = st.columns([1, 2])
            with col_img:
                img_file = resolve_book_image(book["images"][0]) if book.get("images") else None
                if img_file:
                    st.image(img_file, width=150)
                else:
                    st.caption("No image available")
            with col_info:
                st.markdown(f"### {book['title']}")
                st.write(f"**Author:** {book['author']}")
                st.write(f"**Subject:** {book['subject']}")
                st.write(f"**Price:** ₹{book['price']}")
                st.write(f"**Seller:** {book['seller_name']}")
                
                if st.button(f"View Details & Buy", key=f"buy_{book['id']}"):
                    st.session_state.selected_book = book
                    st.rerun()
            st.divider()

        # Detailed Book View & Checkout
        if "selected_book" in st.session_state and st.session_state.selected_book:
            b = st.session_state.selected_book
            st.subheader(f"📖 {b['title']}")
            
            # Display all uploaded photos
            st.markdown("**Book Photos:**")
            images = b.get("images") or []
            if images:
                cols = st.columns(len(images))
                for idx, img_path in enumerate(images):
                    with cols[idx]:
                        resolved = resolve_book_image(img_path)
                        if resolved:
                            st.image(resolved, use_container_width=True)
                        else:
                            st.caption("Missing photo")
            else:
                st.caption("No photos available")
            st.write(f"**Author:** {b['author']}")
            st.write(f"**Subject:** {b['subject']}")
            st.write(f"**Price:** ₹{b['price']}")
            st.write(f"**Description / Seller Notes:** {b['description']}")
            st.write(f"**Quantity Available:** {b['quantity']}")
            
            st.markdown("---")
            st.markdown("### Checkout (Cash on Delivery)")
            if st.button("Confirm Order (Cash on Delivery)", type="primary"):
                # Decrement quantity
                new_qty = b["quantity"] - 1
                db.update_book_quantity(b["id"], new_qty)
                
                # Save order record
                order_data = {
                    "book_id": b["id"],
                    "book_title": b["title"],
                    "buyer_name": user["name"],
                    "buyer_phone": user["phone"],
                    "seller_phone": b["seller_phone"],
                    "seller_name": b["seller_name"]
                }
                db.save_order(order_data)
                
                st.success("🎉 Order Confirmed!")
                st.balloons()
                
                st.markdown("### 📞 Contact Seller to Pickup Your Book")
                st.info(f"Since delivery services are not provided, please contact the seller directly to decide a place to meet on campus.\n\n"
                        f"**Seller Name:** {b['seller_name']}\n\n"
                        f"**Seller Phone Number:** {b['seller_phone']}")
                
                if st.button("Back to Book Catalog"):
                    del st.session_state.selected_book
                    st.rerun()

# --- SELLER FLOW ---
elif st.session_state.role == "seller":
    if st.button("⬅ Back to Home"):
        st.session_state.role = None
        st.session_state.current_user = None
        st.rerun()

    st.header("📖 Seller Portal")
    
    with st.form("seller_form"):
        st.subheader("1. Your Details")
        name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        address = st.text_area("Address / Hostel / Residence")
        studies = st.text_input("Studies Finished")
        college = st.text_input("Current School or College Name")
        
        st.subheader("2. Book Details")
        title = st.text_input("Book Title")
        author = st.text_input("Author of the Book")
        subject = st.text_input("Subject Name")
        price = st.number_input("Price (₹)", min_value=0.0, step=10.0)
        quantity = st.number_input("Quantity of Books", min_value=1, step=1, value=1)
        description = st.text_area("A few lines about the book (Condition, Edition, etc.)")
        
        st.subheader("3. Upload Book Photos (Minimum 3, Maximum 8)")
        uploaded_files = st.file_uploader(
            "Upload Images", 
            type=["jpg", "jpeg", "png"], 
            accept_multiple_files=True
        )
        
        submitted_seller = st.form_submit_button("Place Book for Sale")
        
        if submitted_seller:
            if not (name and phone and address and college and title and author and subject and description):
                st.error("Please fill in all required text fields.")
            elif not uploaded_files or not (3 <= len(uploaded_files) <= 8):
                st.error(f"You uploaded {len(uploaded_files) if uploaded_files else 0} photos. Please upload between 3 to 8 photos.")
            else:
                # Save images to uploads folder
                image_paths = []
                for file in uploaded_files:
                    file_extension = file.name.split(".")[-1]
                    unique_filename = f"{uuid.uuid4()}.{file_extension}"
                    file_path = os.path.join("uploads", unique_filename)
                    with open(file_path, "wb") as f:
                        f.write(file.getbuffer())
                    image_paths.append(file_path)
                
                book_data = {
                    "id": str(uuid.uuid4()),
                    "seller_name": name,
                    "seller_phone": phone,
                    "title": title,
                    "author": author,
                    "subject": subject,
                    "price": price,
                    "quantity": quantity,
                    "description": description,
                    "images": image_paths
                }
                
                db.save_book(book_data)
                st.success("✨ Your book now has been placed for sale and added to the site immediately!")

    st.divider()
    st.subheader("📦 Buyer Inquiries / Orders for Your Books")
    st.write("Enter your phone number below to check if any buyer has ordered your books:")
    check_phone = st.text_input("Your Registered Phone Number")
    
    if st.button("Check Orders"):
        orders = db.load_orders()
        my_orders = [o for o in orders if o["seller_phone"] == check_phone]
        if my_orders:
            for ord_item in my_orders:
                st.success(f"Book Sold: **{ord_item['book_title']}**")
                st.markdown(f"**Buyer Name:** {ord_item['buyer_name']}")
                st.markdown(f"**Buyer Phone Number:** {ord_item['buyer_phone']}")
                st.markdown("---")
        else:
            st.info("No orders found for this phone number yet.")