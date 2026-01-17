import mediapipe as mp
try:
    print(mp.solutions)
    print("✅ MediaPipe is working correctly!")
except AttributeError:
    print("❌ Still failing. The library is not installed correctly.")