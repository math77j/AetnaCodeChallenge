"""
Movie enrichment pipeline orchestration.
Selects sample movies, calls Groq for enrichment, and stores results.
"""

import sys
from typing import List, Tuple
from src.aetnacodechallenge.groq_client import GroqClient
from src.aetnacodechallenge.db_utils import MovieDatabase


class EnrichmentPipeline:
    """Orchestrates the end-to-end enrichment process."""

    def __init__(self):
        """Initialize pipeline with Groq client and database."""
        self.groq = GroqClient()
        self.db = MovieDatabase()
        self.db.connect()

    def __del__(self):
        """Cleanup database connection."""
        self.db.close()

    def run(self, num_movies: int = 100, test_mode: bool = False):
        """
        Run the enrichment pipeline.

        Args:
            num_movies: Number of movies to enrich
            test_mode: If True, only enrich first 10 movies
        """
        print("=" * 80)
        print("🎬 MOVIE ENRICHMENT PIPELINE")
        print("=" * 80)

        # Step 1: Create enriched table
        print("\n📊 Creating database schema...")
        self.db.create_enriched_table()

        # Step 2: Get sample movies
        limit = 10 if test_mode else num_movies
        print(f"\n📖 Fetching {limit} sample movies...")
        movies = self.db.get_sample_movies(limit=limit)
        print(f"✅ Loaded {len(movies)} movies")

        if not movies:
            print("❌ No movies found with valid budget and revenue!")
            return

        # Step 3: Enrich each movie
        print(f"\n🚀 Starting enrichment (Groq API calls)...\n")
        enriched_data: List[Tuple] = []
        successful = 0
        failed = 0

        for idx, movie in enumerate(movies, 1):
            print(f"[{idx}/{len(movies)}] Enriching '{movie['title']}'...")

            # Get average rating
            avg_rating = self.db.get_movie_avg_rating(movie["movieId"])

            # Prepare movie data for LLM
            movie_input = {
                "title": movie["title"],
                "genres": movie["genres"],
                "budget": movie["budget"],
                "revenue": movie["revenue"],
                "overview": movie["overview"] or "No overview available",
                "avg_rating": avg_rating,
            }

            # Call Groq to enrich
            enrichment = self.groq.enrich_movie(movie_input)

            if enrichment:
                enriched_data.append((
                    movie["movieId"],
                    enrichment["sentiment"],
                    enrichment["budget_tier"],
                    enrichment["revenue_tier"],
                    enrichment["effectiveness_score"],
                    enrichment["target_audience"],
                ))
                print(f"  ✅ Success - Sentiment: {enrichment['sentiment']}, Score: {enrichment['effectiveness_score']}/10")
                successful += 1
            else:
                print(f"  ❌ Failed after retries")
                failed += 1

        # Step 4: Store enriched data
        print(f"\n💾 Storing {len(enriched_data)} enriched movies in database...")
        rows_inserted = self.db.bulk_insert_enriched(enriched_data)
        print(f"✅ Inserted {rows_inserted} rows")

        # Step 5: Summary
        print("\n" + "=" * 80)
        print("📈 ENRICHMENT SUMMARY")
        print("=" * 80)
        print(f"Total processed: {len(movies)}")
        print(f"Successful: {successful} ({100*successful/len(movies):.1f}%)")
        print(f"Failed: {failed}")
        total_enriched = self.db.get_enriched_count()
        print(f"Total enriched in database: {total_enriched}")
        print("=" * 80)

        # Step 6: Sample output
        if total_enriched > 0:
            print("\n📸 Sample enriched movies:")
            sample_df = self.db.get_enriched_movies(limit=5)
            print(sample_df[["title", "sentiment", "effectiveness_score", "target_audience"]].to_string(index=False))

        return successful, failed


def main():
    """Main entry point."""
    try:
        # Check for test mode flag
        test_mode = "--test" in sys.argv or "-t" in sys.argv
        num_movies = 10 if test_mode else 100

        pipeline = EnrichmentPipeline()
        pipeline.run(num_movies=num_movies, test_mode=test_mode)

    except KeyboardInterrupt:
        print("\n\n❌ Enrichment cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
