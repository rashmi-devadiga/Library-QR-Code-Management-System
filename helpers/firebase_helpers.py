import pyrebase
import qrcode
from PIL import Image, ImageDraw, ImageFont
import io
import base64
import cv2
import streamlit as st
import tempfile
import os
from firebase_config import firebase_config

firebase = pyrebase.initialize_app(firebase_config)
auth = firebase.auth()
db = firebase.database()
storage = firebase.storage()

def generate_qr_code(book_id):
    # Get book details from Firebase
    book = db.child("books").child(book_id).get().val() or {}
    title = book.get("title", "Unknown")
    author = book.get("author", "Unknown")
    # Store all book details inside QR code
    qr_data = f"Book ID: {book_id}\nBook Title: {title}\nAuthor: {author}"
    qr = qrcode.make(qr_data)
    qr_img = qr.convert("RGB")
    width, height = qr_img.size
    new_height = height + 30
    new_img = Image.new("RGB", (width, new_height), "white")
    new_img.paste(qr_img, (0, 0))
    draw = ImageDraw.Draw(new_img)
    try:
        font = ImageFont.truetype("arial.ttf", 14)
    except:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), book_id, font=font)
    text_width = bbox[2] - bbox[0]
    text_position = ((width - text_width) // 2, height + 5)
    draw.text(text_position, book_id, fill="black", font=font)
    buf = io.BytesIO()
    new_img.save(buf, format="PNG")
    return buf.getvalue()

def get_download_link(image_bytes, filename="qr.png"):
    b64 = base64.b64encode(image_bytes).decode()
    return f'<a href="data:image/png;base64,{b64}" download="{filename}">Download QR</a>'

#  BOOK COVER IMAGE UPLOAD 
def upload_book_cover(uploaded_file, book_id):
    file_name = uploaded_file.name.replace(" ", "_")
    file_path = f"book_covers/{book_id}_{file_name}"
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(file_name)[1]
        ) as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name
        # Upload image to Firebase Storage
        storage.child(file_path).put(temp_path)
        # Get image URL
        image_url = storage.child(file_path).get_url(None)
        return image_url, file_path
    finally:
        # Small delay-free cleanup after upload completes
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except PermissionError:
                pass

def scan_qr_code_ui():
    st.write("Initializing QR Scanner...")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        st.error("Could not open webcam.")
        return None
    # Improve camera settings
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
    frame_display = st.empty()
    qr_detector = cv2.QRCodeDetector()
    scanned_book_id = None
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                st.warning("Failed to capture camera frame.")
                break
            # Try normal image detection
            data, bbox, _ = qr_detector.detectAndDecode(frame)
            # Try grayscale if normal detection fails
            if not data:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                data, bbox, _ = qr_detector.detectAndDecode(gray)
            # Try enhanced image if still not detected
            if not data:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                enhanced = cv2.adaptiveThreshold(
                    gray,
                    255,
                    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY,
                    31,
                    5
                )
                data, bbox, _ = qr_detector.detectAndDecode(enhanced)
            if data:
                st.write("QR data detected!")
                # Extract Book ID
                book_id = None
                for line in data.splitlines():
                    if line.strip().lower().startswith("book id:"):
                        book_id = line.split(":", 1)[1].strip()
                        break
                if not book_id:
                    book_id = data.strip()
                # Check Firebase
                book = db.child("books").child(book_id).get().val()
                if book:
                    scanned_book_id = book_id
                    st.success("QR Code Scanned Successfully!")
                    st.write(f"Book ID: {book_id}")
                    st.write(f"Book Title: {book.get('title', 'Unknown')}")
                    st.write(f"Author: {book.get('author', 'Unknown')}")
                    break
                else:
                    st.error(f"Book not found: {book_id}")
                    break
            frame_display.image(frame, channels="BGR")
    finally:
        cap.release()
        cv2.destroyAllWindows()
    return scanned_book_id
