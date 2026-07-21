import mysql.connector
import os
import base64
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv('DB_HOST')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')
DB_NAME = os.getenv('DB_NAME')

def get_db_connection():
    """Establish database connection."""
    try:
        return mysql.connector.connect(host=DB_HOST,
                                       user=DB_USER,
                                       password=DB_PASSWORD,
                                       database=DB_NAME)
    except mysql.connector.Error as err:
        print(f"Error connecting to MySQL: {err}")
        return None

def fetch_intruders():
    """Fetch intruder records with Base64-encoded images for frontend display."""
    conn = get_db_connection()
    if conn is None:
        print("DEBUG: fetch_intruders() - Database connection failed")
        return []

    cursor = conn.cursor()
    query = "SELECT image_blob, confidence, timestamp, name FROM intruders ORDER BY timestamp DESC"

    try:
        print("DEBUG: fetch_intruders() - Attempting to execute query:", query)
        cursor.execute(query)
        print("DEBUG: fetch_intruders() - Query executed successfully")
        intruders_data = cursor.fetchall()
        print(f"DEBUG: fetch_intruders() - Fetched {len(intruders_data)} rows.")
        print(f"DEBUG: fetch_intruders() - Raw data fetched: {intruders_data}")

        intruders = []
        for i, row in enumerate(intruders_data):
            print(f"DEBUG: fetch_intruders() - Processing row {i}: {row}")
            try:
                image_blob, confidence, timestamp, name = row
                if image_blob is not None:
                    image_base64 = base64.b64encode(image_blob).decode('utf-8')
                else:
                    image_base64 = ""
                intruders.append({
                    "image": image_base64,
                    "confidence": confidence,
                    "timestamp": timestamp,
                    "event_name": name
                })
                print(f"DEBUG: fetch_intruders() - Processed row {i} successfully")
            except Exception as e:
                print(f"ERROR: fetch_intruders() - Error processing row {i}: {e}")
                print(f"ERROR: fetch_intruders() - проблемная строка: {row}") # Print the problematic row

        print(f"DEBUG: fetch_intruders() - Returning intruders list of length: {len(intruders)}")
        return intruders

    except mysql.connector.Error as err:
        print(f"ERROR: fetch_intruders() - MySQL error: {err}")
        return []

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
        print("DEBUG: fetch_intruders() - Connection closed")


def insert_intruder(image_blob, confidence, timestamp, name="unknown"):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            return
        cursor = conn.cursor()
        sql = "INSERT INTO intruders (image_blob, confidence, timestamp, name) VALUES (%s, %s, %s, %s)"
        val = (image_blob, confidence, timestamp, name)
        cursor.execute(sql, val)
        conn.commit()
        print(f"✅ Intruder data inserted. ID: {cursor.lastrowid}")
    except mysql.connector.Error as err:
        print(f"MySQL error: {err}")
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()



def register_user(username, password):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
    connection.commit()
    cursor.close()
    connection.close()

def verify_user(username, password):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
    user = cursor.fetchone()
    cursor.close()
    connection.close()
    return user
def user_exists(username):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
    cursor.close()
    connection.close()
    return user