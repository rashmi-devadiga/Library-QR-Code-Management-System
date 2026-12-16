import streamlit as st
from datetime import datetime, timedelta
from helpers.firebase_helpers import db, scan_qr_code_ui

st.set_page_config(page_title="Return Book", layout="wide")

#  AUTH GUARD 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("Home.py")

#  SESSION STATE 
if "scanned_book_id" not in st.session_state:
    st.session_state.scanned_book_id = None

#  RESET FUNCTION 
def reset_scanned():
    st.session_state.scanned_book_id = None

#  MAIN HEADING 
st.subheader("Return Book")

#  SCAN BOOK QR CODE 
if not st.session_state.scanned_book_id:
    with st.container(border=True):
        # QR ICON
        col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 1, 1, 1, 1, 1, 1])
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

#  BOOK DETAILS 
book_id = st.session_state.get("scanned_book_id")
if book_id:
    book = db.child("books").child(book_id).get().val()
    if not book:
        st.error("Book not found in the database.")
        if st.button("Rescan QR Code"):
            reset_scanned()
            st.rerun()
    elif book.get("status") != "Issued":
        st.error(
            f"Book is not currently marked as 'Issued'. "
            f"Status: {book.get('status')}"
        )
        if st.button("Rescan QR Code"):
            reset_scanned()
            st.rerun()
    else:
        st.success(f"Book scanned successfully: {book_id}")

        #  BOOK DETAILS 
        st.subheader("Book Details")
        with st.container(border=True):
            st.write(f"**Book ID:** {book_id}")
            st.write(f"**Title:** {book.get('title', 'Unknown')}")
            st.write(f"**Author:** {book.get('author', 'Unknown')}")

        #  STUDENT DETAILS 
        roll_number = book.get("issued_to")
        student = (
            db.child("students").child(roll_number).get().val()
            if roll_number else None
        )
        st.subheader("Student Details")
        with st.container(border=True):
            st.write(f"**Student ID:** {roll_number or 'Unknown'}")
            st.write(
                f"**Student Name:** "
                f"{student.get('name', 'Unknown') if student else 'Unknown'}"
            )

        #  CONFIRM RETURN 
        if st.button(
            "Confirm Return",
            type="primary",
            use_container_width=True
        ):
            return_date = datetime.now()

            #  REWARD POINT CALCULATION 
            points_awarded = 0
            try:
                issue_date = datetime.strptime(
                    book.get("issue_date", ""),
                    "%Y-%m-%d"
                )
                due_date = issue_date + timedelta(days=10)
                # Award 2 points for on-time return
                if return_date.date() <= due_date.date():
                    points_awarded = 2
            except (TypeError, ValueError):
                points_awarded = 0
            #  UPDATE STUDENT REWARD POINTS 
            if student and roll_number:
                current_points = int(
                    student.get("reward_points", 0) or 0
                )
                new_points = current_points + points_awarded
                db.child("students").child(roll_number).update({
                    "reward_points": new_points
                })

            #  UPDATE BOOK RECORD 
            db.child("books").child(book_id).update({
                "status": "Available",
                "issued_to": "",
                "issue_date": ""
            })

            #  LOG RETURN IN HISTORY 
            db.child("history").push({
                "book_id": book_id,
                "title": book.get("title", "Unknown"),
                "author": book.get("author", "Unknown"),
                "student_id": roll_number,
                "student_name": student.get("name", "Unknown") if student else "Unknown",
                "action": "Return",
                "timestamp": return_date.strftime("%Y-%m-%d %H:%M:%S"),
                "reward_points_awarded": points_awarded
            })
            st.success("Book returned successfully!")
            st.markdown(f"""
                **Book ID:** {book_id}  
                **Title:** *{book.get('title', 'Unknown')}*  
                **Returned by:** **{student.get('name', 'Unknown') if student else 'Unknown'}** ({roll_number or 'Unknown'})
            """)

            # REWARD MESSAGE 
            if points_awarded == 2:
                st.success("2 reward points awarded for on-time return!")
            else:
                st.info("No reward points awarded because the book was returned late or the issue date is unavailable.")
            reset_scanned()
            st.rerun()

        #  RESCAN BUTTON 
        if st.button("Rescan QR Code", use_container_width=True):
            reset_scanned()
            st.rerun()

# FINAL AUTH CHECK 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.error("Please login first")
    st.stop()
