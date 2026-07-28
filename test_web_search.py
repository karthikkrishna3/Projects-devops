import json
from playwright.sync_api import sync_playwright
from app.scraper.web_search import WebSearchScraper

def test():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        scraper = WebSearchScraper()
        jobs = scraper.fetch_jobs("UAE", page=page)
        print(json.dumps(jobs, indent=2))
        
        browser.close()

if __name__ == "__main__":
    test()
