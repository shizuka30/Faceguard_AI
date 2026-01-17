import os

# Get the folder where this script is located
current_folder = os.getcwd()
print(f"📂 Current Folder: {current_folder}")

print("\n--- Listing ALL files in this folder ---")
files = os.listdir(current_folder)

found_test = False
for f in files:
    print(f"   📄 Found file: '{f}'")
    if "test" in f.lower():
        found_test = True
        print(f"      ---> MATCH! You should use this filename: '{f}'")

if not found_test:
    print("\n❌ CRITICAL: Python does not see ANY file with 'test' in the name.")
else:
    print("\n✅ INFO: Update your face_engine.py with the exact filename above.")