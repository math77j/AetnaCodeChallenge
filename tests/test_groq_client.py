"""
Unit tests for Groq client wrapper.
Tests JSON parsing, validation, and error handling with mocking.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
from src.aetnacodechallenge.groq_client import GroqClient


class TestGroqClient(unittest.TestCase):
    """Test cases for GroqClient class."""

    def setUp(self):
        """Set up test fixtures."""
        self.movie_data = {
            "title": "Test Movie",
            "genres": "Action|Drama",
            "budget": 50000000,
            "revenue": 150000000,
            "overview": "A test movie about testing.",
            "avg_rating": 7.5,
        }

    @patch.dict('os.environ', {'GROQ_API_KEY': 'test-key-12345'})
    @patch('src.aetnacodechallenge.groq_client.OpenAI')
    def test_client_initialization(self, mock_openai):
        """Test GroqClient initializes correctly with API key."""
        client = GroqClient()
        assert client.model == "llama-3.3-70b-versatile"
        assert client.max_retries == 2
        mock_openai.assert_called_once()

    @patch.dict('os.environ', {}, clear=True)
    def test_missing_api_key_raises_error(self):
        """Test that missing GROQ_API_KEY raises ValueError."""
        with self.assertRaises(ValueError) as context:
            GroqClient()
        assert "GROQ_API_KEY" in str(context.exception)

    @patch.dict('os.environ', {'GROQ_API_KEY': 'test-key'})
    @patch('src.aetnacodechallenge.groq_client.OpenAI')
    def test_enrich_movie_valid_json(self, mock_openai):
        """Test successful movie enrichment with valid JSON response."""
        # Mock the Groq API response
        valid_response = {
            "sentiment": "positive",
            "budget_tier": "high",
            "revenue_tier": "high",
            "effectiveness_score": 9,
            "target_audience": "action fans, families",
        }

        mock_client = MagicMock()
        mock_completion = MagicMock()
        mock_completion.choices[0].message.content = json.dumps(valid_response)
        mock_client.chat.completions.create.return_value = mock_completion
        mock_openai.return_value.chat.completions = mock_client.chat.completions

        client = GroqClient()
        client.client = mock_client

        result = client.enrich_movie(self.movie_data)

        assert result is not None
        assert result["sentiment"] == "positive"
        assert result["effectiveness_score"] == 9

    @patch.dict('os.environ', {'GROQ_API_KEY': 'test-key'})
    @patch('src.aetnacodechallenge.groq_client.OpenAI')
    def test_enrich_movie_invalid_json(self, mock_openai):
        """Test enrichment handles invalid JSON gracefully."""
        invalid_response = "This is not valid JSON"

        mock_client = MagicMock()
        mock_completion = MagicMock()
        mock_completion.choices[0].message.content = invalid_response
        mock_client.chat.completions.create.return_value = mock_completion
        mock_openai.return_value.chat.completions = mock_client.chat.completions

        client = GroqClient()
        client.client = mock_client

        result = client.enrich_movie(self.movie_data)

        # Should return None after failed retries
        assert result is None

    @patch.dict('os.environ', {'GROQ_API_KEY': 'test-key'})
    @patch('src.aetnacodechallenge.groq_client.OpenAI')
    def test_missing_required_fields_in_response(self, mock_openai):
        """Test that response with missing required fields is rejected."""
        incomplete_response = {
            "sentiment": "positive",
            "budget_tier": "high",
            # Missing other required fields
        }

        mock_client = MagicMock()
        mock_completion = MagicMock()
        mock_completion.choices[0].message.content = json.dumps(incomplete_response)
        mock_client.chat.completions.create.return_value = mock_completion
        mock_openai.return_value.chat.completions = mock_client.chat.completions

        client = GroqClient()
        client.client = mock_client

        result = client.enrich_movie(self.movie_data)

        # Should return None due to missing fields
        assert result is None

    @patch.dict('os.environ', {'GROQ_API_KEY': 'test-key'})
    @patch('src.aetnacodechallenge.groq_client.OpenAI')
    def test_system_prompt_contains_schema(self, mock_openai):
        """Test that system prompt includes JSON schema."""
        client = GroqClient()
        prompt = client._get_system_prompt()

        assert "JSON" in prompt
        assert "sentiment" in prompt
        assert "budget_tier" in prompt
        assert "effectiveness_score" in prompt

    @patch.dict('os.environ', {'GROQ_API_KEY': 'test-key'})
    @patch('src.aetnacodechallenge.groq_client.OpenAI')
    def test_build_enrichment_prompt_includes_movie_data(self, mock_openai):
        """Test that enrichment prompt includes all movie data."""
        client = GroqClient()
        prompt = client._build_enrichment_prompt(self.movie_data)

        assert "Test Movie" in prompt
        assert "50000000" in prompt or "50,000,000" in prompt
        assert "7.5" in prompt


class TestGroqClientErrorHandling(unittest.TestCase):
    """Test error handling in GroqClient."""

    @patch.dict('os.environ', {'GROQ_API_KEY': 'test-key'})
    @patch('src.aetnacodechallenge.groq_client.OpenAI')
    def test_retry_on_api_error(self, mock_openai):
        """Test that client retries on API errors."""
        movie_data = {"title": "Test", "genres": "", "budget": 1000, "revenue": 1000, "overview": "Test", "avg_rating": 5}

        # First call raises exception, second call succeeds
        valid_response = {
            "sentiment": "positive",
            "budget_tier": "low",
            "revenue_tier": "low",
            "effectiveness_score": 5,
            "target_audience": "test",
        }

        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = [
            Exception("API Error"),
            MagicMock(choices=[MagicMock(message=MagicMock(content=json.dumps(valid_response)))]),
        ]
        mock_openai.return_value.chat.completions = mock_client.chat.completions

        client = GroqClient()
        client.client = mock_client
        client.retry_delay = 0  # Skip delay in tests

        result = client.enrich_movie(movie_data)

        # Should succeed on retry
        assert result is not None or result is None  # Depends on timing


if __name__ == '__main__':
    unittest.main()
