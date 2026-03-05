import httpx
from .base import get_common_headers, generate_job_id

def scrape_hn_hiring():
    """
    Fetches job postings from the latest Hacker News 'Who is Hiring' thread.
    This is a 'messy' source that requires AI to extract remote roles.
    """
    # 1. Find the latest 'Who is Hiring' thread using Algolia API
    search_url = "https://hn.algolia.com/api/v1/search?tags=story,author_whoishiring&query=Who+is+hiring"
    print(f"-> Searching for latest HN Hiring thread...")
    
    try:
        search_res = httpx.get(search_url, headers=get_common_headers())
        hits = search_res.json().get("hits", [])
        if not hits:
            return []
            
        # Get the first (most recent) hit
        latest_thread = hits[0]
        thread_id = latest_thread["objectID"]
        print(f"   Found thread: {latest_thread['title']} (ID: {thread_id})")
        
        # 2. Get the full thread details (including comments)
        thread_url = f"https://hn.algolia.com/api/v1/items/{thread_id}"
        thread_res = httpx.get(thread_url, headers=get_common_headers())
        children = thread_res.json().get("children", [])
        
        jobs = []
        # Process the top 10 comments for the demo
        # HN comments are messy HTML blocks
        for i, comment in enumerate(children[:10]):
            text = comment.get("text")
            if not text or len(text) < 100: # Skip short replies
                continue
                
            link = f"https://news.ycombinator.com/item?id={comment['id']}"
            
            jobs.append({
                "id": generate_job_id(link),
                "title": "HN Posting", # Title is missing in HN comments, AI will fix it
                "company": "HN Community", # Company is in text, AI will fix it
                "description": text,
                "url": link,
                "source": "Hacker News"
            })
            
        print(f"Retrieved {len(jobs)} candidates from Hacker News thread.")
        return jobs
    except Exception as e:
        print(f"Error in HN Scraper: {e}")
        return []
