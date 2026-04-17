import sqlite3
import pandas as pd
from pathlib import Path

# Database paths - navigate up one level from utils/ to project root
PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / "db" / "movies.db"
RATINGS_DB_PATH = PROJECT_ROOT / "db" / "ratings.db"


def explore_movies_db():
    """Explore the movies database schema and sample data."""
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get table names
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"\n📊 Tables in movies.db: {[t[0] for t in tables]}\n")
    
    # Explore movies table
    #df = pd.read_sql_query("SELECT * FROM movies LIMIT 5;", conn)
    df = pd.read_sql_query("SELECT * FROM movies;", conn)
    print("Movies Table Schema & Sample:")

    #print shape
    print(f"Shape: {df.shape}")

    #print schema and data types
    print(f"Info:")
    print(df.info())

    #print description
    print(f"Description:\n{df.describe()}\n")

    print("Sample data (first 5 rows):")
    print(df.head().to_string())




    # Get movie count
    cursor.execute("SELECT COUNT(*) FROM movies;")
    count = cursor.fetchone()[0]
    print(f"\n✅ Total movies in database: {count}")
    
    conn.close()


def explore_ratings_db():
    """Explore the ratings database schema and sample data."""
    try:
        conn = sqlite3.connect(RATINGS_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"\n⭐ Tables in ratings.db: {[t[0] for t in tables]}\n")
        
        # Explore ratings table
        df = pd.read_sql_query("SELECT * FROM ratings;", conn)

        #print shape
        print(f"Shape: {df.shape}")

        #print schema and data types
        print(f"Info:")
        print(df.info())

        #print description
        print(f"Description:\n{df.describe()}\n")

        #Print first 5 rows

        print("Sample data (first 5 rows):")
        print(df.head().to_string())
        
        # Get ratings count
        cursor.execute("SELECT COUNT(*) FROM ratings;")
        count = cursor.fetchone()[0]
        print(f"\n✅ Total ratings in database: {count}")
        
        conn.close()
    except Exception as e:
        print(f"⚠️ Could not read ratings.db: {e}")


if __name__ == "__main__":
    print("=" * 80)
    print("DATABASE EXPLORATION")
    print("=" * 80)
    explore_movies_db()
    explore_ratings_db()
    print("\n" + "=" * 80)
