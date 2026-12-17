import streamlit as st
import base64
from helpers.firebase_helpers import db

#  SECURITY 
if (
    st.session_state.get("role") != "student"
    or not st.session_state.get("logged_in", False)
):
    st.switch_page("Home.py")
    st.stop()
student_id = st.session_state.student_id

# FILTER STATE 
if "book_filter" not in st.session_state:
    st.session_state.book_filter = "All"

#  HIDE SIDEBAR 
st.markdown("""
<style>
[data-testid="stSidebar"] {
    display: none;
}
[data-testid="collapsedControl"] {
    display: none;
}

.book-card {
    border: 1px solid #D9DEE7;
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 12px;
    min-height: 115px;
}

.book-title {
    font-size: 16px;
    font-weight: 600;
    color: #263A5B;
}

.book-author {
    font-size: 13px;
    color: #777777;
    margin-top: 5px;
}

.book-status {
    display: inline-block;
    font-size: 12px;
    padding: 5px 10px;
    border-radius: 12px;
    margin-top: 10px;
    margin-bottom: 14px;
    line-height: 1.5;
}

.available {
    background: #E5F5E9;
    color: #218838;
}

.issued {
    background: #FFF3CD;
    color: #856404;
}

/* BROWSE FILTERS - MOBILE RESPONSIVE */
@media (max-width: 768px) {

    [class*="st-key-book-filters"] [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-wrap: nowrap !important;
        gap: 8px !important;
    }

    [class*="st-key-book-filters"] [data-testid="stHorizontalBlock"] > div {
        flex: 1 1 0% !important;
        min-width: 0 !important;
        width: 33.33% !important;
    }

    [class*="st-key-book-filters"] button {
        font-size: 13px !important;
        padding: 5px !important;
        min-height: 42px !important;
        white-space: nowrap !important;
    }
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
div.stButton > button {
    background-color: #172B4D;
    color: white;
    border: 1px solid #172B4D;
    border-radius: 25px;
    font-weight: 600;
}

div.stButton > button:hover {
    background-color: #263A5B;
    color: white;
    border: 1px solid #263A5B;
}
</style>
""", unsafe_allow_html=True)

#  HEADER 
col1, col2 = st.columns([5, 0.75])
with col1:
    st.title("Browse Books")
    st.caption("Explore the books available in your library.")
with col2:
    if st.button("Back", use_container_width=True):
        st.switch_page("pages/student/student_status.py")

#  FILTER BUTTONS 
with st.container(key="book-filters"):
    filter_col1, filter_col2, filter_col3, empty_col = st.columns([1, 1, 1, 5])
    with filter_col1:
        if st.button(
            "All",
            use_container_width=True,
            type="primary" if st.session_state.book_filter == "All" else "secondary"
        ):
            st.session_state.book_filter = "All"
            st.rerun()
    with filter_col2:
        if st.button(
            "Popular",
            use_container_width=True,
            type="primary" if st.session_state.book_filter == "Popular" else "secondary"
        ):
            st.session_state.book_filter = "Popular"
            st.rerun()
    with filter_col3:
        if st.button(
            "Available",
            use_container_width=True,
            type="primary" if st.session_state.book_filter == "Available" else "secondary"
        ):
            st.session_state.book_filter = "Available"
            st.rerun()
st.divider()

# FETCH BOOKS 
books = db.child("books").get().val() or {}
#  FETCH HISTORY 
history = db.child("history").get().val() or {}
#  COUNT BOOK ISSUES 
issue_counts = {}
for transaction in history.values():
    if not isinstance(transaction, dict):
        continue
    if transaction.get("action") == "Check-Out":
        book_id = transaction.get("book_id")
        if book_id:
            issue_counts[book_id] = issue_counts.get(book_id, 0) + 1
#  SEARCH BAR
search_book = st.text_input(
    "Search by book title or author",
    placeholder="Enter book name or author..."
).strip().lower()
#  BOOK LIST 
filter_type = st.session_state.book_filter
if filter_type == "All":
    st.markdown("### All Books")
elif filter_type == "Popular":
    st.markdown("### Popular Books")
else:
    st.markdown("### Available Books")
if books:
    all_books = []
    for book_id, book in books.items():
        title = book.get("title", "")
        author = book.get("author", "")
        status = book.get("status", "Available")
        image = book.get("image", book.get("image_url", ""))
        issued_count = issue_counts.get(book_id, 0)
        # SEARCH FILTER
        if (
            search_book not in title.lower()
            and search_book not in author.lower()
        ):
            continue
        # AVAILABLE FILTER
        if filter_type == "Available" and status.lower() != "available":
            continue
        # POPULAR FILTER (10 OR MORE ISSUES)
        if filter_type == "Popular" and issued_count < 10:
            continue
        all_books.append({
            "Book ID": book_id,
            "Title": title,
            "Author": author,
            "Status": status,
            "Image": image,
            "Issued Count": issued_count
        })
    # SORT POPULAR BOOKS BY MOST ISSUED
    if filter_type == "Popular":
        all_books.sort(
            key=lambda book: book["Issued Count"],
            reverse=True
        )
    if all_books:
        col1, col2 = st.columns(2)
        for index, book in enumerate(all_books):
            current_col = col1 if index % 2 == 0 else col2
            status_class = (
                "available"
                if book["Status"].lower() == "available"
                else "issued"
            )
            with current_col:
                with st.container(border=True):
                    image_col, details_col = st.columns([1, 2])
                    # BOOK IMAGE 
                    with image_col:
                        image_data = book["Image"]
                        if image_data:
                            try:
                                if image_data.startswith("data:image"):
                                    image_data = image_data.split(",", 1)[1]

                                if image_data.startswith("http"):
                                    st.image(image_data, width=110)
                                else:
                                    image_bytes = base64.b64decode(image_data)
                                    st.image(image_bytes, width=110)
                            except Exception:
                                st.caption("Unable to display image")
                        else:
                            st.caption("No Image")
                    #  BOOK DETAILS 
                    with details_col:
                        st.markdown(f"""
                        <div class="book-title">{book['Title']}</div>
                        <div class="book-author">
                            Author: {book['Author']}
                        </div>
                        <div class="book-author">
                            Book ID: {book['Book ID']}
                        </div>
                        <span class="book-status {status_class}">
                            {book['Status']}
                        </span>
                        """, unsafe_allow_html=True)
                        # SHOW ISSUE COUNT IN POPULAR
                        if filter_type == "Popular":
                            st.markdown(
                                f"**Times Issued: {book['Issued Count']}**"
                            )
    else:
        if filter_type == "Popular":
            st.info("No popular books found.")
        elif filter_type == "Available":
            st.info("No available books found.")
        else:
            st.info("No books found matching your search.")
else:
    st.info("No books available in the library.")
