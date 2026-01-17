import os
import cv2

folder_path = r"C:\FaceGuard_AI"
print(f"📂 Checking folder: {folder_path}")

# 1. List all files
files = os.listdir(folder_path)
print("--- Files found ---")
found_image = False
for f in files:
    print(f"  - {f}")
    if "test" in f.lower():
        found_image = True

# 2. Try to verify the image specifically
image_path = os.path.join(folder_path, "test.jpg")
if found_image:
    print(f"\n✅ I see a file named 'test'. attempting to read: {image_path}")
    img = cv2.imread(image_path)
    if img is None:
        print("❌ ERROR: File exists but OpenCV cannot read it. (Maybe corrupt?)")
    else:
        print(f"🎉 SUCCESS! Image loaded. Dimensions: {img.shape}")
        print("You can now run 'python src/core/face_engine.py'!")
else:
    print("\n❌ PROBLEM: I do not see 'test.jpg' in this list.")
    print("Please COPY your photo into this folder.")