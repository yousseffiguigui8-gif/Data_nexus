import os

# Get the full path of where this script is running
current_path = os.getcwd()
db_file = "gamedev.db"
full_path = os.path.join(current_path, db_file)

print(f"Looking for database in: {current_path}")

if os.path.exists(full_path):
    try:
        os.remove(full_path)
        print("[OK] DATABASE DELETED. Memory is wiped.")
    except PermissionError:
        print("[ERROR] Close the bot first! The file is locked.")
else:
    print("[INFO] File not found. The database is already gone or never existed.")