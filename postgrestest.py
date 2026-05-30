import psycopg2
from psycopg2 import OperationalError

def test_connection():
    try:
        connection = psycopg2.connect(
            host="117.250.132.91",
            user="devs",
            password="Supp0rt@123#",
            database="rds_production",
            port=5432,   # default PostgreSQL port
            connect_timeout=10
        )

        cursor = connection.cursor()
        cursor.execute("SELECT version();")
        db_version = cursor.fetchone()

        print("Connection successful!")
        print("PostgreSQL version:", db_version[0])

        cursor.close()
        connection.close()

    except OperationalError as e:
        print("Connection failed")
        print("Error:", e)

if __name__ == "__main__":
    test_connection()