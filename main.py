"""
Main CLI interface for the Movie System.
Integrates enrichment pipeline and query engine for end-to-end movie intelligence.
"""

import sys
from src.aetnacodechallenge.movie_recommender import MovieRecommender
from src.aetnacodechallenge.query_engine import QueryEngine


def print_banner():
    """Print welcome banner."""
    print("\n" + "=" * 80)
    print("🎬 MOVIE INTELLIGENCE SYSTEM")
    print("=" * 80)
    print("\nPowered by Groq LLM & Movie Enrichment Database")
    print("Explore 100+ curated movies with AI-driven insights\n")


def print_menu():
    """Print command menu."""
    print("""
Available Commands:
  1. recommend <query>        - Get movie recommendations (e.g., "action movies with high revenue")
  2. predict <title> <budget> <genre> - Predict success of a movie
  3. analyze <title1> <title2> ... - Compare multiple movies
  4. preferences <filters>    - Get summary based on your preferences
  5. search <criteria>        - Search movies by filters
  6. stats                    - Show database statistics
  7. help                     - Show this menu
  8. exit                     - Exit the program

Examples:
  recommend action movies with positive sentiment
  predict "Avatar 2" 250000000 "Science Fiction"
  analyze "Star Wars" "Finding Nemo" "Forrest Gump"
  preferences sentiment:positive genres:Drama budget_tier:medium
  search budget_tier:high effectiveness_score_min:8
  stats
""")


def parse_command(user_input: str) -> tuple:
    """Parse user command and extract action and arguments."""
    parts = user_input.strip().split(maxsplit=1)
    if not parts:
        return None, None

    action = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""
    return action, args


def main():
    """Main CLI loop."""
    print_banner()
    print_menu()

    recommender = MovieRecommender()
    query_engine = QueryEngine()

    try:
        while True:
            print("\n" + "-" * 80)
            user_input = input("🎮 Enter command (or 'help' for menu): ").strip()

            if not user_input:
                continue

            action, args = parse_command(user_input)

            # RECOMMEND
            if action == "recommend":
                if not args:
                    print("❌ Usage: recommend <query>\nExample: recommend action movies with positive sentiment")
                    continue

                print(f"\n🔍 Searching for: {args}")
                print("⏳ Generating recommendations...\n")
                recommendations = recommender.recommend_movies(args, limit=5)
                print(recommendations)

            # PREDICT
            elif action == "predict":
                if not args:
                    print("❌ Usage: predict <title> <budget> <genre>")
                    print("Example: predict 'Avatar 3' 250000000 'Science Fiction'")
                    continue

                # Parse: "Title" Budget Genre
                try:
                    # Find quoted title
                    if '"' in args:
                        start_quote = args.find('"')
                        end_quote = args.find('"', start_quote + 1)
                        title = args[start_quote + 1:end_quote]
                        remaining = args[end_quote + 1:].strip().split()
                        budget = int(remaining[0])
                        genre = " ".join(remaining[1:])
                    else:
                        print("❌ Title must be in quotes. Example: predict \"Avatar 3\" 250000000 'Science Fiction'")
                        continue

                    print(f"\n📊 Analyzing '{title}'...")
                    print("⏳ Getting similar movies and generating prediction...\n")
                    prediction = recommender.predict_movie_success(title, budget, genre)
                    print(prediction)

                except Exception as e:
                    print(f"❌ Parse error: {e}")
                    print("Usage: predict \"Title\" Budget Genre")

            # ANALYZE
            elif action == "analyze":
                if not args:
                    print("❌ Usage: analyze <title1> <title2> ...")
                    print("Example: analyze 'Star Wars' 'Finding Nemo'")
                    continue

                # Extract titles in quotes
                titles = []
                text = args
                while '"' in text:
                    start = text.find('"')
                    end = text.find('"', start + 1)
                    if start != -1 and end != -1:
                        titles.append(text[start + 1:end])
                        text = text[end + 1:]
                    else:
                        break

                if not titles:
                    print("❌ Titles must be in quotes. Example: analyze \"Star Wars\" \"Finding Nemo\"")
                    continue

                print(f"\n📊 Comparing {len(titles)} movies...")
                print("⏳ Generating comparative analysis...\n")
                analysis = recommender.analyze_movies(titles)
                print(analysis)

            # PREFERENCES
            elif action == "preferences":
                if not args:
                    print("❌ Usage: preferences <filters>")
                    print("Example: preferences sentiment:positive genres:Drama budget_tier:medium")
                    continue

                try:
                    criteria = {}
                    for pair in args.split():
                        key, value = pair.split(":")
                        if key == "genres":
                            criteria["genres"] = [value]
                        elif key in ["sentiment", "budget_tier", "revenue_tier"]:
                            criteria[key] = value
                        elif key == "effectiveness_score_min":
                            criteria[key] = int(value)

                    print(f"\n👤 Analyzing preferences...")
                    print("⏳ Generating preference summary...\n")
                    summary = recommender.generate_summary(criteria)
                    print(summary)

                except Exception as e:
                    print(f"❌ Parse error: {e}")

            # SEARCH
            elif action == "search":
                if not args:
                    print("❌ Usage: search <criteria>")
                    print("Example: search budget_tier:high effectiveness_score_min:8")
                    continue

                try:
                    criteria = {}
                    for pair in args.split():
                        if ":" in pair:
                            key, value = pair.split(":", 1)
                            if key == "genres":
                                criteria["genres"] = [value]
                            elif key in ["sentiment", "budget_tier", "revenue_tier"]:
                                criteria[key] = value
                            elif key == "effectiveness_score_min":
                                criteria[key] = int(value)
                            elif key == "effectiveness_score_max":
                                criteria[key] = int(value)

                    results = query_engine.search_by_criteria(**criteria)
                    print(f"\n📊 Found {len(results)} movies:\n")
                    for idx, movie in results.head(10).iterrows():
                        print(query_engine.format_movie_for_display(movie))

                except Exception as e:
                    print(f"❌ Error: {e}")

            # STATS
            elif action == "stats":
                stats = query_engine.get_stats()
                print(f"\n📈 DATABASE STATISTICS")
                print("=" * 80)
                print(f"Total enriched movies: {stats['total_movies']}")
                print(f"Average effectiveness score: {stats['avg_effectiveness_score']:.2f}/10")
                print(f"\nSentiment Distribution:")
                for sentiment, count in stats['sentiment_distribution'].items():
                    print(f"  {sentiment}: {count}")
                print(f"\nBudget Tiers:")
                for tier, count in stats['budget_tiers'].items():
                    print(f"  {tier}: {count}")
                print(f"\nRevenue Tiers:")
                for tier, count in stats['revenue_tiers'].items():
                    print(f"  {tier}: {count}")

            # HELP
            elif action == "help":
                print_menu()

            # EXIT
            elif action == "exit":
                print("\n👋 Thanks for using Movie Intelligence System!")
                break

            else:
                print(f"❌ Unknown command: {action}")
                print("Type 'help' to see available commands")

    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        recommender.close()
        query_engine.close()


if __name__ == "__main__":
    main()
