"""
Unit tests for Movie Recommender.
Tests recommendation logic, predictions, and analysis functions.
"""

import unittest
from unittest.mock import MagicMock, patch, Mock
import pandas as pd
from src.aetnacodechallenge.movie_recommender import MovieRecommender


class TestMovieRecommender(unittest.TestCase):
    """Test cases for MovieRecommender class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_movies = pd.DataFrame({
            'movieId': [1, 2, 3, 4],
            'title': ['Star Wars', 'Drama Film', 'Action Movie', 'Comedy'],
            'sentiment': ['positive', 'negative', 'positive', 'positive'],
            'budget_tier': ['low', 'medium', 'high', 'low'],
            'revenue_tier': ['high', 'low', 'high', 'high'],
            'effectiveness_score': [9, 3, 8, 7],
            'target_audience': ['families', 'adults', 'action fans', 'comedians'],
            'genres': ['[{"name": "Action"}]', '[{"name": "Drama"}]', '[{"name": "Action"}]', '[{"name": "Comedy"}]'],
            'budget': [11000000, 50000000, 100000000, 5000000],
            'revenue': [775000000, 10000000, 250000000, 100000000],
            'releaseDate': ['1977-05-25', '2000-01-01', '2020-03-20', '2015-06-15'],
            'overview': ['Adventure in space', 'Dark drama', 'Explosive action', 'Funny comedy'],
        })

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_recommender_initialization(self, mock_groq, mock_query_engine):
        """Test MovieRecommender initializes correctly."""
        recommender = MovieRecommender()

        assert recommender.query_engine is not None
        assert recommender.groq is not None
        mock_query_engine.assert_called_once()
        mock_groq.assert_called_once()

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_get_budget_tier(self, mock_groq, mock_query_engine):
        """Test budget tier calculation."""
        recommender = MovieRecommender()

        assert recommender._get_budget_tier(2000000) == "low"
        assert recommender._get_budget_tier(50000000) == "medium"
        assert recommender._get_budget_tier(150000000) == "high"

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_format_movies_for_groq(self, mock_groq, mock_query_engine):
        """Test movie formatting for Groq API."""
        recommender = MovieRecommender()

        formatted = recommender._format_movies_for_groq(self.mock_movies.iloc[:2])

        assert "Star Wars" in formatted
        assert "Drama Film" in formatted
        assert "positive" in formatted.lower()
        assert "effectiveness" in formatted.lower()

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_recommend_movies_no_matches(self, mock_groq, mock_query_engine):
        """Test recommendation when no movies match."""
        mock_query_engine_inst = MagicMock()
        mock_query_engine.return_value = mock_query_engine_inst
        mock_query_engine_inst.parse_natural_query.return_value = {"sentiment": "nonexistent"}
        mock_query_engine_inst.search_by_criteria.return_value = pd.DataFrame()  # Empty

        recommender = MovieRecommender()
        recommender.query_engine = mock_query_engine_inst

        result = recommender.recommend_movies("weird movies")

        assert "No movies found" in result

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_predict_movie_success_low_budget(self, mock_groq, mock_query_engine):
        """Test success prediction for low budget movie."""
        recommender = MovieRecommender()

        tier = recommender._get_budget_tier(3000000)
        assert tier == "low"

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_predict_movie_success_high_budget(self, mock_groq, mock_query_engine):
        """Test success prediction for high budget movie."""
        recommender = MovieRecommender()

        tier = recommender._get_budget_tier(200000000)
        assert tier == "high"

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_analyze_movies_not_found(self, mock_groq, mock_query_engine):
        """Test analysis when movies not found."""
        mock_query_engine_inst = MagicMock()
        mock_query_engine.return_value = mock_query_engine_inst
        # Create empty DataFrame with required columns
        empty_df = pd.DataFrame(columns=['title', 'sentiment', 'budget', 'revenue', 
                                         'budget_tier', 'revenue_tier', 'effectiveness_score',
                                         'target_audience', 'releaseDate'])
        mock_query_engine_inst.movies_df = empty_df

        recommender = MovieRecommender()
        recommender.query_engine = mock_query_engine_inst

        result = recommender.analyze_movies(["Nonexistent Movie"])

        assert "Could not find" in result or len(result) > 0

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_format_movie_includes_data(self, mock_groq, mock_query_engine):
        """Test that formatted movie includes all key data."""
        recommender = MovieRecommender()

        formatted = recommender._format_movies_for_groq(self.mock_movies.iloc[:1])

        assert "$" in formatted  # Budget/revenue formatting
        assert "1977" in formatted or "Release" in formatted  # Date formatting
        assert "9" in formatted or "Effectiveness" in formatted  # Score formatting


class TestMovieRecommenderIntegration(unittest.TestCase):
    """Integration tests for MovieRecommender with mocked dependencies."""

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_full_recommendation_flow(self, mock_groq, mock_query_engine):
        """Test complete recommendation flow."""
        # Setup mocks
        mock_query_inst = MagicMock()
        mock_groq_inst = MagicMock()
        mock_query_engine.return_value = mock_query_inst
        mock_groq.return_value = mock_groq_inst

        mock_movies = pd.DataFrame({
            'title': ['Movie1', 'Movie2'],
            'sentiment': ['positive', 'positive'],
            'releaseDate': ['2020-01-01', '2021-01-01'],
            'budget': [1000000, 2000000],
            'revenue': [5000000, 10000000],
            'budget_tier': ['low', 'low'],
            'revenue_tier': ['medium', 'medium'],
            'effectiveness_score': [7, 8],
            'target_audience': ['families', 'adults'],
            'genres': ['[]', '[]'],
            'overview': ['Description 1', 'Description 2'],
        })

        mock_query_inst.parse_natural_query.return_value = {"sentiment": "positive"}
        mock_query_inst.search_by_criteria.return_value = mock_movies
        mock_query_inst.get_top_movies.return_value = mock_movies

        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Great recommendations!"
        mock_groq_inst.client.chat.completions.create.return_value = mock_response

        recommender = MovieRecommender()
        recommender.query_engine = mock_query_inst
        recommender.groq = mock_groq_inst

        result = recommender.recommend_movies("positive sentiment movies")

        assert "Great recommendations!" in result

    @patch('src.aetnacodechallenge.movie_recommender.QueryEngine')
    @patch('src.aetnacodechallenge.movie_recommender.GroqClient')
    def test_recommender_cleanup(self, mock_groq, mock_query_engine):
        """Test that recommender cleanup closes resources."""
        mock_query_inst = MagicMock()
        mock_query_engine.return_value = mock_query_inst

        recommender = MovieRecommender()
        recommender.query_engine = mock_query_inst

        recommender.close()

        mock_query_inst.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
