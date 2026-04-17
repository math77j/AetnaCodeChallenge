"""
Groq API client wrapper for movie enrichment.
Handles LLM calls with structured JSON output for reliable parsing.
"""

import json
import os
import time
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GroqClient:
    """Wrapper for Groq API with error handling and retry logic."""

    def __init__(self):
        """Initialize Groq client with API key from environment."""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found in .env file. "
                "Please create .env with GROQ_API_KEY=your_key"
            )

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        self.model = "llama-3.3-70b-versatile"  # Free, Fast & balanced
        self.max_retries = 2
        self.retry_delay = 1.0

    def enrich_movie(self, movie_data: dict) -> Optional[dict]:
        """
        Enrich a single movie with 5 attributes using Groq.

        Args:
            movie_data: Dict with keys: title, genres, budget, revenue, overview, avg_rating

        Returns:
            Dict with 5 enriched attributes or None if enrichment fails.
        """
        prompt = self._build_enrichment_prompt(movie_data)

        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": self._get_system_prompt(),
                        },
                        {
                            "role": "user",
                            "content": prompt,
                        },
                    ],
                    temperature=0.3,  # Lower temp for consistency
                    max_tokens=500,
                )

                # Extract JSON from response
                content = response.choices[0].message.content.strip()

                # Try to parse JSON
                try:
                    result = json.loads(content)
                    # Validate required fields
                    required = {"sentiment", "budget_tier", "revenue_tier", "effectiveness_score", "target_audience"}
                    if required.issubset(result.keys()):
                        return result
                    else:
                        print(f"  ⚠️  Missing fields in JSON (attempt {attempt + 1})")
                        continue
                except json.JSONDecodeError:
                    # Try to extract JSON from response
                    start_idx = content.find("{")
                    end_idx = content.rfind("}") + 1
                    if start_idx != -1 and end_idx > start_idx:
                        json_str = content[start_idx:end_idx]
                        result = json.loads(json_str)
                        required = {"sentiment", "budget_tier", "revenue_tier", "effectiveness_score", "target_audience"}
                        if required.issubset(result.keys()):
                            return result

                if attempt < self.max_retries - 1:
                    print(f"  ⏳ Retrying in {self.retry_delay}s...")
                    time.sleep(self.retry_delay)

            except json.JSONDecodeError as e:
                print(f"  ❌ JSON decode error on attempt {attempt + 1}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)

            except Exception as e:
                print(f"  ❌ API error on attempt {attempt + 1}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)

        return None

    @staticmethod
    def _get_system_prompt() -> str:
        """Return system prompt for enrichment task."""
        return """You are a movie data analyst. Your task is to enrich movie data with 5 analytical attributes.

Return ONLY valid JSON (no markdown, no explanations).

JSON Schema:
{
    "sentiment": "positive or neutral or negative - analyze tone of the movie overview",
    "budget_tier": "low or medium or high - categorize budget (low: <$5M, medium: $5-100M, high: >$100M)",
    "revenue_tier": "low or medium or high - categorize revenue (low: <budget, medium: 1-3x budget, high: >3x budget)",
    "effectiveness_score": "integer 1-10 - score based on ROI, genre success patterns, and user ratings",
    "target_audience": "string - brief description of primary audience (e.g., 'action fans, young adults' or 'families')"
}"""

    @staticmethod
    def _build_enrichment_prompt(movie_data: dict) -> str:
        """Build the user prompt for a single movie."""
        return f"""Analyze and enrich this movie:

Title: {movie_data['title']}
Genres: {movie_data['genres']}
Budget: ${movie_data['budget']:,}
Revenue: ${movie_data['revenue']:,}
User Rating (average): {movie_data['avg_rating']:.1f}/5.0
Overview: {movie_data['overview'][:500]}

Return JSON with all 5 attributes."""
