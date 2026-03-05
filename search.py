import argparse
import os
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()

es_url = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
es = Elasticsearch(es_url)
INDEX_NAME = "remote-jobs"

def search_jobs(query: str):
    """Search for jobs in Elasticsearch by keyword."""
    if not es.indices.exists(index=INDEX_NAME):
        print(f"Error: Index '{INDEX_NAME}' does not exist. Run ingest.py first.")
        return

    # Basic match query against title and description
    search_query = {
        "query": {
            "multi_match": {
                "query": query,
                "fields": ["title", "description"]
            }
        }
    }

    response = es.search(index=INDEX_NAME, body=search_query)
    hits = response["hits"]["hits"]

    print(f"\n--- Found {len(hits)} matching remote jobs ---\n")
    for hit in hits:
        source = hit["_source"]
        print(f"[{source.get('id', 'N/A')}] {source.get('title', 'N/A')} at {source.get('company', 'N/A')}")
        print(f"Confidence: {source.get('confidence_score', 'N/A')}")
        print(f"Reasoning: {source.get('reasoning', 'N/A')}")
        print("-" * 40)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search remote jobs.")
    parser.add_argument("query", type=str, help="Keyword to search (e.g., 'Python' or 'Frontend')")
    args = parser.parse_args()
    
    search_jobs(args.query)
