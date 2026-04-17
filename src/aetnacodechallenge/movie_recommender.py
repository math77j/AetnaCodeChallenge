"""
Movie recommender system powered by Groq LLM.
Generates recommendations, predictions, and comparative analyses.
"""

import pandas as pd
from typing import List
from .query_engine import QueryEngine
from .groq_client import GroqClient


class MovieRecommender:
    """Generates recommendations and analyses using Groq and enriched data."""

    def __init__(self):
        """Initialize recommender with query engine and Groq client."""
        self.query_engine = QueryEngine()
        self.groq = GroqClient()

    def close(self):
        """Cleanup resources."""
        self.query_engine.close()

    def recommend_movies(self, user_query: str, limit: int = 5) -> str:
        """
        Generate movie recommendations based on user query.

        Args:
            user_query: Natural language query (e.g., "action movies with positive sentiment")
            limit: Number of recommendations to return

        Returns:
            Formatted recommendation string with Groq synthesis
        """
        # Parse query to filter movies
        criteria = self.query_engine.parse_natural_query(user_query)
        filtered = self.query_engine.search_by_criteria(**criteria)

        if filtered.empty:
            return f"❌ No movies found matching: {user_query}"

        # Get top movies by effectiveness score
        top_movies = self.query_engine.get_top_movies(filtered, limit=limit)

        # Prepare movie list for Groq
        movie_list = self._format_movies_for_groq(top_movies)

        # Call Groq to synthesize recommendations
        response = self._call_groq_for_recommendations(user_query, movie_list)

        return response

    def predict_movie_success(self, title: str, budget: float, genre: str) -> str:
        """
        Predict success of a hypothetical movie.

        Args:
            title: Movie title
            budget: Budget in USD
            genre: Primary genre

        Returns:
            Success prediction with reasoning
        """
        # Find similar movies for reference
        criteria = {"genres": [genre], "budget_tier": self._get_budget_tier(budget)}
        similar_movies = self.query_engine.search_by_criteria(**criteria)

        if similar_movies.empty:
            similar_movies = self.query_engine.movies_df[
                self.query_engine.movies_df["budget_tier"] == self._get_budget_tier(budget)
            ]

        top_similar = self.query_engine.get_top_movies(similar_movies, limit=5)
        movie_list = self._format_movies_for_groq(top_similar)

        response = self._call_groq_for_prediction(title, budget, genre, movie_list)

        return response

    def analyze_movies(self, titles: List[str]) -> str:
        """
        Generate comparative analysis of multiple movies.

        Args:
            titles: List of movie titles to compare

        Returns:
            Comparative analysis from Groq
        """
        # Find movies by title
        movies_to_compare = []
        for title in titles:
            movie = self.query_engine.movies_df[
                self.query_engine.movies_df["title"].str.contains(title, case=False, na=False)
            ]
            if not movie.empty:
                movies_to_compare.append(movie.iloc[0])

        if not movies_to_compare:
            return f"❌ Could not find movies: {', '.join(titles)}"

        movies_df_compare = pd.DataFrame(movies_to_compare)
        movie_list = self._format_movies_for_groq(movies_df_compare)

        response = self._call_groq_for_analysis(titles, movie_list)

        return response

    def generate_summary(self, user_preferences: dict) -> str:
        """
        Generate user preference summary based on filters.

        Args:
            user_preferences: Dict with preference criteria

        Returns:
            Preference summary from Groq
        """
        # Filter movies based on preferences
        filtered = self.query_engine.search_by_criteria(**user_preferences)

        if filtered.empty:
            return "No movies match your preferences."

        # Get top 10 movies
        top_movies = self.query_engine.get_top_movies(filtered, limit=10)

        # Build preference prompt for Groq
        genres = user_preferences.get("genres", [])
        sentiment = user_preferences.get("sentiment", "any")
        budget_tier = user_preferences.get("budget_tier", "any")

        prompt = f"""Based on a user's movie preferences:
- Preferred Genres: {', '.join(genres) if genres else 'any'}
- Preferred Sentiment: {sentiment}
- Preferred Budget Tier: {budget_tier}

Here are the top {len(top_movies)} matching movies from our database:
{self._format_movies_for_groq(top_movies)}

Create a brief summary (3-4 sentences) of this user's movie taste and what movies best align with their preferences."""

        response = self.groq.client.chat.completions.create(
            model=self.groq.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=300,
        )

        return response.choices[0].message.content.strip()

    @staticmethod
    def _get_budget_tier(budget: float) -> str:
        """Determine budget tier from amount."""
        if budget < 5_000_000:
            return "low"
        elif budget < 100_000_000:
            return "medium"
        else:
            return "high"

    @staticmethod
    def _format_movies_for_groq(movies_df: pd.DataFrame) -> str:
        """Format movies DataFrame as text for Groq."""
        movies_text = "\nMovies:\n"
        for idx, movie in movies_df.iterrows():
            movies_text += f"\n{idx + 1}. {movie['title']} ({movie['releaseDate'][:4]})\n"
            movies_text += f"   Sentiment: {movie['sentiment']}\n"
            movies_text += f"   Budget: ${movie['budget']:,.0f}, Revenue: ${movie['revenue']:,.0f}\n"
            movies_text += f"   Effectiveness Score: {movie['effectiveness_score']}/10\n"
            movies_text += f"   Target Audience: {movie['target_audience']}\n"

        return movies_text

    def _call_groq_for_recommendations(self, user_query: str, movie_list: str) -> str:
        """Call Groq to synthesize recommendations."""
        prompt = f"""A user requested: "{user_query}"

Based on our curated database of enriched movies, here are the best matches:
{movie_list}

Provide 3-4 sentences explaining why these movies match the user's request. Mention:
1. How they align with the user's criteria
2. What makes them stand out
3. Why they're good picks for this user

Be friendly and insightful."""

        response = self.groq.client.chat.completions.create(
            model=self.groq.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=400,
        )

        return response.choices[0].message.content.strip()

    def _call_groq_for_prediction(self, title: str, budget: float, genre: str, similar_movies: str) -> str:
        """Call Groq to predict success of hypothetical movie."""
        prompt = f"""Predict the success potential of this hypothetical movie:

Title: {title}
Genre: {genre}
Budget: ${budget:,.0f}

For reference, here are actual {genre} movies with similar budgets from our database:
{similar_movies}

Based on these comparable movies and analysis patterns in the data, provide your prediction:
1. Success likelihood (high/medium/low)
2. Estimated effectiveness score (1-10)
3. Key factors that could affect success
4. Similar movie it most resembles

Be analytical and reference the comparable movies in your reasoning."""

        response = self.groq.client.chat.completions.create(
            model=self.groq.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=400,
        )

        return response.choices[0].message.content.strip()

    def _call_groq_for_analysis(self, movie_titles: List[str], movie_list: str) -> str:
        """Call Groq to generate comparative analysis."""
        prompt = f"""Compare and analyze these {len(movie_titles)} movies:
{movie_list}

Provide a comprehensive comparative analysis covering:
1. Key similarities and differences
2. Which has the highest production effectiveness
3. Their target audience differences
4. Overall assessment of which is most compelling and why

Be detailed and reference specific data points from the movies listed above."""

        response = self.groq.client.chat.completions.create(
            model=self.groq.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500,
        )

        return response.choices[0].message.content.strip()
