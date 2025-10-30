#!/usr/bin/env python3
"""
Script to create the pici_db database if it doesn't exist
"""
import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_database():
    """Create the pici_db database if it doesn't exist"""

    # Database connection parameters
    host = os.getenv('POSTGRES_SERVER')
    port = os.getenv('POSTGRES_PORT', 5432)
    user = os.getenv('POSTGRES_USER')
    password = os.getenv('POSTGRES_PASSWORD')
    database_name = os.getenv('POSTGRES_DB', 'pici_db')

    if not all([host, user, password]):
        print("Error: Missing required database configuration")
        print("Please check your .env file has POSTGRES_SERVER, POSTGRES_USER, and POSTGRES_PASSWORD")
        sys.exit(1)

    # Connect to default database first to create our database
    try:
        print(f"Connecting to Neon database server...")

        # For Neon, we connect to the default 'neondb' database first
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database='neondb',  # Connect to default Neon database
            sslmode='require'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

        cursor = conn.cursor()

        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s", (database_name,))
        exists = cursor.fetchone()

        if exists:
            print(f"Database '{database_name}' already exists.")
        else:
            print(f"Creating database '{database_name}'...")
            cursor.execute(f'CREATE DATABASE "{database_name}"')
            print(f"Database '{database_name}' created successfully!")

        cursor.close()
        conn.close()

        # Test connection to the new database
        print(f"Testing connection to '{database_name}'...")
        test_conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database_name,
            sslmode='require'
        )
        test_conn.close()
        print("Database connection test successful!")

        return True

    except psycopg2.Error as e:
        print(f"Database error: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = create_database()
    if success:
        print("\nDatabase setup completed successfully!")
        print("You can now run: alembic upgrade head")
    else:
        print("\nDatabase setup failed!")
        sys.exit(1)