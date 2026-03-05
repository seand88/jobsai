import httpx
from bs4 import BeautifulSoup
import time

def scrape_weworkremotely():
    """
    Fetches jobs from the official We Work Remotely RSS feed.
    RSS is typically more reliable for aggregators than the JSON API.
    """
    url = "https://weworkremotely.com/remote-jobs.rss"
    
    print(f"Fetching jobs from {url}...")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = httpx.get(url, headers=headers, follow_redirects=True)
        if response.status_code != 200:
            print(f"Failed to fetch RSS: {response.status_code}")
            return []

        # Parse XML
        soup = BeautifulSoup(response.text, "xml")
        items = soup.find_all("item")
        
        jobs = []
        limit = 5
        
        for i, item in enumerate(items[:limit]):
            title = item.find("title").text if item.find("title") else "Unknown"
            # Title in RSS often looks like: "Company: Job Title"
            if ":" in title:
                company, job_title = title.split(":", 1)
            else:
                company, job_title = "Unknown", title
                
            jobs.append({
                "id": f"wwr_rss_{int(time.time())}_{i}",
                "title": job_title.strip(),
                "company": company.strip(),
                "description": item.find("description").text if item.find("description") else "",
                "url": item.find("link").text if item.find("link") else ""
            })
            
        print(f"Retrieved {len(jobs)} jobs from WWR RSS feed.")
        return jobs
    except Exception as e:
        print(f"Error fetching from WWR RSS: {e}")
        return []