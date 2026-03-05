import os
from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="JobsAI Search API")
templates = Jinja2Templates(directory="templates")

# Initialize Elasticsearch Client
es_url = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
es = Elasticsearch(es_url)
INDEX_NAME = "remote-jobs"

@app.get("/", response_class=HTMLResponse)
async def read_index(request: Request):
    """Serve the main search UI."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/search")
async def search_jobs(q: str = Query("", description="Search query string")):
    """API endpoint to search for remote jobs in Elasticsearch."""
    try:
        if not q:
            # If no query, return the latest 10 jobs
            search_query = {"query": {"match_all": {}}}
            size = 10
        else:
            search_query = {
                "query": {
                    "multi_match": {
                        "query": q,
                        "fields": ["title", "description"]
                    }
                }
            }
            size = 50
        
        response = es.search(index=INDEX_NAME, **search_query, size=size)
        hits = response["hits"]["hits"]
        
        results = []
        for hit in hits:
            source = hit["_source"]
            results.append({
                "id": source.get("id"),
                "title": source.get("title"),
                "company": source.get("company"),
                "description": source.get("description"),
                "confidence_score": source.get("confidence_score"),
                "reasoning": source.get("reasoning"),
                "tags": source.get("tags", []),
                "salary": source.get("salary", "Not specified"),
                "source": source.get("source", "Unknown"),
                "url": source.get("original_url") or source.get("url")
            })
            
        return {"results": results}
    except Exception as e:
        return {"error": str(e), "results": []}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
