import streamlit as st
import pandas as pd
import time
from datetime import datetime, timedelta
from helpers.firebase_helpers import db

#  Auth Check 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("Home.py")

#  View Student Dialog 
@st.dialog("Student Details", width="small")
def view_student_dialog(sid):
    student = db.child("students").child(sid).get().val()
    if not student:
        st.error("Student not found.")
        return
    st.write(f"**Student ID:** {sid}")
    st.write(f"**Student Name:** {student.get('name', '')}")
    # Fetch Firebase data
    books = db.child("books").get().val() or {}
    history = db.child("history").get().val() or {}
    today = datetime.now()
    currently_borrowed = []
    overdue_books = []
    returned_books = []

    # Currently Borrowed & Overdue 
    for book_id, book in books.items():
        if (
            book.get("status") == "Issued"
            and book.get("issued_to") == sid
        ):
            issue_date_str = book.get("issue_date", "")
            try:
                issue_date = datetime.strptime(
                    issue_date_str, "%Y-%m-%d"
                )
                due_date = issue_date + timedelta(days=10)
                book_details = {
                    "Book Name": book.get("title", "Unknown"),
                    "Issued Date": issue_date.strftime("%d/%m/%Y")
                }
                if today > due_date:
                    overdue_books.append({
                        "Book Name": book.get("title", "Unknown"),
                        "Issued Date": issue_date.strftime("%d/%m/%Y"),
                        "Due Date": due_date.strftime("%d/%m/%Y")
                    })
                else:
                    currently_borrowed.append(book_details)
            except (ValueError, TypeError):
                continue

    #  Returned Books 
    for txn in history.values():
        if (
            txn.get("student_id") == sid
            and txn.get("action") == "Return"
        ):
            timestamp = txn.get("timestamp", "")
            try:
                returned_date = datetime.strptime(
                    timestamp, "%Y-%m-%d %H:%M:%S"
                ).strftime("%d/%m/%Y")
            except (ValueError, TypeError):
                returned_date = timestamp
            returned_books.append({
                "Book Name": txn.get("title", "Unknown"),
                "Returned Date": returned_date
            })

    #  Currently Borrowed Books 
    st.markdown("---")
    st.markdown(
        "<h4 style='color:#2563EB;'>Currently Borrowed Books</h4>",
        unsafe_allow_html=True
    )
    if currently_borrowed:
        st.dataframe(
            pd.DataFrame(currently_borrowed),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No currently borrowed books.")

    #  Overdue Books 
    st.markdown("---")
    st.markdown(
        "<h4 style='color:#DC2626;'>Overdue Books</h4>",
        unsafe_allow_html=True
    )
    if overdue_books:
        st.dataframe(
            pd.DataFrame(overdue_books),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No overdue books.")

    #  Returned Books 
    st.markdown("---")
    st.markdown(
        "<h4 style='color:#15803D;'>Returned Books</h4>",
        unsafe_allow_html=True
    )
    if returned_books:
        st.dataframe(
            pd.DataFrame(returned_books),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No returned books.")

#  Edit Student Dialog 
@st.dialog("Edit Student")
def edit_student_dialog(sid):
    student = db.child("students").child(sid).get().val()
    if not student:
        st.error("Student not found.")
        return
    st.text_input("Student ID", value=sid, disabled=True)
    updated_name = st.text_input(
        "Student Name",
        value=student.get("name", "")
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Save Changes", use_container_width=True):
            if not updated_name.strip():
                st.error("Please enter student name.")
            else:
                db.child("students").child(sid).update({
                    "name": updated_name.strip()
                })
                st.success("Student updated successfully!")
                st.rerun()
    with col2:
        if st.button("Cancel", use_container_width=True):
            st.rerun()

#  Remove Student Dialog 
@st.dialog("Remove Student")
def remove_student_dialog(sid):
    student = db.child("students").child(sid).get().val()
    if not student:
        st.error("Student not found.")
        return
    books = db.child("books").get().val() or {}
    pending_books = [
        book for book in books.values()
        if book.get("status") == "Issued"
        and book.get("issued_to") == sid
    ]
    if pending_books:
        st.warning(
            "This student has issued or overdue books. "
            "Please collect all books before removing this student."
        )
        st.write(f"Pending Books: {len(pending_books)}")
        if st.button("Cancel", use_container_width=True):
            st.rerun()
    else:
        st.write(
            f"Are you sure you want to remove "
            f"**{student.get('name', '')}**?"
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "Confirm Remove",
                type="primary",
                use_container_width=True
            ):
                db.child("students").child(sid).remove()
                st.success("Student removed successfully!")
                st.rerun()

        with col2:
            if st.button("Cancel", use_container_width=True):
                st.rerun()

st.markdown("""
<style>
.table-header {
    font-weight: 600;
    padding: 10px 0;
    border-bottom: 1px solid #e6e6e6;
}
.table-row {
    padding: 8px 0;
    border-bottom: 1px solid #f0f0f0;
}

/* Actions buttons */
div[data-testid="stHorizontalBlock"] .edit-action button {
    background-color: #2563EB !important;
    color: white !important;
    border: none !important;
    border-radius: 20px !important;
    font-weight: 600 !important;
}

div[data-testid="stHorizontalBlock"] .edit-action button:hover {
    background-color: #1D4ED8 !important;
    color: white !important;
}

div[data-testid="stHorizontalBlock"] .remove-action button {
    background-color: #DC2626 !important;
    color: white !important;
    border: none !important;
    border-radius: 20px !important;
    font-weight: 600 !important;
}

div[data-testid="stHorizontalBlock"] .remove-action button:hover {
    background-color: #B91C1C !important;
    color: white !important;
}

div[data-testid="stHorizontalBlock"] .view-action button {
    background-color: #15803D !important;
    color: white !important;
    border: none !important;
    border-radius: 20px !important;
    font-weight: 600 !important;
}

div[data-testid="stHorizontalBlock"] .view-action button:hover {
    background-color: #166534 !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

#  Add Student 
st.subheader("Add New Student")
if "student_msg" not in st.session_state:
    st.session_state.student_msg = ""
    st.session_state.student_msg_type = ""
with st.form("add_student_form", clear_on_submit=True):
    student_id = st.text_input("Student ID")
    student_name = st.text_input("Student Name")
    st.markdown("""
    <style>
    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        background-color: #263A5B;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        height: 42px;
    }

    div.stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {
        background-color: #3D5A80;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)
    submitted = st.form_submit_button("Add Student")
    if submitted:
        if not student_id or not student_name:
            st.session_state.student_msg = "Please fill all fields."
            st.session_state.student_msg_type = "error"
        else:
            if db.child("students").child(student_id).get().val():
                st.session_state.student_msg = (
                    f"Student ID '{student_id}' already exists."
                )
                st.session_state.student_msg_type = "error"
            else:
                db.child("students").child(student_id).set({
                    "name": student_name
                })
                st.session_state.student_msg = (
                    f"Student '{student_name}' added successfully!"
                )
                st.session_state.student_msg_type = "success"
        st.rerun()

#  Status Message
if st.session_state.student_msg:
    if st.session_state.student_msg_type == "success":
        st.success(st.session_state.student_msg)
    else:
        st.error(st.session_state.student_msg)
    time.sleep(2)
    st.session_state.student_msg = ""
    st.session_state.student_msg_type = ""
    st.rerun()

#  Student List 
st.subheader("Student List")
search_query = st.text_input("Search by Student ID or Name")
students = db.child("students").get().val() or {}
filtered_students = {
    sid: student for sid, student in students.items()
    if search_query.lower() in sid.lower()
    or search_query.lower() in student.get("name", "").lower()
} if search_query else students

if filtered_students:
    # Table Header
    h1, h2, h3 = st.columns([3, 5, 6])
    h1.markdown(
        "<div class='table-header'>Student ID</div>",
        unsafe_allow_html=True
    )
    h2.markdown(
        "<div class='table-header'>Name</div>",
        unsafe_allow_html=True
    )
    h3.markdown(
        "<div class='table-header'>Actions</div>",
        unsafe_allow_html=True
    )

    #  Table Rows 
    for sid, student in filtered_students.items():
        c1, c2, c3 = st.columns([3, 5, 6])
        c1.markdown(
            f"<div class='table-row'>{sid}</div>",
            unsafe_allow_html=True
        )
        c2.markdown(
            f"<div class='table-row'>{student.get('name', '')}</div>",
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
        with c3:
            view_col, edit_col, remove_col = st.columns(3)
            # View Button
            with view_col:
                st.markdown(
                    '<div class="view-action">',
                    unsafe_allow_html=True
                )
                if st.button(
                    "View",
                    key=f"view_{sid}",
                    use_container_width=True
                ):
                    view_student_dialog(sid)
                st.markdown(
                    '</div>',
                    unsafe_allow_html=True
                )
            # Edit Button
            with edit_col:
                st.markdown(
                    '<div class="edit-action">',
                    unsafe_allow_html=True
                )
                if st.button(
                    "Edit",
                    key=f"edit_{sid}",
                    use_container_width=True
                ):
                    edit_student_dialog(sid)
                st.markdown(
                    '</div>',
                    unsafe_allow_html=True
                )
            # Remove Button
            with remove_col:
                st.markdown(
                    '<div class="remove-action">',
                    unsafe_allow_html=True
                )
                if st.button(
                    "Remove",
                    key=f"remove_{sid}",
                    use_container_width=True
                ):
                    remove_student_dialog(sid)
                st.markdown(
                    '</div>',
                    unsafe_allow_html=True
                )
else:
    st.info("No students found.")

# Safety Check 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.error("Please login first")
    st.stop()
