import streamlit as st
from streamlit_js_eval import streamlit_js_eval
import pyrebase
from firebase_config import firebase_config
import base64
from datetime import datetime, timedelta
from collections import defaultdict
from io import BytesIO
from PIL import Image
import pandas as pd
import altair as alt
import base64

#  SESSION 
if "role" not in st.session_state:
    st.session_state.role = None
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

#  PAGE CONFIG 
st.set_page_config(
    page_title="Library Management System",
    layout="wide"
)
st.markdown(
    """
    <style>
    iframe[title*="streamlit_js_eval"] {
        height: 0 !important;
        min-height: 0 !important;
        border: 0 !important;
    }

    div[data-testid="stCustomComponentV1"]:has(
        iframe[title*="streamlit_js_eval"]
    ) {
        height: 0 !important;
        min-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)
st.markdown(
    """
    <style>
    /* Remove horizontal lines in sidebar */
    section[data-testid="stSidebar"] hr {
        display: none;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# HIDE SIDEBAR BEFORE LOGIN 
if not st.session_state.logged_in:
    st.markdown(
        """
        <style>
            [data-testid="stSidebar"] {
                display: none;
            }
        </style>
        """,
        unsafe_allow_html=True
    )

#  FIREBASE INIT 
firebase = pyrebase.initialize_app(firebase_config)
auth = firebase.auth()
db = firebase.database()

#  LOGIN PAGE 
def login_page():
    is_mobile = streamlit_js_eval(
        js_expressions="""
            window.matchMedia("(max-width: 768px)").matches ||
            /Android|iPhone|iPad|iPod/i.test(navigator.userAgent)
        """,
        key="mobile_detection",
        want_output=True
    )
    image_path = "images/background2.png"
    with open(image_path, "rb") as image_file:
        image_data = image_file.read()
    encoded = base64.b64encode(image_data).decode("utf-8")
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        """
        <style>
        .login-title {
            text-align: center;
            font-size: 30px;
            font-weight: 700;
            color: #000000;
            margin-top: 35px;
            margin-bottom: 35px;
        }

        div.stButton > button {
            background-color: #263A5B;
            color: #ffffff;
            border: 1px solid #263A5B;
            border-radius: 8px;
            min-height: 55px;
            width: 85%;
            font-size: 19px;
            font-weight: 700;
        }

        div.stButton > button:hover {
            background-color: #3D5A80;
            color: #ffffff;
            border: 1px solid #3D5A80;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Anton&display=swap');

        .login-title {
            text-align: center;
            font-family: 'Anton', sans-serif;
            font-size: 54px;
            font-weight: 400;
            color: #172B4D;
            letter-spacing: 1px;
            margin-bottom: 25px;
        }

        @media (max-width: 768px) {
            /* Student icon and heading */
            [class*="st-key-student-login-card"] [data-testid="stHorizontalBlock"] {
                display: flex !important;
                flex-wrap: nowrap !important;
                align-items: center !important;
                gap: 10px !important;
            }

            [class*="st-key-student-login-card"] [data-testid="stHorizontalBlock"] > div {
                min-width: 0 !important;
            }

            /* Login and Back buttons */
            [class*="st-key-student-login-card"] [data-testid="stHorizontalBlock"]:has(button) {
                flex-wrap: nowrap !important;
            }

            /* ADMIN LOGIN - MOBILE */
            [class*="st-key-admin-login-card"] [data-testid="stHorizontalBlock"] {
                display: flex !important;
                flex-wrap: nowrap !important;
                align-items: center !important;
                gap: 10px !important;
            }

            [class*="st-key-admin-login-card"] [data-testid="stHorizontalBlock"] > div {
                min-width: 0 !important;
            }

            [class*="st-key-admin-login-card"] [data-testid="stHorizontalBlock"]:has(button) {
                flex-wrap: nowrap !important;
            }

            /* ROLE SELECTION - MOBILE */
            [class*="st-key-role-selection-card"] [data-testid="stHorizontalBlock"] {
                display: flex !important;
                flex-wrap: nowrap !important;
                align-items: center !important;
                gap: 10px !important;
            }

            [class*="st-key-role-selection-card"] [data-testid="stHorizontalBlock"] > div {
                min-width: 0 !important;
            }

            [class*="st-key-role-selection-card"] button {
                width: 100% !important;
                font-size: 14px !important;
                padding: 5px !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="login-title">Library Management System</div>',
        unsafe_allow_html=True
    )

    #  LOGIN TYPE STATE 
    if "login_type" not in st.session_state:
        st.session_state.login_type = None

    #  ROLE SELECTION
    if st.session_state.login_type is None:
        left, center, right = st.columns([2, 3, 2])
        with center:
            # Outer border for login selection
            with st.container(key="role-selection-card", border=True):
                # Admin Login
                col1, col2 = st.columns([1, 3], gap="small")
                with col1:
                    st.image("icons/admin.png", width=65)
                with col2:
                    if st.button("Administrator Login", use_container_width=True):
                        st.session_state.login_type = "admin"
                        st.rerun()
                st.divider()

                # Students Login
                col1, col2 = st.columns([1, 3], gap="small")
                with col1:
                    st.image("icons/students.png", width=65)
                with col2:
                    if st.button("Students Login", use_container_width=True):
                        st.session_state.login_type = "student"
                        st.rerun()

    # ADMIN LOGIN
    elif st.session_state.login_type == "admin":
        if is_mobile is None:
            st.info("Checking device...")
        elif is_mobile:
            with st.container(key="admin-login-card", border=True):
                st.warning(
                    "Please access the Administrator Portal "
                    "using a laptop or desktop."
                )
                st.info(
                    "The Administrator Portal is not available "
                    "on mobile devices."
                )
                col1, col2, col3 = st.columns([1, 3, 1])
                with col2:
                    if st.button("Back", use_container_width=True):
                        st.session_state.login_type = None
                        st.rerun()
        else:
            left, center, right = st.columns([2, 3, 2])
            with center:
                with st.container(key="admin-login-card", border=True):
                    col1, col2 = st.columns([0.25, 0.75])
                    with col1:
                        st.image("icons/admin.png", width=65)
                    with col2:
                        st.subheader("Administrator Login")
                    email = st.text_input(
                        "Email",
                        placeholder="Enter your email"
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password"
                    )
                    # ERROR STATE 
                    if "login_error" not in st.session_state:
                        st.session_state.login_error = None
                    #  SHOW MESSAGE ABOVE BUTTONS 
                    st.markdown("""
                    <style>
                    div[data-testid="stAlert"] {
                        width: 100% !important;
                        max-width: 100% !important;
                        box-sizing: border-box;
                    }
                    </style>
                    """, unsafe_allow_html=True)
                    if st.session_state.login_error == "empty":
                        st.warning("Please enter email and password")
                    elif st.session_state.login_error == "invalid":
                        st.error("Invalid email or password")
                    btn1, btn2 = st.columns(2)
                    # Login button
                    with btn1:
                        if st.button("Login", use_container_width=True):
                            if not email or not password:
                                st.session_state.login_error = "empty"
                            else:
                                user = None
                                try:
                                    user = auth.sign_in_with_email_and_password(email, password)
                                except:
                                    user = None
                                #  VERIFY LOGIN 
                                if user and user.get("idToken"):
                                    st.session_state.logged_in = True
                                    st.session_state.role = "admin"
                                    st.session_state.user_email = email
                                    st.session_state.login_error = None
                                    st.rerun()
                                    st.stop()
                                else:
                                    st.session_state.login_error = "invalid"
                            st.rerun()

                    # Back button
                    with btn2:
                        if st.button("Back", use_container_width=True):
                            st.session_state.login_type = None
                            st.session_state.login_error = None
                            st.rerun()
    
    # STUDENT LOGIN
    elif st.session_state.login_type == "student":
        left, center, right = st.columns([2, 3, 2])
        with center:
            with st.container(key="student-login-card", border=True):
                col1, col2 = st.columns([0.25, 0.75])
                with col1:
                    st.image("icons/students.png", width=65)
                with col2:
                    st.subheader("Students Login")
                student_id = st.text_input(
                    "Student ID",
                    placeholder="Enter your Student ID"
                )
                student_name = st.text_input(
                    "Student Name",
                    placeholder="Enter your full name"
                )
                # FULL WIDTH MESSAGE PLACEHOLDER
                message_placeholder = st.empty()
                # Check status
                btn1, btn2 = st.columns(2)
                with btn1:
                    if st.button("Login", use_container_width=True):
                        student = db.child("students").child(student_id).get().val()
                        if not student:
                            message_placeholder.error("Invalid Student ID")
                        elif student.get("name").lower() != student_name.lower():
                            message_placeholder.error("Name does not match")
                        else:
                            st.session_state.role = "student"
                            st.session_state.logged_in = True
                            st.session_state.student_id = student_id
                            st.rerun()
                # Back
                with btn2:
                    if st.button("Back", use_container_width=True):
                        st.session_state.login_type = None
                        st.rerun()

def sidebar_logout():
    with st.sidebar:
        st.markdown("---")
        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()

#  DASHBOARD PAGE 
def dashboard_page():
    st.markdown("""
    <style>
    .stApp {
        background: #F7F9FC;
    }

    .dashboard-title {
        font-size: 30px;
        font-weight: 700;
        color: #263A5B;
        margin-bottom: 3px;
    }

    .dashboard-subtitle {
        color: #687386;
        font-size: 15px;
        margin-bottom: 22px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #263A5B;
        margin-top: 20px;
        margin-bottom: 14px;
    }

    .stat-card {
        background: #FFFFFF;
        border: 1px solid #E0E4EA;
        border-radius: 12px;
        padding: 20px 15px;
        min-height: 135px;
        text-align: center;
        margin-bottom: 14px;
    }

    .stat-label {
        font-size: 14px;
        color: #687386;
        margin-bottom: 7px;
    }

    .stat-value {
        font-size: 29px;
        font-weight: 700;
        color: #263A5B;
    }

    div.stButton > button {
        background-color: #263A5B;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        min-height: 42px;
    }

    div.stButton > button:hover {
        background-color: #3D5A80;
        color: white;
        border: none;
    }

    </style>
    """, unsafe_allow_html=True)
    #  HEADER 
    st.markdown(
        '<div class="dashboard-title">Library Dashboard</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="dashboard-subtitle">'
        'Overview of library activities and management.'
        '</div>',
        unsafe_allow_html=True
    )
    #  FETCH DATA 
    books = db.child("books").get().val() or {}
    students = db.child("students").get().val() or {}
    history = db.child("history").get().val() or {}
    total_books = len(books)
    total_students = len(students)
    available_books = sum(
        1 for book in books.values()
        if isinstance(book, dict)
        and book.get("status") == "Available"
    )
    issued_books = sum(
        1 for book in books.values()
        if isinstance(book, dict)
        and book.get("status") == "Issued"
    )
    total_returns = sum(
        1 for item in history.values()
        if isinstance(item, dict)
        and str(item.get("action", "")).strip().lower()
        in ("return", "returned")
    )
    #  OVERDUE BOOKS 
    today = datetime.now()
    overdue_books = 0
    for book in books.values():
        if not isinstance(book, dict):
            continue
        if book.get("status") != "Issued":
            continue
        try:
            issue_date = datetime.strptime(
                book.get("issue_date", ""),
                "%Y-%m-%d"
            )
            due_date = issue_date + timedelta(days=10)
            if today > due_date:
                overdue_books += 1
        except (TypeError, ValueError):
            continue

    #  QUICK ACTION BUTTON 
    st.markdown("""
    <style>
    div.stButton > button {
        border-radius: 12px;
        height: 45px;
        background-color: #263A5B;
        color: white;
        border: none;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background-color: #172B4D;
        color: white;
        border: none;
    }
    </style>
    """, unsafe_allow_html=True)
    #  QUICK ACTIONS 
    actions = [
        ("Add Book", "pages/manage_books.py"),
        ("Add Student", "pages/manage_students.py"),
        ("Issue Book", "pages/issue_book.py"),
        ("Return Book", "pages/return_book.py")
    ]
    action_cols = st.columns(4)
    for col, (label, page_path) in zip(action_cols, actions):
        with col:
            if st.button(
                label,
                use_container_width=True
            ):
                st.switch_page(page_path)

    #  SUMMARY CARDS 
    st.markdown(
        '<div class="section-title">Library Overview</div>',
        unsafe_allow_html=True
    )
    metrics = [
        ("Total Books", total_books),
        ("Total Students", total_students),
        ("Available Books", available_books),
        ("Issued Books", issued_books),
        ("Overdue Books", overdue_books),
        ("Total Returns", total_returns)
    ]
    for row_start in (0, 3):
        cols = st.columns(3)
        for col, (label, value) in zip(
            cols,
            metrics[row_start:row_start + 3]
        ):
            with col:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">{label}</div>
                    <div class="stat-value">{value}</div>
                </div>
                """, unsafe_allow_html=True)

    #  RECENTLY ADDED BOOKS 
    st.markdown(
        '<div class="section-title">Recently Added Books</div>',
        unsafe_allow_html=True
    )
    #  KEEP HISTORY FOR RECENT TRANSACTIONS 
    parsed_history = []
    for item in history.values():
        if not isinstance(item, dict):
            continue
        timestamp = item.get("timestamp", "")
        transaction_date = None
        for date_format in (
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%d-%m-%Y %H:%M:%S",
            "%d-%m-%Y",
            "%Y-%m-%dT%H:%M:%S"
        ):
            try:
                transaction_date = datetime.strptime(
                    str(timestamp), date_format
                )
                break
            except (TypeError, ValueError):
                continue
        if transaction_date is not None:
            parsed_history.append((transaction_date, item))
    #  SORT BOOKS BY ADDED DATE 
    recent_books = []
    for book_id, book in books.items():
        if not isinstance(book, dict):
            continue
        added_date = book.get("added_date", "")
        try:
            sort_date = datetime.strptime(
                str(added_date), "%Y-%m-%d"
            )
        except (TypeError, ValueError):
            sort_date = datetime.min
        recent_books.append((sort_date, book))
    # Newest books first
    recent_books.sort(
        key=lambda item: item[0],
        reverse=True
    )
    # Display only 4 latest books
    recent_books = recent_books[:4]
    # BOOK IMAGE DISPLAY FUNCTION 
    def display_book_image(image_data, image_url=None):
        if image_data:
            try:
                if isinstance(image_data, str):
                    # Handle normal image URLs
                    if image_data.startswith(("http://", "https://")):

                        st.image(
                            image_data,
                            use_container_width=True
                        )
                        return
                    # Remove Base64 data URL prefix
                    if "," in image_data:
                        image_data = image_data.split(",", 1)[1]
                    # Remove whitespace
                    image_data = "".join(image_data.split())
                    # Decode Base64
                    image_bytes = base64.b64decode(image_data)
                    # Open image using PIL
                    image = Image.open(
                        BytesIO(image_bytes)
                    )
                    image.load()
                    # Convert unsupported image modes
                    if image.mode not in ("RGB", "RGBA"):
                        image = image.convert("RGB")
                    st.image(
                        image,
                        use_container_width=True
                    )
                else:
                    st.image(
                        image_data,
                        use_container_width=True
                    )
            except Exception:
                st.caption("Unable to display image")
        elif image_url:
            st.image(
                image_url,
                use_container_width=True
            )
        else:
            st.caption("No cover image available")
    #  DISPLAY BOOKS 
    if recent_books:
        book_cols = st.columns(4)
        for col, (sort_date, book) in zip(
            book_cols, recent_books
        ):
            with col:
                with st.container(border=True):
                    #  BOOK IMAGE 
                    display_book_image(
                        book.get("image"),
                        book.get("image_url")
                    )
                    #  BOOK DETAILS 
                    book_title = str(
                        book.get("title", "Untitled")
                    ).strip()
                    book_title = book_title.strip("*").strip()
                    st.markdown(f"**{book_title}**")
                    st.caption(
                        f"Author: {book.get('author', 'Unknown')}"
                    )
                    if sort_date != datetime.min:
                        st.caption(
                            f"Added: {sort_date.strftime('%d %b %Y')}"
                        )
    else:
        with st.container(border=True):
            st.info("No books have been added yet.")

    #  MOST BORROWED BOOKS 
    st.markdown(
        '<div class="section-title">Most Borrowed Books</div>',
        unsafe_allow_html=True
    )
    borrow_counts = defaultdict(int)
    book_images = {}
    # Get book images using book titles
    for book_id, book in books.items():
        if not isinstance(book, dict):
            continue
        title = str(book.get("title", "")).strip()
        if title:
            book_images[title] = book
    # Count successful borrowing transactions
    for item in history.values():
        if not isinstance(item, dict):
            continue
        action = str(
            item.get("action", "")
        ).strip().lower()
        if action != "check-out":
            continue
        book_id = str(item.get("book_id", ""))
        book_record = books.get(book_id, {})
        if not isinstance(book_record, dict):
            book_record = {}
        title = str(
            item.get("title")
            or book_record.get("title", "")
        ).strip()
        if title:
            borrow_counts[title] += 1
            if title not in book_images and book_record:
                book_images[title] = book_record
    # Sort books by borrowing count
    top_books = sorted(
        borrow_counts.items(),
        key=lambda x: x[1],
        reverse=True
    )[:4]
    #  DISPLAY TOP 4 BOOKS 
    with st.container(border=True):
        if top_books:
            for rank, (title, count) in enumerate(
                top_books, start=1
            ):
                col1, col2, col3, col4 = st.columns(
                    [0.07, 0.12, 0.63, 0.18]
                )
                #  RANK 
                with col1:
                    st.markdown(
                        f"""
                        <div style="
                            display:flex;
                            align-items:center;
                            height:85px;
                            font-size:18px;
                            font-weight:600;
                            color:#263A5B;
                        ">
                            {rank}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                #  BOOK IMAGE 
                with col2:
                    book = book_images.get(title, {})
                    display_book_image(
                        book.get("image"),
                        book.get("image_url")
                    )
                #  BOOK DETAILS 
                with col3:
                    st.markdown(
                        f"""
                        <div style="
                            display:flex;
                            flex-direction:column;
                            justify-content:center;
                            min-height:85px;
                        ">
                            <div style="
                                font-size:16px;
                                font-weight:600;
                                color:#222222;
                            ">
                                {title}
                            </div>
                            <div style="
                                font-size:13px;
                                color:#858585;
                                margin-top:5px;
                            ">
                                Times borrowed
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                #  BORROW COUNT 
                with col4:
                    st.markdown(
                        f"""
                        <div style="
                            display:flex;
                            align-items:center;
                            justify-content:flex-end;
                            height:85px;
                            font-size:20px;
                            font-weight:600;
                            color:#263A5B;
                        ">
                            {count}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                #  DIVIDER 
                if rank != len(top_books):
                    st.divider()
        else:
            st.info("No books have been borrowed yet.")

#  ROUTER 
def home_page():
    if not st.session_state.logged_in:
        login_page()
    elif st.session_state.role == "admin":
        sidebar_logout()
        dashboard_page()
#  ROLE-BASED NAVIGATION 
if not st.session_state.logged_in:
    # Before login
    pages = [
        st.Page(
            home_page,
            title="Home",
            default=True
        )
    ]
elif st.session_state.role == "admin":
    # ADMIN NAVIGATION
    pages = [
        st.Page(home_page, title="Home", default=True),
        st.Page(
            "pages/manage_books.py",
            title="Manage Books"
        ),
        st.Page(
            "pages/manage_students.py",
            title="Manage Students"
        ),
        st.Page(
            "pages/issue_book.py",
            title="Issue Book"
        ),
        st.Page(
            "pages/return_book.py",
            title="Return Book"
        ),
        st.Page(
            "pages/overdue.py",
            title="Overdue"
        ),
        st.Page(
            "pages/transaction_history.py",
            title="Transaction History"
        )
    ]
elif st.session_state.role == "student":
    # STUDENT NAVIGATION
    pages = [
        st.Page(
            "pages/student/library_rules.py",
            title="Library Rules",
            default=True
        ),
        st.Page(
            "pages/student/student_status.py",
            title="Student Portal"
        ),
        st.Page(
            "pages/student/browse_books.py",
            title="Browse Books"
        )
    ]
pg = st.navigation(pages)
pg.run()
