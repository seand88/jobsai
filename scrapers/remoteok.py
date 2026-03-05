import httpx
from bs4 import BeautifulSoup
from .base import get_common_headers, generate_job_id

def scrape_remoteok():
    """RemoteOK RSS Scraper."""
    url = "https://remoteok.com/remote-jobs.rss"
    print(f"-> Fetching {url}")
    
    try:
        response = httpx.get(url, headers=get_common_headers(), follow_redirects=True)
        if response.status_code != 200:
            print(f"RemoteOK API failed: {response.status_code}")
            return []
            
        soup = BeautifulSoup(response.text, "xml")
        items = soup.find_all("item")
        
        jobs = []
        for item in items[:5]: # Limit for demo
            title = item.find("title").text if item.find("title") else ""
            link = item.find("link").text if item.find("link") else ""
            # RemoteOK format is usually "Title @ Company"
            if " @ " in title:
                job_title, company = title.split(" @ ", 1)
            else:
                job_title, company = title, "Unknown"
                
            jobs.append({
                "id": generate_job_id(link), # Stable ID
                "title": job_title.strip(),
                "company": company.strip(),
                "description": item.find("description").text if item.find("description") else "",
                "url": link,
                "source": "RemoteOK"
            })
        return jobs
    except Exception as e:
        print(f"Error in RemoteOK: {e}")
        return []
