"""
Verification script to check enriched movie data quality.
"""

import sys
from pathlib import Path

# Add project root to path so imports work from utils/ folder
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from src.aetnacodechallenge.db_utils import MovieDatabase

def verify_enrichment():
    """Check enriched data quality and show statistics."""
    print("\n" + "=" * 80)
    print("📊 ENRICHMENT VERIFICATION")
    print("=" * 80 + "\n")
    
    db = MovieDatabase()
    db.connect()
    
    # Get enriched count
    count = db.get_enriched_count()
    print(f"✅ Total enriched movies: {count}")
    
    # Get enriched data
    df = db.get_enriched_movies()
    
    if df.empty:
        print("❌ No enriched data found!")
        return
    
    print(f"\n📈 Enrichment Statistics:")
    print(f"  Sentiment Distribution:")
    print(df['sentiment'].value_counts().to_string(name='Count').split('\n'))
    
    print(f"\n  Effectiveness Score Distribution:")
    print(f"    Min: {df['effectiveness_score'].min()}")
    print(f"    Max: {df['effectiveness_score'].max()}")
    print(f"    Mean: {df['effectiveness_score'].mean():.2f}")
    
    print(f"\n  Budget Tier Distribution:")
    print(df['budget_tier'].value_counts().to_string(name='Count'))
    
    print(f"\n  Revenue Tier Distribution:")
    print(df['revenue_tier'].value_counts().to_string(name='Count'))
    
    # Show samples
    print(f"\n📸 Sample Enriched Movies:")
    print("=" * 80)
    samples = df[['title', 'sentiment', 'budget_tier', 'effectiveness_score', 'target_audience']].head(10)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_colwidth', None)
    pd.set_option('display.width', None)
    print(samples.to_string(index=False))
    
    print("\n" + "=" * 80)
    db.close()

if __name__ == "__main__":
    verify_enrichment()
