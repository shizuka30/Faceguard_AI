from src.core.face_engine import FaceEngine
from src.database.db_manager import DBManager
import cv2

# 1. Initialize Systems
engine = FaceEngine()
db = DBManager()

# 2. Load the image
img_path = "test.jpg"
img = cv2.imread(img_path)

if img is None:
    print("❌ Error: test.jpg missing!")
else:
    # 3. Get Embedding (Member 1 Logic)
    faces = engine.analyze_frame(img)
    
    if faces:
        face = faces[0]
        embedding = engine.get_embedding(face)
        
        # 4. Save to Database (Member 2 Logic)
        print(f"Detected Face! Saving to Database...")
        user_id = db.register_user(name="Elon Musk", role="CEO", embedding=embedding)
        
        if user_id:
            print(f"✅ SUCCESS! User registered with ID: {user_id}")
            print("   (Data is now permanently stored in 'database/faceguard.db')")
    else:
        print("❌ No face detected in image.")