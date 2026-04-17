"""
Unit tests for Query Engine.
Tests filtering, search, and natural language parsing.
"""

import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
from src.aetnacodechallenge.query_engine import QueryEngine


class TestQueryEngine(unittest.TestCase):
    """Test cases for QueryEngine class."""

    def setUp(self):
        """Set up test fixtures."""
        # Create mock movies DataFrame
        self.mock_movies = pd.DataFrame({
            'movieId': [1, 2, 3, 4, 5],
            'title': ['Star Wars', 'Drama Film', 'Horror Movie', 'Comedy Show', 'Action Flick'],
            'sentiment': ['positive', 'negative', 'negative', 'positive', 'neutral'],
            'budget_tier': ['low', 'medium', 'high', 'low', 'high'],
            'revenue_tier': ['high', 'low', 'low', 'high', 'high'],
            'effectiveness_score': [9, 5, 3, 8, 7],
            'genres': [
                '[{"name": "Action"}, {"name": "Adventure"}]',
                '[{"name": "Drama"}]',
                '[{"name": "Horror"}]',
                '[{"name": "Comedy"}]',
                '[{"name": "Action"}, {"name": "Thriller"}]',
            ],
            'budget': [11000000, 50000000, 20000000, 5000000, 100000000],
            'revenue': [775000000, 10000000, 5000000, 100000000, 200000000],
            'releaseDate': ['1977-05-25', '2000-01-01', '2015-10-30', '2010-06-15', '2020-03-20'],
            'runtime': [121.0, 120.0, 90.0, 95.0, 130.0],
            'overview': [
                'Princess Leia is captured...',
                'A dark drama about life...',
                'A horror movie with scares...',
                'A funny comedy...',
                'An action-packed adventure...',
            ],
        })

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_queryengine_loads_movies(self, mock_db_class):
        """Test that QueryEngine loads movies on initialization."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()

        assert engine.movies_df is not None
        assert len(engine.movies_df) == 5
        mock_db.connect.assert_called_once()

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_sentiment_filter(self, mock_db_class):
        """Test filtering by sentiment."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        positive = engine.search_by_criteria(sentiment='positive')

        assert len(positive) == 2
        assert all(positive['sentiment'] == 'positive')

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_budget_tier_filter(self, mock_db_class):
        """Test filtering by budget tier."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        high_budget = engine.search_by_criteria(budget_tier='high')

        assert len(high_budget) == 2
        assert all(high_budget['budget_tier'] == 'high')

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_revenue_tier_filter(self, mock_db_class):
        """Test filtering by revenue tier."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        high_revenue = engine.search_by_criteria(revenue_tier='high')

        assert len(high_revenue) == 3

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_effectiveness_score_range(self, mock_db_class):
        """Test filtering by effectiveness score range."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        # Filter for scores >= 7: Star Wars (9), Action Movie (8), Comedy (7)
        high_score = engine.search_by_criteria(effectiveness_score_min=7, effectiveness_score_max=10)

        assert len(high_score) == 3
        assert all(high_score['effectiveness_score'] >= 7)

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_multiple_filters_combined(self, mock_db_class):
        """Test combining multiple filters."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        results = engine.search_by_criteria(
            sentiment='positive',
            revenue_tier='high'
        )

        assert len(results) == 2
        assert all(results['sentiment'] == 'positive')
        assert all(results['revenue_tier'] == 'high')

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_parse_natural_query_action_movies(self, mock_db_class):
        """Test parsing natural language query for action movies."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        criteria = engine.parse_natural_query("action movies with positive sentiment")

        assert 'genres' in criteria
        assert 'Action' in criteria['genres']
        assert criteria['sentiment'] == 'positive'

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_parse_natural_query_drama_high_budget(self, mock_db_class):
        """Test parsing natural language query for drama high budget."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        criteria = engine.parse_natural_query("high budget drama films")

        assert 'genres' in criteria
        assert 'Drama' in criteria['genres']
        assert criteria['budget_tier'] == 'high'

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_parse_natural_query_indie_films(self, mock_db_class):
        """Test parsing natural language query for indie films."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        criteria = engine.parse_natural_query("low budget indie films with positive sentiment")

        assert criteria['budget_tier'] == 'low'
        assert criteria['sentiment'] == 'positive'

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_top_movies_sorting(self, mock_db_class):
        """Test that top_movies returns sorted by effectiveness score."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        top_3 = engine.get_top_movies(self.mock_movies, limit=3)

        assert len(top_3) == 3
        assert top_3.iloc[0]['effectiveness_score'] == 9  # Star Wars highest

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_get_stats(self, mock_db_class):
        """Test getting database statistics."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        stats = engine.get_stats()

        assert stats['total_movies'] == 5
        assert 'sentiment_distribution' in stats
        assert 'budget_tiers' in stats
        assert 'revenue_tiers' in stats

    @patch('src.aetnacodechallenge.query_engine.MovieDatabase')
    def test_empty_search_returns_empty_dataframe(self, mock_db_class):
        """Test that search with no matches returns empty DataFrame."""
        mock_db = MagicMock()
        mock_db_class.return_value = mock_db
        mock_db.get_enriched_movies.return_value = self.mock_movies

        engine = QueryEngine()
        results = engine.search_by_criteria(sentiment='middle')  # No such sentiment

        assert len(results) == 0
        assert isinstance(results, pd.DataFrame)


if __name__ == '__main__':
    unittest.main()
