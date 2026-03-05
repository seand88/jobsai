import os
import time
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Import the modular scrapers
from scrapers.wwr_rss import scrape_weworkremotely
from scrapers.remoteok import scrape_remoteok
from scrapers.hn_hiring import scrape_hn_hiring
from agent import classify_and_summarize_job, JobType

load_dotenv()

# Setup Elasticsearch
es = Elasticsearch(os.getenv("ELASTICSEARCH_URL", "http://localhost:9200"))
INDEX_NAME = "remote-jobs"

# Configuration for Rate Limiting & Budget Control
RPM_LIMIT = int(os.getenv("GEMINI_RPM_LIMIT", 5))
SECONDS_BETWEEN_REQUESTS = 60.0 / RPM_LIMIT
MAX_JOBS_PER_RUN = 20 # SAFETY SWITCH: Stop the script after this many new jobs.

def run_aggregator():
    """Main function to run all scrapers and process via AI."""
    print(f"🚀 Starting Job Aggregator (Strict Limit: {RPM_LIMIT} RPM, Max: {MAX_JOBS_PER_RUN})...")
    
    # 1. Collect jobs from all modular sources
    sources = [scrape_weworkremotely, scrape_remoteok, scrape_hn_hiring]
    all_raw_jobs = []
    
    for scraper_func in sources:
        try:
            results = scraper_func()
            all_raw_jobs.extend(results)
        except Exception as e:
            print(f"Error running scraper {scraper_func.__name__}: {e}")

    print(f"Total jobs collected: {len(all_raw_jobs)}")

    # 2. Process each job through the AI Agent
    processed_count = 0
    for job in all_raw_jobs:
        # Check safety switch
        if processed_count >= MAX_JOBS_PER_RUN:
            print(f"🛑 Safety Switch: Reached limit of {MAX_JOBS_PER_RUN} jobs. Stopping run.")
            break

        # Deduplication check
        if es.exists(index=INDEX_NAME, id=job["id"]):
            continue
            
        print(f"  🧠 Processing job {processed_count+1}/{MAX_JOBS_PER_RUN}: {job['title']}")
        
        start_time = time.time()
        try:
            result = classify_and_summarize_job(job['title'], job['description'])
            
            if result.job_type == JobType.REMOTE:
                doc = {
                    "id": job["id"],
                    "title": result.cleaned_title,
                    "company": job["company"],
                    "description": result.summary,
                    "classification": result.job_type.value,
                    "confidence_score": result.confidence_score,
                    "reasoning": result.reasoning,
                    "tags": result.tags,
                    "salary": result.salary_range,
                    "original_url": job["url"],
                    "source": job["source"],
                    "timestamp": int(time.time())
                }
                es.index(index=INDEX_NAME, id=job["id"], document=doc)
                print(f"    ✅ Indexed: {result.cleaned_title}")
            else:
                print(f"    ❌ Skipped ({result.job_type.value}).")
            
            processed_count += 1

        except Exception as e:
            print(f"    ⚠️ Error processing job: {e}")
        
        # --- STRICT RATE LIMITER (Always runs) ---
        elapsed = time.time() - start_time
        sleep_time = max(0, SECONDS_BETWEEN_REQUESTS - elapsed)
        if sleep_time > 0:
            print(f"    ⏳ Maintaining {RPM_LIMIT} RPM: sleeping {sleep_time:.2f}s...")
            time.sleep(sleep_time)


if __name__ == "__main__":
    run_aggregator()