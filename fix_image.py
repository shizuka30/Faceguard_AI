import os
import requests

# 1. Define the path
file_path = r"C:\FaceGuard_AI\test.jpg"

# 2. Delete the bad file if it exists
if os.path.exists(file_path):
    try:
        os.remove(file_path)
        print("🗑️ Deleted the old/corrupt 'test.jpg'.")
    except Exception as e:
        print(f"⚠️ Could not delete old file: {e}")

# 3. Download a guaranteed valid image (Tom Cruise from InsightFace repo)
url = "https://raw.githubusercontent.com/deepinsight/insightface/master/python-package/insightface/data/images/tom_cruise.jpg"
print("⬇️ Downloading a fresh test image...")

try:
    response = requests.get(url)
    with open(file_path, "wb") as f:
        f.write(response.content)
    print("✅ SUCCESS! A valid 'test.jpg' has been created.")
    print(f"   File size: {os.path.getsize(file_path)} bytes")
except Exception as e:
    print(f"❌ Failed to download: {e}")