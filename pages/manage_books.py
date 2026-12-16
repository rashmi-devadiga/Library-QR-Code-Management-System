import streamlit as st
import pandas as pd
import time
import base64
from datetime import datetime, timedelta
from PIL import Image
import io

# AUTH GUARD
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("Home.py")

from helpers.firebase_helpers import (
    db,
    generate_qr_code,
    get_download_link
)

#  VIEW STATE 
if "book_view" not in st.session_state:
    st.session_state.book_view = "Add"

if "cover_uploader_key" not in st.session_state:
    st.session_state.cover_uploader_key = 0

# IMAGE DISPLAY FUNCTION 
def display_book_image(book, width=100):
    image_data = book.get("image")
    if image_data:
        try:
            # Remove data URL prefix if present
            if "," in image_data:
                image_data = image_data.split(",", 1)[1]
            image_bytes = base64.b64decode(image_data)
            st.image(image_bytes, width=width)
        except Exception:
            st.caption("Unable to display image")
    elif book.get("image_url"):
        # Support older books that used image_url
        st.image(book["image_url"], width=width)
    else:
        st.caption("No cover image")

#  HEADER 
st.markdown("""
<style>
div.stButton > button {
    background-color: #263A5B;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    height: 42px;
}

div.stButton > button:hover {
    background-color: #3D5A80;
    color: white;
    border: none;
}

.book-status {
    display: inline-block;
    font-size: 12px;
    padding: 4px 10px;
    border-radius: 12px;
    margin-top: 10px;
    margin-bottom: 12px;
}

.available {
    background: #E5F5E9;
    color: #218838;
}

.issued {
    background: #FFF3CD;
    color: #856404;
}

</style>
""", unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)
with col1:
    if st.button("Add Book", use_container_width=True):
        st.session_state.book_view = "Add"
        st.rerun()
with col2:
    if st.button("All Books", use_container_width=True):
        st.session_state.book_view = "All Books"
        st.rerun()
with col3:
    if st.button("Available Books", use_container_width=True):
        st.session_state.book_view = "Available"
        st.rerun()
with col4:
    if st.button("Issued Books", use_container_width=True):
        st.session_state.book_view = "Issued"
        st.rerun()

#  DATA 
books = db.child("books").get().val() or {}
students = db.child("students").get().val() or {}

#  AUTO BOOK ID 
def generate_book_id():
    books = db.child("books").get().val() or {}
    numbers = []
    for book_id in books.keys():
        if book_id.startswith("BOOK"):
            try:
                numbers.append(int(book_id.replace("BOOK", "")))
            except:
                pass
    next_number = max(numbers, default=0) + 1
    return f"BOOK{next_number:03d}"

#  DELETE BOOK DIALOG 
@st.dialog("Delete Book")
def delete_book_dialog(b_id):
    book = db.child("books").child(b_id).get().val()
    if not book:
        st.error("Book not found.")
        return
    if book.get("status") == "Issued":
        st.warning(
            "This book is currently issued to a student. "
            "Please collect the book before deleting it."
        )
        if st.button("Cancel", use_container_width=True):
            st.rerun()
    else:
        st.write(
            f"Are you sure you want to delete "
            f"**{book.get('title', '')}**?"
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "Confirm Delete",
                type="primary",
                use_container_width=True
            ):
                try:
                    # Delete book record and its stored image data
                    db.child("books").child(b_id).remove()
                    st.success("Book deleted successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Unable to delete book: {e}")
        with col2:
            if st.button("Cancel", use_container_width=True):
                st.rerun()

#  ADD BOOK VIEW 
if st.session_state.book_view in ["Add", "All Books"]:
    st.subheader("Add New Book")
    with st.container(border=True):
        if "book_added" not in st.session_state:
            st.session_state.book_added = False
        if "clear_inputs" not in st.session_state:
            st.session_state.clear_inputs = False
        if st.session_state.clear_inputs:
            st.session_state.title = ""
            st.session_state.author = ""
            st.session_state.cover_uploader_key += 1
            st.session_state.clear_inputs = False

        # AUTO GENERATED BOOK ID
        book_id = generate_book_id()
        st.text_input(
            "Book ID (Auto Generated)",
            value=book_id,
            disabled=True
        )
        title = st.text_input("Book Title", key="title")
        author = st.text_input("Author Name", key="author")
        uploaded_cover = st.file_uploader(
            "Upload Book Cover Image",
            type=["jpg", "jpeg", "png"],
            key=f"book_cover_{st.session_state.cover_uploader_key}"
        )

        # IMAGE PREVIEW
        if uploaded_cover:

            st.image(
                uploaded_cover,
                caption="Book Cover Preview",
                width=150
            )
        if st.button("Add Book"):
            if title and author and uploaded_cover:
                try:
                    # GET ORIGINAL IMAGE WITHOUT COMPRESSION
                    image_bytes = uploaded_cover.getvalue()

                    # Convert image into Base64
                    encoded_image = base64.b64encode(
                        image_bytes
                    ).decode("utf-8")

                    # Create image data URL
                    image_data = (
                        f"data:{uploaded_cover.type};base64,"
                        f"{encoded_image}"
                    )

                    # Save book details and image in Firebase
                    db.child("books").child(book_id).set({
                        "title": title,
                        "author": author,
                        "status": "Available",
                        "image": image_data,
                        "added_date": datetime.now().strftime("%Y-%m-%d")

                    })
                    st.session_state.book_added = True
                    st.session_state.clear_inputs = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Unable to add book: {e}")
            else:
                st.warning(
                    "Please fill in the title, author and book cover image."
                )
        if st.session_state.book_added:
            st.success("Book added successfully!")
            time.sleep(1.5)
            st.session_state.book_added = False
            st.rerun()

    #  BOOK LIST 
    st.subheader("All Books")
    search_query = st.text_input(
        "Search by Title or Author"
    ).lower()
    filtered_books = {
        b_id: book for b_id, book in books.items()
        if not search_query
        or search_query in book.get("title", "").lower()

        or search_query in book.get("author", "").lower()

    }

    #  BOOK DETAILS + QR + REMOVE
    if filtered_books:
        for b_id, book in filtered_books.items():
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([1.2, 3, 1, 1])
                with col1:
                    display_book_image(book, width=100)
                with col2:
                    st.write(f"**Book ID:** {b_id}")
                    st.write(f"**Title:** {book.get('title', '')}")
                    st.write(f"**Author:** {book.get('author', '')}")
                    status_class = (
                        "available"
                        if book.get("status", "Available").lower() == "available"
                        else "issued"
                    )
                    st.markdown(
                        f"""
                        <span class="book-status {status_class}">
                            {book.get('status', 'Available')}
                        </span>
                        """,
                        unsafe_allow_html=True
                    )
                with col3:
                    qr = generate_qr_code(b_id)
                    st.image(qr, width=85)
                    st.markdown(
                        get_download_link(qr, f"{b_id}.png"),
                        unsafe_allow_html=True
                    )
                with col4:
                    st.write("")
                    st.write("")
                    if st.button("Delete", key=f"remove_{b_id}"):
                        delete_book_dialog(b_id)
    else:
        st.info("No books found.")

#  ISSUED BOOKS VIEW 
elif st.session_state.book_view == "Issued":
    st.subheader("Issued Books")
    search = st.text_input(
        "Search by Book ID / Title / Student",
        key="issued_search"
    ).lower()
    issued_books = []
    for b_id, book in books.items():
        if book.get("status") == "Issued":
            sid = book.get("issued_to", "")
            sname = students.get(sid, {}).get("name", "Unknown")
            issue_date = book.get("issue_date", "Unknown")
            if search and not (
                search in b_id.lower()
                or search in book.get("title", "").lower()
                or search in sname.lower()
            ):
                continue

            try:
                issue_date_display = datetime.strptime(
                    issue_date, "%Y-%m-%d"
                ).strftime("%d/%m/%Y")
                return_date = (
                    datetime.strptime(issue_date, "%Y-%m-%d") + timedelta(days=10)
                ).strftime("%d/%m/%Y")
            except:
                issue_date_display = issue_date
                return_date = "Unknown"
            issued_books.append(
                (b_id, book, sid, sname, issue_date_display, return_date)
            )
    if issued_books:
        for b_id, book, sid, sname, issue_date, return_date in issued_books:
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([1.2, 3, 1, 1])
                with col1:
                    display_book_image(book, width=100)
                with col2:
                    st.write(f"**Book ID:** {b_id}")
                    st.write(f"**Title:** {book.get('title', '')}")
                    st.write(f"**Author:** {book.get('author', '')}")
                    st.markdown(
                        """
                        <span class="book-status issued">Issued</span>
                        """,
                        unsafe_allow_html=True
                    )
                    st.write(f"**Issued To:** {sid}")
                    st.write(f"**Student Name:** {sname}")
                    st.write(f"**Issue Date:** {issue_date}")
                    st.write(f"**Return Date:** {return_date}")
                with col3:
                    qr = generate_qr_code(b_id)
                    st.image(qr, width=85)
                    st.markdown(
                        get_download_link(qr, f"{b_id}.png"),
                        unsafe_allow_html=True
                    )
                with col4:
                    st.write("")
                    st.write("")
                    if st.button(
                        "Delete",
                        key=f"remove_issued_{b_id}"
                    ):
                        delete_book_dialog(b_id)
    else:
        st.info("No matching issued books found.")

#  AVAILABLE BOOKS VIEW 
elif st.session_state.book_view == "Available":
    st.subheader("Available Books")
    search = st.text_input(
        "Search by Book ID / Title / Author",
        key="available_search"
    ).lower()
    available_books = []
    for b_id, book in books.items():
        if book.get("status") == "Available":
            if search and not (
                search in b_id.lower()
                or search in book.get("title", "").lower()
                or search in book.get("author", "").lower()
            ):
                continue
            available_books.append((b_id, book))
    if available_books:
        for b_id, book in available_books:
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([1.2, 3, 1, 1])
                with col1:
                    display_book_image(book, width=100)
                with col2:
                    st.write(f"**Book ID:** {b_id}")
                    st.write(f"**Title:** {book.get('title', '')}")
                    st.write(f"**Author:** {book.get('author', '')}")
                    st.markdown(
                        """
                        <span class="book-status available">Available</span>
                        """,
                        unsafe_allow_html=True
                    )
                with col3:
                    qr = generate_qr_code(b_id)
                    st.image(qr, width=85)
                    st.markdown(
                        get_download_link(qr, f"{b_id}.png"),
                        unsafe_allow_html=True
                    )
                with col4:
                    st.write("")
                    st.write("")
                    if st.button(
                        "Delete",
                        key=f"remove_available_{b_id}"
                    ):
                        delete_book_dialog(b_id)
    else:
        st.info("No matching available books found.")
        