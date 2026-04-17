"""
Query engine for filtering and searching enriched movies.
Provides flexible filtering capabilities for recommendations and analysis.
"""

import json
from typing import List, Dict, Optional
import pandas as pd
from .db_utils import MovieDatabase


class QueryEngine:
    """Handles movie filtering and query parsing."""

    def __init__(self):
        """Initialize query engine with database."""
        self.db = MovieDatabase()
        self.db.connect()
        self.movies_df = None
        self._load_movies()

    def _load_movies(self):
        """Load all enriched movies into memory for faster filtering."""
        self.movies_df = self.db.get_enriched_movies()
        print(f"✅ Loaded {len(self.movies_df)} enriched movies")

    def close(self):
        """Close database connection."""
        self.db.close()

    def search_by_criteria(self, **criteria) -> pd.DataFrame:
        """
        Filter movies by multiple criteria.

        Supported criteria:
            - genres: List of genre strings
            - sentiment: "positive" | "neutral" | "negative"
            - budget_tier: "low" | "medium" | "high"
            - revenue_tier: "low" | "medium" | "high"
            - effectiveness_score_min: int (1-10)
            - effectiveness_score_max: int (1-10)
            - runtime_min: float (minutes)
            - runtime_max: float (minutes)
            - release_year: int

        Returns:
            Filtered DataFrame
        """
        df = self.movies_df.copy()

        # Genres filter
        if "genres" in criteria and criteria["genres"]:
            genres = criteria["genres"]
            if isinstance(genres, str):
                genres = [genres]

            def has_genre(genre_json_str):
                try:
                    genres_list = json.loads(genre_json_str)
                    genre_names = [g.get("name", "").lower() for g in genres_list]
                    return any(req_genre.lower() in genre_names for req_genre in genres)
                except:
                    return False

            df = df[df["genres"].apply(has_genre)]

        # Sentiment filter
        if "sentiment" in criteria and criteria["sentiment"]:
            sentiment = criteria["sentiment"].lower()
            df = df[df["sentiment"].str.lower() == sentiment]

        # Budget tier filter
        if "budget_tier" in criteria and criteria["budget_tier"]:
            budget_tier = criteria["budget_tier"].lower()
            df = df[df["budget_tier"].str.lower() == budget_tier]

        # Revenue tier filter
        if "revenue_tier" in criteria and criteria["revenue_tier"]:
            revenue_tier = criteria["revenue_tier"].lower()
            df = df[df["revenue_tier"].str.lower() == revenue_tier]

        # Effectiveness score range
        if "effectiveness_score_min" in criteria:
            df = df[df["effectiveness_score"] >= criteria["effectiveness_score_min"]]
        if "effectiveness_score_max" in criteria:
            df = df[df["effectiveness_score"] <= criteria["effectiveness_score_max"]]

        # Runtime range
        if "runtime_min" in criteria:
            df = df[df["runtime"] >= criteria["runtime_min"]]
        if "runtime_max" in criteria:
            df = df[df["runtime"] <= criteria["runtime_max"]]

        # Release year
        if "release_year" in criteria:
            year = criteria["release_year"]
            df["year"] = pd.to_datetime(df["releaseDate"]).dt.year
            df = df[df["year"] == year]
            df = df.drop("year", axis=1)

        return df

    def parse_natural_query(self, query: str) -> Dict:
        """
        Parse natural language query into filter criteria.

        Examples:
            "action movies with high revenue" → {'genres': ['Action'], 'revenue_tier': 'high'}
            "positive sentiment dramas" → {'genres': ['Drama'], 'sentiment': 'positive'}
            "low budget comedies" → {'genres': ['Comedy'], 'budget_tier': 'low'}

        Returns:
            Dict of criteria for search_by_criteria()
        """
        criteria = {}
        query_lower = query.lower()

        # Genres detection
        genre_keywords = {
            "action": "Action",
            "comedy": "Comedy",
            "drama": "Drama",
            "horror": "Horror",
            "thriller": "Thriller",
            "romance": "Romance",
            "sci-fi": "Science Fiction",
            "science fiction": "Science Fiction",
            "adventure": "Adventure",
            "fantasy": "Fantasy",
            "animation": "Animation",
            "crime": "Crime",
        }

        for keyword, genre in genre_keywords.items():
            if keyword in query_lower:
                if "genres" not in criteria:
                    criteria["genres"] = []
                criteria["genres"].append(genre)

        # Sentiment detection
        if "positive" in query_lower or "uplifting" in query_lower or "feel-good" in query_lower:
            criteria["sentiment"] = "positive"
        elif "negative" in query_lower or "dark" in query_lower or "gritty" in query_lower:
            criteria["sentiment"] = "negative"
        elif "neutral" in query_lower or "mixed" in query_lower:
            criteria["sentiment"] = "neutral"

        # Budget tier detection
        if "low budget" in query_lower or "indie" in query_lower or "low-budget" in query_lower:
            criteria["budget_tier"] = "low"
        elif "high budget" in query_lower or "blockbuster" in query_lower or "big budget" in query_lower:
            criteria["budget_tier"] = "high"
        elif "medium budget" in query_lower:
            criteria["budget_tier"] = "medium"

        # Revenue tier detection
        if "high revenue" in query_lower or "commercial success" in query_lower or "successful" in query_lower or "box office hit" in query_lower:
            criteria["revenue_tier"] = "high"
        elif "low revenue" in query_lower or "box office flop" in query_lower:
            criteria["revenue_tier"] = "low"

        # Effectiveness score detection
        if "highly effective" in query_lower or "great roi" in query_lower:
            criteria["effectiveness_score_min"] = 7
        elif "successful" in query_lower and "effective" in query_lower:
            criteria["effectiveness_score_min"] = 6

        return criteria

    def get_top_movies(self, df: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
        """
        Get top movies from a filtered DataFrame sorted by effectiveness score.

        Args:
            df: Filtered DataFrame
            limit: Number of movies to return

        Returns:
            Top N movies by effectiveness score
        """
        return df.nlargest(limit, "effectiveness_score")

    def format_movie_for_display(self, movie: pd.Series) -> str:
        """Format a movie row as readable text."""
        return f"""
Title: {movie['title']}
Sentiment: {movie['sentiment']}
Budget Tier: {movie['budget_tier']} (${movie['budget']:,.0f})
Revenue Tier: {movie['revenue_tier']} (${movie['revenue']:,.0f})
Effectiveness Score: {movie['effectiveness_score']}/10
Target Audience: {movie['target_audience']}
Runtime: {movie['runtime']:.0f} minutes
Release Date: {movie['releaseDate']}
"""

    def get_stats(self) -> Dict:
        """Get statistics about available movies."""
        return {
            "total_movies": len(self.movies_df),
            "avg_effectiveness_score": self.movies_df["effectiveness_score"].mean(),
            "sentiment_distribution": self.movies_df["sentiment"].value_counts().to_dict(),
            "budget_tiers": self.movies_df["budget_tier"].value_counts().to_dict(),
            "revenue_tiers": self.movies_df["revenue_tier"].value_counts().to_dict(),
        }
