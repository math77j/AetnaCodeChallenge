"""
Database utilities for SQLite operations.
Handles schema creation, data selection, and enriched data insertion.
"""

import sqlite3
import pandas as pd
from pathlib import Path
from typing import List, Tuple, Optional

# Navigate from src/aetnacodechallenge/ up to project root
PROJECT_ROOT = Path(__file__).parent.parent.parent
DB_PATH = PROJECT_ROOT / "db" / "movies.db"
RATINGS_DB_PATH = PROJECT_ROOT / "db" / "ratings.db"


class MovieDatabase:
    """SQLite database handler for movies and ratings."""

    def __init__(self, db_path: Path = DB_PATH):
        """Initialize database connection."""
        self.db_path = db_path
        self.conn = None

    def connect(self):
        """Establish database connection."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        return self.conn

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def get_sample_movies(self, limit: int = 100) -> List[dict]:
        """
        Get sample of movies with budget > 0 and revenue > 0.

        Args:
            limit: Number of movies to retrieve

        Returns:
            List of dicts with movie data
        """
        if not self.conn:
            self.connect()

        query = """
        SELECT 
            movieId,
            title,
            genres,
            budget,
            revenue,
            overview,
            releaseDate,
            runtime,
            language
        FROM movies
        WHERE budget > 0 AND revenue > 0
        ORDER BY movieId
        LIMIT ?
        """

        df = pd.read_sql_query(query, self.conn, params=(limit,))
        return df.to_dict(orient="records")

    def get_movie_avg_rating(self, movie_id: int) -> float:
        """Get average rating for a movie from ratings database."""
        try:
            ratings_conn = sqlite3.connect(RATINGS_DB_PATH)
            cursor = ratings_conn.cursor()
            cursor.execute(
                "SELECT AVG(rating) as avg_rating FROM ratings WHERE movieId = ?",
                (movie_id,)
            )
            result = cursor.fetchone()
            ratings_conn.close()

            return result[0] if result and result[0] else 0.0
        except Exception as e:
            print(f"Error getting rating for movie {movie_id}: {e}")
            return 0.0

    def create_enriched_table(self):
        """Create movies_enriched table if it doesn't exist."""
        if not self.conn:
            self.connect()

        cursor = self.conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies_enriched (
            movieId INTEGER PRIMARY KEY,
            sentiment TEXT NOT NULL,
            budget_tier TEXT NOT NULL,
            revenue_tier TEXT NOT NULL,
            effectiveness_score INTEGER NOT NULL,
            target_audience TEXT NOT NULL,
            enriched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (movieId) REFERENCES movies(movieId)
        )
        """)
        self.conn.commit()
        print("✅ Created movies_enriched table")

    def insert_enriched_movie(self, movie_id: int, enrichment: dict) -> bool:
        """
        Insert enriched movie data.

        Args:
            movie_id: Movie ID
            enrichment: Dict with enriched attributes

        Returns:
            True if successful, False otherwise
        """
        if not self.conn:
            self.connect()

        try:
            cursor = self.conn.cursor()
            cursor.execute("""
            INSERT OR REPLACE INTO movies_enriched 
            (movieId, sentiment, budget_tier, revenue_tier, effectiveness_score, target_audience)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                movie_id,
                enrichment["sentiment"],
                enrichment["budget_tier"],
                enrichment["revenue_tier"],
                enrichment["effectiveness_score"],
                enrichment["target_audience"],
            ))
            return True
        except Exception as e:
            print(f"Error inserting movie {movie_id}: {e}")
            return False

    def bulk_insert_enriched(self, enriched_data: List[Tuple]) -> int:
        """
        Bulk insert enriched movie data.

        Args:
            enriched_data: List of tuples (movieId, sentiment, budget_tier, revenue_tier, score, audience)

        Returns:
            Number of rows inserted
        """
        if not self.conn:
            self.connect()

        try:
            cursor = self.conn.cursor()
            cursor.executemany("""
            INSERT OR REPLACE INTO movies_enriched 
            (movieId, sentiment, budget_tier, revenue_tier, effectiveness_score, target_audience)
            VALUES (?, ?, ?, ?, ?, ?)
            """, enriched_data)
            self.conn.commit()
            return cursor.rowcount
        except Exception as e:
            print(f"Error in bulk insert: {e}")
            return 0

    def get_enriched_movies(self, limit: Optional[int] = None) -> pd.DataFrame:
        """Retrieve enriched movies with original data."""
        if not self.conn:
            self.connect()

        query = """
        SELECT 
            m.movieId,
            m.title,
            m.genres,
            m.budget,
            m.revenue,
            m.overview,
            m.releaseDate,
            e.sentiment,
            e.budget_tier,
            e.revenue_tier,
            e.effectiveness_score,
            e.target_audience
        FROM movies m
        JOIN movies_enriched e ON m.movieId = e.movieId
        ORDER BY m.movieId
        """

        if limit:
            query += f" LIMIT {limit}"

        return pd.read_sql_query(query, self.conn)

    def get_enriched_count(self) -> int:
        """Get count of enriched movies."""
        if not self.conn:
            self.connect()

        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM movies_enriched")
        return cursor.fetchone()[0]
