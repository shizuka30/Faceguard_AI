import sqlite3
import numpy as np
import os
from datetime import datetime

class DBManager:
    def __init__(self, db_path='database/faceguard.db'):
        # Create the database folder if it doesn't exist
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Connect to SQLite
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # 1. Users Table (Stores Name & Role)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT DEFAULT 'employee',
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 2. Embeddings Table (Stores the 512 numbers as a BLOB)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS embeddings (
                user_id INTEGER,
                vector BLOB NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')

        # 3. Logs Table (Stores Attendance/Alerts)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                role TEXT,
                status TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        print(" [DB] Database Connected & Tables Ready.")

    def register_user(self, name, role, embedding):
        """
        Saves a new user and their face vector.
        """
        try:
            # 1. Insert User Info
            self.cursor.execute("INSERT INTO users (name, role) VALUES (?, ?)", (name, role))
            user_id = self.cursor.lastrowid
            
            # 2. Convert 512-float array to Bytes for storage
            vector_blob = embedding.tobytes()
            
            # 3. Insert Face Data
            self.cursor.execute("INSERT INTO embeddings (user_id, vector) VALUES (?, ?)", (user_id, vector_blob))
            
            self.conn.commit()
            return user_id
        except Exception as e:
            print(f" [DB] Error: {e}")
            return None

    def load_all_embeddings(self):
        """
        Loads all faces into memory for fast recognition.
        Returns: (IDs, Names, Roles, Matrix_of_Vectors)
        """
        self.cursor.execute("""
            SELECT u.id, u.name, u.role, e.vector 
            FROM users u 
            JOIN embeddings e ON u.id = e.user_id
        """)
        rows = self.cursor.fetchall()
        
        if not rows:
            return [], [], [], None

        ids = []
        names = []
        roles = []
        vectors = []

        for row in rows:
            ids.append(row[0])
            names.append(row[1])
            roles.append(row[2])
            # Convert Bytes back to Numpy Float32
            vectors.append(np.frombuffer(row[3], dtype=np.float32))

        return ids, names, roles, np.array(vectors)

    def log_entry(self, user_id, name, role, status):
        """
        Records an event (Attendance or Security Alert)
        """
        self.cursor.execute(
            "INSERT INTO logs (user_id, name, role, status) VALUES (?, ?, ?, ?)",
            (user_id, name, role, status)
        )
        self.conn.commit()

    # --- NEW METHOD ADDED FOR USER MANAGEMENT ---
    def delete_user(self, user_id):
        """
        Removes a user and their associated embeddings from the database.
        """
        try:
            # 1. Delete from embeddings table first (Foreign Key)
            self.cursor.execute("DELETE FROM embeddings WHERE user_id = ?", (user_id,))
            
            # 2. Delete from users table
            self.cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            
            self.conn.commit()
            print(f" [DB] User {user_id} deleted successfully.")
            return True
        except Exception as e:
            print(f" [DB] Error deleting user: {e}")
            return False