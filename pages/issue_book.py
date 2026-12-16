import streamlit as st
from datetime import datetime, timedelta
from helpers.firebase_helpers import db, scan_qr_code_ui

st.set_page_config(page_title="Issue Book", layout="wide")

#  AUTH GUARD 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("Home.py")

#  SESSION STATE 
if "scanned_book_id" not in st.session_state:
    st.session_state.scanned_book_id = None

#  RESET FUNCTION 
def reset_all():
    st.session_state.scanned_book_id = None
    st.session_state.issue_success = True

#  SUCCESS MESSAGE 
if st.session_state.get("issue_success", False):
    st.success("Book issued successfully!")
    st.session_state.issue_success = False

#  MAIN HEADING 
st.subheader("Issue Book")

#  SCAN BOOK QR CODE 
if not st.session_state.scanned_book_id:
    with st.container(border=True):
        col1, col2, col3, col4, col5, col6, col7= st.columns([1, 1, 1, 1, 1, 1, 1])
        with col4:
            st.image("icons/qrcode.png", width=100)
        st.markdown(
            "<p style='text-align:center;'>"
            "Scan the QR code printed on the book."
            "</p>",
            unsafe_allow_html=True
        )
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
        </style>
        """, unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("Scan QR Code", use_container_width=True):
                scanned_id = scan_qr_code_ui()
                if scanned_id:
                    st.session_state.scanned_book_id = scanned_id
                st.rerun()

# BOOK DETAILS 
book_id = st.session_state.scanned_book_id
if book_id:
    book = db.child("books").child(book_id).get().val()
    if not book:
        st.error("Book not found in the database.")
        if st.button("Scan Another Book"):
            st.session_state.scanned_book_id = None
            st.rerun()
    elif book.get("status") != "Available":
        st.error(
            f"Book status is '{book.get('status')}'. "
            "It is not available for issue."
        )
        if st.button("Scan Another Book"):
            st.session_state.scanned_book_id = None
            st.rerun()
    else:
        st.success(f"Book scanned successfully: {book_id}")

        # BOOK DETAILS 
        st.subheader("Book Details")
        with st.container(border=True):
            st.write(f"**Book ID:** {book_id}")
            st.write(f"**Title:** {book.get('title', 'Unknown')}")
            st.write(f"**Author:** {book.get('author', 'Unknown')}")
            st.markdown(
                '<span style="background-color:#EAF5EC; color:#648B6B; '
                'padding:8px 12px; border-radius:20px; font-weight:400; '
                'display:inline-block; font-size:14px;">'
                'Available</span>',
                unsafe_allow_html=True
            )
        st.markdown("""
        <style>
        div.stButton:has(button[kind="secondary"]) > button {
            background-color: #263A5B !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }

        div.stButton:has(button[kind="secondary"]) > button:hover {
            background-color: #3D5A80 !important;
            color: white !important;
        }
        </style>
        """, unsafe_allow_html=True)

        #  RESCAN BUTTON 
        if st.button("Rescan QR Code"):
            st.session_state.scanned_book_id = None
            st.rerun()

        #  STUDENT DETAILS 
        st.subheader("Student Details")
        with st.container(border=True):
            roll_number = st.text_input(
                "Student Roll Number",
                key="roll_number"
            ).strip()
            student = None
            issued_count = 0
            if roll_number:
                student = db.child("students").child(
                    roll_number
                ).get().val()
                if not student:
                    st.error("Student not found.")
                else:
                    issued_books = (
                        db.child("books")
                        .order_by_child("issued_to")
                        .equal_to(roll_number)
                        .get()
                        .val()
                    )
                    issued_count = sum(
                        1
                        for b in (issued_books or {}).values()
                        if b.get("status") == "Issued"
                    )
                    st.success(
                        f"Student Name: **{student.get('name', 'Unknown')}**"
                    )
                    st.write(f"**Student ID:** {roll_number}")
                    st.write(
                        f"**Currently Issued:** {issued_count}/2 books"
                    )

                    # Borrowing limit indicator
                    st.progress(min(issued_count / 2, 1.0))
                    if issued_count >= 2:
                        st.warning(
                            "Student has already issued 2 books. "
                            "Please return one before issuing a new one."
                        )

        #  ISSUE INFORMATION 
        if student and issued_count < 2:
            st.subheader("Issue Information")
            issue_date = datetime.now()
            due_date = issue_date + timedelta(days=10)
            with st.container(border=True):
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Issue Date**")
                    st.write(issue_date.strftime("%d %b %Y"))
                with col2:
                    st.write("**Due Date**")
                    st.write(due_date.strftime("%d %b %Y"))

            # CONFIRM ISSUE 
            st.write("")
            if st.button(
                "Confirm Issue",
                type="primary",
                use_container_width=True
            ):

                # Check book availability again
                latest_book = db.child("books").child(book_id).get().val()
                if not latest_book or latest_book.get("status") != "Available":
                    st.error("This book is no longer available.")
                else:
                    # Update book details
                    db.child("books").child(book_id).update({
                        "status": "Issued",
                        "issued_to": roll_number,
                        "issue_date": issue_date.strftime("%Y-%m-%d")
                    })

                    # Save issue history
                    db.child("history").push({
                        "book_id": book_id,
                        "title": book.get("title", "Unknown"),
                        "author": book.get("author", "Unknown"),
                        "student_id": roll_number,
                        "student_name": student.get("name", "Unknown"),
                        "action": "Check-Out",
                        "timestamp": issue_date.strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    })
                    st.success(
                        f"Book Issued Successfully!\n\n"
                        f"**Book ID:** {book_id}  \n"
                        f"**Title:** {book.get('title', 'Unknown')}  \n"
                        f"**Author:** {book.get('author', 'Unknown')}  \n"
                        f"**Issued To:** {student.get('name', 'Unknown')} "
                        f"({roll_number})"
                    )
                    reset_all()
                    st.rerun()

#  FINAL AUTH CHECK 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.error("Please login first")
    st.stop()
