import os
import requests

file_path = r"C:\FaceGuard_AI\test.jpg"

# 1. Delete the fake 14-byte file
if os.path.exists(file_path):
    os.remove(file_path)
    print("🗑️ Deleted the broken 14-byte file.")

# 2. Download from Wikipedia (Reliable Link)
url = "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ed/Elon_Musk_Royal_Society.jpg/400px-Elon_Musk_Royal_Society.jpg"

print("⬇️ Downloading valid image from Wikipedia...")
try:
    headers = {'User-Agent': 'Mozilla/5.0'} # Pretend to be a browser
    response = requests.get(url, headers=headers)
    
    with open(file_path, "wb") as f:
        f.write(response.content)
        
    size = os.path.getsize(file_path)
    print(f"✅ SUCCESS! Created 'test.jpg'.")
    print(f"   File size: {size} bytes") # Should be > 10,000
    
    if size < 1000:
        print("⚠️ WARNING: File is still too small. Manual download needed.")
        
except Exception as e:
    print(f"❌ Failed: {e}")