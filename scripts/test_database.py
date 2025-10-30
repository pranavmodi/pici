#!/usr/bin/env python3
"""
Script to test database connection and verify tables were created
"""
import os
import sys
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_database():
    """Test database connection and verify tables"""

    # Database connection parameters
    host = os.getenv('POSTGRES_SERVER')
    port = os.getenv('POSTGRES_PORT', 5432)
    user = os.getenv('POSTGRES_USER')
    password = os.getenv('POSTGRES_PASSWORD')
    database_name = os.getenv('POSTGRES_DB', 'pici_db')

    if not all([host, user, password]):
        print("Error: Missing required database configuration")
        sys.exit(1)

    try:
        print(f"Connecting to database '{database_name}'...")

        # Connect to the database
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database_name,
            sslmode='require'
        )

        cursor = conn.cursor()

        # Test connection
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✓ Database connection successful!")
        print(f"  PostgreSQL version: {version[0]}")

        # List all tables
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)

        tables = cursor.fetchall()
        print(f"\n✓ Tables found ({len(tables)} total):")
        for table in tables:
            print(f"  - {table[0]}")

        # Check specific tables we expect
        expected_tables = [
            'alembic_version',
            'firms',
            'competitor_analyses',
            'competitors',
            'ranking_analyses',
            'website_analyses',
            'recommendations'
        ]

        found_tables = [table[0] for table in tables]
        missing_tables = [table for table in expected_tables if table not in found_tables]

        if missing_tables:
            print(f"\n⚠ Missing expected tables: {missing_tables}")
        else:
            print(f"\n✓ All expected tables found!")

        # Test a simple insert/select on firms table
        print(f"\n✓ Testing basic operations on 'firms' table...")

        # Insert test data (practice_areas is JSON column)
        import json
        cursor.execute("""
            INSERT INTO firms (name, location, practice_areas)
            VALUES (%s, %s, %s)
            RETURNING id;
        """, ("Test Firm", "Test City", json.dumps(["personal injury", "car accidents"])))

        firm_id = cursor.fetchone()[0]
        print(f"  - Inserted test firm with ID: {firm_id}")

        # Select the data back
        cursor.execute("SELECT name, location, practice_areas FROM firms WHERE id = %s", (firm_id,))
        result = cursor.fetchone()
        print(f"  - Retrieved: {result[0]} in {result[1]}, areas: {result[2]}")

        # Clean up test data
        cursor.execute("DELETE FROM firms WHERE id = %s", (firm_id,))
        print(f"  - Test data cleaned up")

        # Commit the transaction
        conn.commit()

        cursor.close()
        conn.close()

        print(f"\n🎉 Database test completed successfully!")
        print(f"   Database '{database_name}' is ready for use!")

        return True

    except psycopg2.Error as e:
        print(f"Database error: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_database()
    if not success:
        print("\n❌ Database test failed!")
        sys.exit(1)