import mediapipe as mp
import os

try:
    print(f"📂 Loading MediaPipe from: {mp.__file__}")
    if "site-packages" not in mp.__file__:
        print("⚠️ WARNING: You have a local file named 'mediapipe.py' or a folder acting as the library!")
        print("   Please rename/delete it.")
    else:
        print("✅ Path looks correct (system library).")
        
    print(f"🛠️ Available attributes: {dir(mp)[:10]}...") 
    
    # Test the solutions module specifically
    print(f"🧠 Solutions available: {mp.solutions}")
    print("🚀 SUCCESS: MediaPipe is working!")

except AttributeError as e:
    print(f"❌ ERROR: {e}")
except Exception as e:
    print(f"❌ UNEXPECTED ERROR: {e}")