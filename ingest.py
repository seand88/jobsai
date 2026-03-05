import json
import os
from elasticsearch import Elasticsearch
from dotenv import load_dotenv
from agent import classify_job, JobType

load_dotenv()

# Initialize Elasticsearch Client
es_url = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
es = Elasticsearch(es_url)

INDEX_NAME = "remote-jobs"

def setup_index():
    """Create the Elasticsearch index if it doesn't exist."""
    if not es.indices.exists(index=INDEX_NAME):
        es.indices.create(
            index=INDEX_NAME,
            mappings={
                "properties": {
                    "id": {"type": "keyword"},
                    "title": {"type": "text"},
                    "company": {"type": "keyword"},
                    "description": {"type": "text"},
                    "classification": {"type": "keyword"},
                    "confidence_score": {"type": "float"},
                    "reasoning": {"type": "text"}
                }
            }
        )
        print(f"Created index: {INDEX_NAME}")
    else:
        print(f"Index {INDEX_NAME} already exists.")

def ingest_data(file_path: str):
    """Read jobs from JSON, classify them, and index remote ones."""
    with open(file_path, "r") as f:
        jobs = json.load(f)

    for job in jobs:
        print(f"Analyzing job: {job['title']} at {job['company']}...")
        
        try:
            classification = classify_job(job['title'], job['description'])
            print(f"  -> Result: {classification.job_type.value} (Confidence: {classification.confidence_score})")
            
            # Only ingest if it's strictly a remote job
            if classification.job_type == JobType.REMOTE:
                doc = {
                    **job,
                    "classification": classification.job_type.value,
                    "confidence_score": classification.confidence_score,
                    "reasoning": classification.reasoning
                }
                es.index(index=INDEX_NAME, id=job["id"], document=doc)
                print(f"  -> Successfully indexed {job['id']} into {INDEX_NAME}.")
            else:
                print(f"  -> Skipped {job['id']} (Not strictly remote).")
        except Exception as e:
            print(f"  -> Error analyzing job {job['id']}: {e}")

if __name__ == "__main__":
    setup_index()
    ingest_data("jobs.json")
