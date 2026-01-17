import streamlit as st
import cv2
import numpy as np
import time
import pandas as pd
from src.core.face_engine import FaceEngine
from src.core.liveness import LivenessDetector
from src.core.mask_detector import MaskDetector
from src.database.db_manager import DBManager
from src.utils.notifications import trigger_alert

# ==========================================
# ⚙️ CONFIGURATION & SETUP
# ==========================================
SIMILARITY_THRESHOLD = 0.5  # Threshold for ArcFace (0.5 is standard)
LOG_COOLDOWN = 15           # Seconds to wait before logging the same person again

# Initialize resources (Cached to prevent reloading on every click)
@st.cache_resource
def load_resources():
    print("Loading AI Engines and Database...")
    engine = FaceEngine()         # InsightFace (Recognition)
    liveness = LivenessDetector() # MediaPipe (Blink Detection)
    mask_det = MaskDetector()     # HSV Histogram (Mask Detection)
    db = DBManager()              # SQLite (Storage)
    return engine, liveness, mask_det, db

engine, liveness_detector, mask_detector, db = load_resources()

# Initialize Session State variables
if 'last_logged' not in st.session_state:
    st.session_state['last_logged'] = {}

# Tracks if the user has passed the "Blink Test"
if 'liveness_verified' not in st.session_state:
    st.session_state['liveness_verified'] = False

# ==========================================
# 🧠 HELPER FUNCTIONS
# ==========================================
def recognize_face(embedding, known_vectors, known_names, known_ids):
    """
    Compares the live face vector with the database vectors using Cosine Similarity.
    """
    if known_vectors is None or len(known_vectors) == 0:
        return "Unknown", None, 0.0

    # 1. Normalize vectors
    norm_embedding = embedding / np.linalg.norm(embedding)
    norm_known = known_vectors / np.linalg.norm(known_vectors, axis=1, keepdims=True)

    # 2. Calculate Cosine Similarity
    scores = np.dot(norm_known, norm_embedding)
    
    # 3. Find best match
    best_idx = np.argmax(scores)
    best_score = scores[best_idx]

    if best_score > SIMILARITY_THRESHOLD:
        return known_names[best_idx], known_ids[best_idx], best_score
    else:
        return "Unknown", None, best_score

# ==========================================
# 🖥️ STREAMLIT INTERFACE
# ==========================================
st.sidebar.title("🛡️ FaceGuard AI")
st.sidebar.info("System Status: Online 🟢")

# UPDATED NAVIGATION: "User Management" instead of just Register
page = st.sidebar.radio("Navigate", ["Live Security Feed", "User Management", "Access Logs"])

# --- PAGE 1: LIVE SECURITY FEED ---
if page == "Live Security Feed":
    st.title("🎥 Live Surveillance")
    
    # Load Database
    known_ids, known_names, known_roles, known_vectors = db.load_all_embeddings()
    st.caption(f"Database loaded: {len(known_names)} authorized personnel.")

    run_camera = st.checkbox("Start Camera", value=True)
    FRAME_WINDOW = st.image([])
    status_placeholder = st.empty()

    cap = cv2.VideoCapture(0)

    while run_camera:
        ret, frame = cap.read()
        if not ret:
            st.error("Camera failed to open.")
            break

        # Resize for performance
        small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        
        # 1. Detect Faces (InsightFace)
        faces = engine.analyze_frame(small_frame)

        # 2. Security Reset: If no one is there, reset Liveness status
        if len(faces) == 0:
            st.session_state['liveness_verified'] = False
        
        # 3. Check Liveness (Global Check)
        is_blinking, _ = liveness_detector.check_liveness(frame)
        if is_blinking:
            st.session_state['liveness_verified'] = True

        for idx, face in enumerate(faces):
            # Scale bbox back to original size
            bbox = (face.bbox * 2).astype(int)
            
            # --- FEATURE: MASK DETECTION ---
            # Extract face crop for mask analysis
            y1, y2 = max(0, bbox[1]), min(frame.shape[0], bbox[3])
            x1, x2 = max(0, bbox[0]), min(frame.shape[1], bbox[2])
            face_crop = frame[y1:y2, x1:x2]
            
            mask_status = mask_detector.detect_mask(face_crop)
            
            # --- UI COLORS & TEXT ---
            box_color = (255, 255, 0) # Cyan (Waiting)
            label_text = "Scanning..."
            status_text = "PLEASE BLINK TO VERIFY"
            mask_msg_color = (0, 165, 255) if mask_status == "Mask Detected" else (200, 200, 200)
            
            # --- RECOGNITION LOGIC ---
            # Strict Rule: Recognition ONLY runs if Liveness is Verified
            if st.session_state['liveness_verified']:
                status_text = "LIVENESS CONFIRMED"
                
                # Get Embedding & Recognize
                embedding = engine.get_embedding(face)
                name, user_id, score = recognize_face(embedding, known_vectors, known_names, known_ids)

                if name == "Unknown":
                    box_color = (0, 0, 255) # Red
                    label_text = f"Unknown ({score:.2f})"
                    
                    # LOGGING & ALERTS (Intruder)
                    current_time = time.time()
                    last_time = st.session_state['last_logged'].get("Unknown", 0)
                    if current_time - last_time > LOG_COOLDOWN:
                        print("🚨 Intruder Detected! Sending Alert...")
                        trigger_alert(location="Main Gate") 
                        status_placeholder.error("🚨 INTRUDER DETECTED! Alert Sent.")
                        db.log_entry("INT-001", "Unknown", "Intruder", "Intruder Warning")
                        st.session_state['last_logged']["Unknown"] = current_time

                else:
                    box_color = (0, 255, 0) # Green
                    label_text = f"{name} ({score:.2f})"
                    
                    # LOGGING (Authorized)
                    current_time = time.time()
                    last_time = st.session_state['last_logged'].get(name, 0)
                    if current_time - last_time > LOG_COOLDOWN:
                        idx_role = known_ids.index(user_id)
                        role = known_roles[idx_role]
                        status_placeholder.success(f"✅ Access Granted: {name}")
                        db.log_entry(user_id, name, role, "Authorized")
                        st.session_state['last_logged'][name] = current_time

            # --- DRAW VISUALS ---
            # 1. Bounding Box
            cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), box_color, 2)
            
            # 2. Name & Score (Top)
            cv2.putText(frame, label_text, (bbox[0], bbox[1]-10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, box_color, 2)
            
            # 3. Liveness Status (Bottom)
            liveness_color = (0, 255, 0) if st.session_state['liveness_verified'] else (0, 0, 255)
            cv2.putText(frame, status_text, (bbox[0], bbox[3]+25), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, liveness_color, 2)
            
            # 4. Mask Status (Top-Top)
            cv2.putText(frame, f"{mask_status}", (bbox[0], bbox[1]-35), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, mask_msg_color, 2)

        FRAME_WINDOW.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    
    cap.release()

# --- PAGE 2: USER MANAGEMENT (NEW & UPGRADED) ---
elif page == "User Management":
    st.title("👥 User Management Portal")
    
    # Create Tabs for better organization
    tab1, tab2 = st.tabs(["➕ Add New User", "🗑️ Manage Existing Users"])
    
    # === TAB 1: REGISTER (Existing Logic) ===
    with tab1:
        st.subheader("Register New Personnel")
        col1, col2 = st.columns(2)
        with col1:
            new_name = st.text_input("Full Name")
            new_role = st.selectbox("Role", ["Employee", "Admin", "Security", "Guest"])
        
        img_file_buffer = st.camera_input("Take a clear photo", key="camera_register")

        if img_file_buffer is not None:
            file_bytes = np.asarray(bytearray(img_file_buffer.read()), dtype=np.uint8)
            img = cv2.imdecode(file_bytes, 1)

            faces = engine.analyze_frame(img)
            
            if len(faces) == 0:
                st.error("⚠️ No face detected. Please try again.")
            elif len(faces) > 1:
                st.error("⚠️ Multiple faces detected. Ensure only one person is in frame.")
            else:
                st.image(img, channels="BGR", caption=f"Preview: {new_name}")
                
                if st.button("💾 Save to Database"):
                    if not new_name:
                        st.error("Please enter a name first.")
                    else:
                        embedding = engine.get_embedding(faces[0])
                        user_id = db.register_user(new_name, new_role, embedding)
                        
                        if user_id:
                            st.success(f"✅ User {new_name} registered successfully (ID: {user_id})!")
                            st.balloons()
                            st.cache_resource.clear() # Force reload of DB for live feed
    
    # === TAB 2: DELETE USERS (New Logic) ===
    with tab2:
        st.subheader("Database Records")
        
        # Load current users
        known_ids, known_names, known_roles, _ = db.load_all_embeddings()
        
        if not known_ids:
            st.info("Database is empty.")
        else:
            # Create a simple dataframe for display
            data = {"ID": known_ids, "Name": known_names, "Role": known_roles}
            df_users = pd.DataFrame(data)
            st.dataframe(df_users, use_container_width=True)
            
            st.divider()
            st.warning("⛔ Danger Zone: Delete User")
            
            # Dropdown to select user to delete
            # Format: "ID - Name"
            user_options = [f"{uid} - {name}" for uid, name in zip(known_ids, known_names)]
            selected_user = st.selectbox("Select User to Remove", user_options)
            
            if st.button("🗑️ Permanently Delete User"):
                # Extract ID from string "123 - John"
                user_id_to_delete = int(selected_user.split(" - ")[0])
                
                try:
                    success = db.delete_user(user_id_to_delete)
                    if success:
                        st.success(f"User {user_id_to_delete} deleted.")
                        st.cache_resource.clear() # IMPORTANT: Clear cache to update recognition
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Failed to delete user.")
                except AttributeError:
                    st.error("❌ Error: 'delete_user' method not found in DBManager. Please update src/database/db_manager.py")

# --- PAGE 3: ACCESS LOGS ---
elif page == "Access Logs":
    st.title("📝 Security Logs")
    
    if st.button("🔄 Refresh Logs"):
        st.rerun()

    conn = db.conn
    try:
        query = "SELECT id, name, role, status, timestamp FROM logs ORDER BY timestamp DESC"
        df = pd.read_sql(query, conn)
        
        if not df.empty:
            def highlight_rows(row):
                return ['background-color: #ffcccc'] * len(row) if row.status == "Intruder Warning" else [''] * len(row)

            st.dataframe(df.style.apply(highlight_rows, axis=1), use_container_width=True)
            st.subheader("📊 Activity Analytics")
            st.bar_chart(df['status'].value_counts())
        else:
            st.info("No logs found in database.")
            
    except Exception as e:
        st.error(f"Error loading logs: {e}")