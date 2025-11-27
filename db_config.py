"""
Database Configuration for Montenegro Ferry E-Ticket System
Connects to XAMPP MySQL
"""

import mysql.connector
from mysql.connector import Error

class TicketDB:
    @staticmethod
    def insert_user(traveler_id, name, status):
        query = '''
            INSERT INTO users (unique_id, name, status)
            VALUES (%s, %s, %s)
        '''
        params = (traveler_id, name, status)
        return DatabaseConfig.execute_query(query, params)

    @staticmethod
    def get_user_id(traveler_id):
        query = "SELECT user_id FROM users WHERE unique_id=%s"
        params = (traveler_id,)
        result = DatabaseConfig.execute_query(query, params, fetch=True)
        if result and len(result) > 0:
            return result[0]['user_id']
        return None
    @staticmethod
    def delete_ticket(traveler_id):
        # Delete from ticket_logs
        query1 = "DELETE FROM ticket_logs WHERE traveler_id=%s"
        params1 = (traveler_id,)
        DatabaseConfig.execute_query(query1, params1)
        # Also delete from users table
        query2 = "DELETE FROM users WHERE unique_id=%s"
        params2 = (traveler_id,)
        DatabaseConfig.execute_query(query2, params2)

    @staticmethod
    def insert_ticket(traveler_id, name, status, is_local, destination, is_pwd, fare, departure_time, qr_filename):
        # Insert user first
        TicketDB.insert_user(traveler_id, name, status)
        user_id = TicketDB.get_user_id(traveler_id)
        if user_id is None:
            print(f"Error: user_id not found for traveler_id {traveler_id}")
            return None
        query = '''
            INSERT INTO ticket_logs (traveler_id, full_name, status, user_id, is_local, destination, is_pwd, fare, departure_time, qr_filename)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        '''
        params = (traveler_id, name, status, user_id, int(is_local), destination, int(is_pwd), fare, departure_time, qr_filename)
        return DatabaseConfig.execute_query(query, params)

    @staticmethod
    def get_next_id():
        query = "SELECT MAX(ticket_id) FROM ticket_logs"
        result = DatabaseConfig.execute_query(query, fetch=True)
        max_id = result[0]['MAX(ticket_id)'] if result and result[0]['MAX(ticket_id)'] is not None else 0
        return f"{max_id+1:06d}"

    @staticmethod
    def get_all_tickets():
        query = "SELECT * FROM ticket_logs ORDER BY ticket_id ASC"
        return DatabaseConfig.execute_query(query, fetch=True)

    @staticmethod
    def verify_ticket(traveler_id):
        query = "UPDATE ticket_logs SET is_verified=1, verified_at=NOW() WHERE traveler_id=%s"
        params = (traveler_id,)
        return DatabaseConfig.execute_query(query, params)

class SettingsDB:
    @staticmethod
    def get_departure_time():
        query = "SELECT setting_value FROM settings WHERE setting_key='departure_time' ORDER BY id DESC LIMIT 1"
        result = DatabaseConfig.execute_query(query, fetch=True)
        if result and len(result) > 0:
            return result[0]['setting_value']
        return None

    @staticmethod
    def set_departure_time(time):
        # Upsert departure_time
        query = "INSERT INTO settings (setting_key, setting_value) VALUES ('departure_time', %s) ON DUPLICATE KEY UPDATE setting_value=VALUES(setting_value)"
        params = (time,)
        return DatabaseConfig.execute_query(query, params)

class DatabaseConfig:
    HOST = 'localhost'
    PORT = 3306
    DATABASE = 'ferry_system'
    USER = 'root'
    PASSWORD = ''  # XAMPP default is empty

    @staticmethod
    def get_connection():
        try:
            connection = mysql.connector.connect(
                host=DatabaseConfig.HOST,
                port=DatabaseConfig.PORT,
                database=DatabaseConfig.DATABASE,
                user=DatabaseConfig.USER,
                password=DatabaseConfig.PASSWORD
            )
            if connection.is_connected():
                return connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None

    @staticmethod
    def test_connection():
        connection = DatabaseConfig.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("SELECT VERSION()")
                version = cursor.fetchone()
                cursor.close()
                connection.close()
                return True, f"Connected to MySQL {version[0]}"
            except Error as e:
                return False, f"Error: {e}"
        return False, "Failed to connect to database"

    @staticmethod
    def execute_query(query, params=None, fetch=False):
        connection = DatabaseConfig.get_connection()
        if not connection:
            return None
        try:
            cursor = connection.cursor(dictionary=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            if fetch:
                result = cursor.fetchall()
                cursor.close()
                connection.close()
                return result
            else:
                connection.commit()
                last_id = cursor.lastrowid
                cursor.close()
                connection.close()
                return last_id
        except Error as e:
            print(f"Error executing query: {e}")
            if connection:
                connection.close()
            return None

if __name__ == "__main__":
    print("Testing database connection...")
    success, message = DatabaseConfig.test_connection()
    print(message)
    if success:
        print("\nDatabase connection successful!")
        print("You can now run admin.py and traveler.py with MySQL!")
    else:
        print("\nPlease ensure XAMPP MySQL is running and database 'ferry_system' exists.")
