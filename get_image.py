import requests

# URL of a standard test image from the InsightFace repository
url = "https://raw.githubusercontent.com/deepinsight/insightface/master/python-package/insightface/data/images/tom_cruise.jpg"

print("Downloading valid test image...")
try:
    response = requests.get(url)
    with open("test.jpg", "wb") as f:
        f.write(response.content)
    print("✅ Success! 'test.jpg' has been replaced with a valid image.")
except Exception as e:
    print(f"❌ Failed to download: {e}")