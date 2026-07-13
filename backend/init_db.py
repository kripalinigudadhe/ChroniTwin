import os
import pymysql
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'root')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '3306')
DB_NAME = os.getenv('DB_NAME', 'chronitwin')

def create_database_if_not_exists():
    print(f"Connecting to MySQL server at {DB_HOST}:{DB_PORT} as {DB_USER}...")
    try:
        # Connect without db name first
        connection = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=int(DB_PORT)
        )
        
        with connection.cursor() as cursor:
            # Create database query
            sql = f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            cursor.execute(sql)
            print(f"Database '{DB_NAME}' verified/created.")
            
        connection.close()
    except Exception as e:
        print(f"WARNING: Could not connect to MySQL to verify database: {str(e)}")
        print("Please ensure MySQL is running and DB_USER/DB_PASSWORD in backend/.env are correct.")
        print("We will attempt to let SQLAlchemy initialize anyway.")

def initialize_tables():
    from app import create_app
    from app.models import db
    
    app = create_app()
    with app.app_context():
        print("Initializing database tables via SQLAlchemy...")
        try:
            db.create_all()
            print("All database tables created successfully.")
        except Exception as e:
            print(f"ERROR: Table initialization failed: {str(e)}")
            raise e

if __name__ == '__main__':
    create_database_if_not_exists()
    initialize_tables()
