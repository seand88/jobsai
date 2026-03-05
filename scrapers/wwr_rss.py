import httpx
from bs4 import BeautifulSoup
from .base import get_common_headers, generate_job_id

def scrape_weworkremotely():
    """WWR RSS Scraper."""
    url = "https://weworkremotely.com/remote-jobs.rss"
    print(f"-> Fetching {url}")
    
    try:
        response = httpx.get(url, headers=get_common_headers(), follow_redirects=True)
        soup = BeautifulSoup(response.text, "xml")
        items = soup.find_all("item")
        
        jobs = []
        for item in items[:5]: # Limit for demo
            title = item.find("title").text if item.find("title") else ""
            company, job_title = title.split(":", 1) if ":" in title else ("Unknown", title)
            link = item.find("link").text if item.find("link") else ""
            
            jobs.append({
                "id": generate_job_id(link), # Stable ID
                "title": job_title.strip(),
                "company": company.strip(),
                "description": item.find("description").text if item.find("description") else "",
                "url": link,
                "source": "We Work Remotely"
            })
        return jobs
    except Exception as e:
        print(f"Error in WWR: {e}")
        return []
