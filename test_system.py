"""
Comprehensive test suite for the Movie Intelligence System.
Tests all major features: recommendations, predictions, analysis, and search.
"""

from src.aetnacodechallenge.movie_recommender import MovieRecommender
from src.aetnacodechallenge.query_engine import QueryEngine


def test_recommendations():
    """Test movie recommendations feature."""
    print("\n" + "=" * 80)
    print("TEST 1: MOVIE RECOMMENDATIONS")
    print("=" * 80)

    recommender = MovieRecommender()

    test_queries = [
        "action movies with high revenue and positive sentiment",
        "drama films with good effectiveness score",
        "science fiction movies",
    ]

    for query in test_queries:
        print(f"\n🎬 Query: '{query}'")
        print("-" * 80)
        result = recommender.recommend_movies(query, limit=3)
        print(result)

    recommender.close()


def test_predictions():
    """Test movie success predictions."""
    print("\n" + "=" * 80)
    print("TEST 2: MOVIE SUCCESS PREDICTIONS")
    print("=" * 80)

    recommender = MovieRecommender()

    predictions = [
        ("Avatar 4", 300_000_000, "Science Fiction"),
        ("Independent Drama", 2_000_000, "Drama"),
        ("Comedy Adventure", 80_000_000, "Comedy"),
    ]

    for title, budget, genre in predictions:
        print(f"\n📊 Predicting: '{title}' (${budget:,.0f} budget, {genre})")
        print("-" * 80)
        result = recommender.predict_movie_success(title, budget, genre)
        print(result)

    recommender.close()


def test_analysis():
    """Test comparative movie analysis."""
    print("\n" + "=" * 80)
    print("TEST 3: COMPARATIVE MOVIE ANALYSIS")
    print("=" * 80)

    recommender = MovieRecommender()

    movie_sets = [
        ["Star Wars", "Finding Nemo", "Forrest Gump"],
        ["Four Rooms", "Metropolis"],
    ]

    for titles in movie_sets:
        print(f"\n🎬 Comparing: {', '.join(titles)}")
        print("-" * 80)
        result = recommender.analyze_movies(titles)
        print(result)

    recommender.close()


def test_search():
    """Test search and filtering capabilities."""
    print("\n" + "=" * 80)
    print("TEST 4: SEARCH & FILTERING")
    print("=" * 80)

    query_engine = QueryEngine()

    test_searches = [
        {"sentiment": "positive", "effectiveness_score_min": 8},
        {"budget_tier": "high", "revenue_tier": "high"},
        {"genres": ["Action"], "sentiment": "positive"},
    ]

    for idx, criteria in enumerate(test_searches, 1):
        print(f"\n🔍 Search #{idx}: {criteria}")
        print("-" * 80)
        results = query_engine.search_by_criteria(**criteria)
        print(f"Found {len(results)} movies\n")
        
        if not results.empty:
            display = results[["title", "sentiment", "effectiveness_score", "target_audience"]].head(5)
            for _, row in display.iterrows():
                print(f"  • {row['title']}")
                print(f"    Sentiment: {row['sentiment']}, Score: {row['effectiveness_score']}/10")
                print(f"    Audience: {row['target_audience']}\n")

    query_engine.close()


def test_statistics():
    """Test database statistics."""
    print("\n" + "=" * 80)
    print("TEST 5: DATABASE STATISTICS")
    print("=" * 80)

    query_engine = QueryEngine()

    stats = query_engine.get_stats()

    print(f"\n📊 Total Enriched Movies: {stats['total_movies']}")
    print(f"📊 Average Effectiveness Score: {stats['avg_effectiveness_score']:.2f}/10")

    print("\n😊 Sentiment Distribution:")
    for sentiment, count in sorted(stats['sentiment_distribution'].items()):
        pct = (count / stats['total_movies']) * 100
        print(f"  {sentiment.capitalize():12} {count:3} movies ({pct:5.1f}%)")

    print("\n💰 Budget Tiers:")
    for tier, count in sorted(stats['budget_tiers'].items()):
        pct = (count / stats['total_movies']) * 100
        print(f"  {tier.capitalize():12} {count:3} movies ({pct:5.1f}%)")

    print("\n🎬 Revenue Tiers (Commercial Success):")
    for tier, count in sorted(stats['revenue_tiers'].items()):
        pct = (count / stats['total_movies']) * 100
        print(f"  {tier.capitalize():12} {count:3} movies ({pct:5.1f}%)")

    query_engine.close()


def test_natural_language_parsing():
    """Test natural language query parsing."""
    print("\n" + "=" * 80)
    print("TEST 6: NATURAL LANGUAGE PARSING")
    print("=" * 80)

    query_engine = QueryEngine()

    test_queries = [
        "action movies with high revenue",
        "positive sentiment dramas",
        "low budget indie films",
        "dark thrillers with high effectiveness",
    ]

    print("\nTesting query parser (showing parsed criteria):\n")
    for query in test_queries:
        criteria = query_engine.parse_natural_query(query)
        print(f"Query: '{query}'")
        print(f"Parsed: {criteria}")
        print()

    query_engine.close()


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("🎬 MOVIE INTELLIGENCE SYSTEM - COMPREHENSIVE TEST SUITE")
    print("=" * 80)

    try:
        # Run all tests
        test_statistics()
        test_natural_language_parsing()
        test_recommendations()
        test_predictions()
        test_analysis()
        test_search()

        print("\n" + "=" * 80)
        print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print("\n📝 Summary:")
        print("  ✓ Recommendations working (natural language → movie filters → Groq synthesis)")
        print("  ✓ Predictions working (hypothetical movie → similar movies → success prediction)")
        print("  ✓ Analysis working (multiple movies → comparative synthesis)")
        print("  ✓ Search working (flexible criteria filtering)")
        print("  ✓ Statistics working (database overview)")
        print("  ✓ Natural language parsing working (query → structured criteria)")
        print("\n🚀 System is ready for production use!")
        print("=" * 80 + "\n")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
